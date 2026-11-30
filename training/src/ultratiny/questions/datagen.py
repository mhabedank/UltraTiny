"""Training data for question understanding (specs/009-fragen-verstehen research R11,
contracts/cli.md `ut questions datagen`, data-model.md "Training example").

Forms come from the topic (`questions.toml`); every typed question goes through the same lexicon
the board runs, and the marked line is the training input. Target: `<fn>` + view letter + the
marker the lexicon produced (or the copied number), or a text answer. Nothing here names a topic.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from ..alphabet import FN_CHAR, MARKER_CHAR0, Alphabet
from ..augment import load_augment
from ..bench.suite import all_questions, norm_q
from ..config import Config
from ..datagen import TRAINING_ROOT, DataError, _expand, add_noise, load_facts
from ..knowledge.compile import build
from ..knowledge.image import Image
from ..knowledge.topic import TopicError, load_topic
from .forms import FAMILIES, Form, QuestionData, fill, load_questions, slot_values
from .lexicon import AMBIGUOUS, Lexicon

UT_ANSWER_RESERVE = 32  # runtime/include/utiny_console.h
EXPLAIN_MAX = 60
FAMILY_SAMPLE = 40  # held-back family prompts per view
VIEW_MIN = 200  # minimum fact lines per view (repeated)
NUMBER_RE = re.compile(r"\d+(,\d+)?")
# Made-up names for "I don't know" negatives: syllables that form no real word (topic-free).
_SYL_A = ["Zor", "Plax", "Quen", "Mor", "Fen", "Trox", "Gul", "Wim", "Krel", "Dor", "Snar", "Blix"]
_SYL_B = ["ium", "on", "an", "ol", "it", "ex", "ar", "us"]
_SYL_C = ["", "id", "at", "in", "en", "ix"]


def _h(*parts) -> int:
    return int.from_bytes(hashlib.sha256(":".join(map(str, parts)).encode()).digest()[:8], "big")


def _read_tsv(path: Path) -> list[dict[str, str]]:
    import csv

    with path.open(encoding="utf-8", newline="") as f:
        return [{k: (v or "").strip() for k, v in row.items()}
                for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]  # fmt: skip


_ART_LIKE = ("zur", "zum", "vom", "im", "am", "beim", "ins")


def article_free(form: str, articles: list[str]) -> bool:
    """True when the word before the slot is not already an article (or a contracted one)."""
    before = form.split("{", 1)[0].split()
    return not before or before[-1].lower() not in (*articles, *_ART_LIKE)


def model_input(question: str, marked, ab: Alphabet) -> str:
    """Path A input: typed characters the model alphabet knows, then one marker per mention."""
    typed = "".join(ch for ch in question if ch in ab)
    return typed + "".join(chr(MARKER_CHAR0 + x.marker) for x in marked.mentions)


# ---------------------------------------------------------------- surface noise (German)


_UML = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue"}


def umlaut_spelling(s: str) -> str:
    return "".join(_UML.get(c, c) for c in s)


def typo(s: str, rng: random.Random, edits: int = 1) -> str:
    """One or two edits (swap, delete, insert, replace) inside a word of letters."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    for _ in range(edits):
        idx = [i for i, c in enumerate(s) if c.isalpha()]
        if len(idx) < 4:
            return s
        i = rng.choice(idx[1:-1])
        op = rng.choice(["swap", "del", "ins", "rep"])
        if op == "swap" and i + 1 < len(s) and s[i + 1].isalpha():
            s = s[:i] + s[i + 1] + s[i] + s[i + 2 :]
        elif op == "del":
            s = s[:i] + s[i + 1 :]
        elif op == "ins":
            s = s[:i] + rng.choice(letters) + s[i:]
        else:
            s = s[:i] + rng.choice(letters) + s[i + 1 :]
    return s


def name_surface(name: str, rng: random.Random, typo_rate: float, inflect_rate: float) -> str:
    r = rng.random()
    if r < typo_rate and len(name) >= 4:
        return typo(name, rng, 2 if len(name) >= 8 and rng.random() < 0.3 else 1)
    if r < typo_rate + inflect_rate and name[-1:].isalpha() and " " not in name:
        return name + rng.choice(["s", "s", "es", "n", "e"])
    if r < typo_rate + inflect_rate + 0.1:
        return umlaut_spelling(name)
    return name


def form_noise(text: str, rng: random.Random) -> str:
    """Noise on the form text only (keys in slots keep their case)."""
    r = rng.random()
    if r < 0.15:
        text = text.lower()
    elif r < 0.25:
        text = text.rstrip("?.!")
    elif r < 0.32:
        text = umlaut_spelling(text)
    elif r < 0.40:
        text = add_noise(text, rng, protect=("{name}", "{key}", "{v}"))
    return text


# ---------------------------------------------------------------- generation


class Gen:
    def __init__(self, cfg: Config, out_dir: Path, seed: int):
        d = cfg.data
        self.cfg, self.d, self.seed = cfg, d, seed
        self.rng = random.Random(seed)
        try:
            self.topic = load_topic(TRAINING_ROOT / d.knowledge_topic)
            self.image, self.report = build(self.topic)
            self.qd: QuestionData | None = load_questions(self.topic, test_questions=set())
        except TopicError as e:
            raise DataError("knowledge topic: " + "; ".join(e.errors[:5])) from e
        if self.qd is None:
            raise DataError(f"{d.knowledge_topic}: the topic has no questions.toml")
        self.img = Image(self.image)
        self.lx = Lexicon(self.img)
        self.ab = Alphabet(fn=True, markers=2 * self.img.n_classes + 1)
        self.ctx = cfg.model.ctx_len
        self.max_q = self.ctx - 2 - UT_ANSWER_RESERVE
        self.unknown = self.img.t_unknown.decode()
        self.stats: Counter = Counter()
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "knowledge.utki").write_bytes(self.image)

    def marked(self, q: str):
        """(mentions, model input): the typed line (alphabet characters only, as the console feeds
        them while typing) followed by the mentions' markers (contracts/model-io.md §2)."""
        m = self.lx.mark(q)
        return m, model_input(q, m, self.ab)

    def fits(self, marked: str, target: str) -> bool:
        n = len(self.ab.encode(marked))
        return n <= self.max_q and n + len(self.ab.encode(target)) + 3 <= self.ctx

    def target(self, m, marked: str, letter: str, view, key: str) -> str | None:
        """`<fn>` + letter + marker (or the copied number); the unknown text when the lexicon
        found nothing; None when found but not resolvable to the key (example skipped)."""
        for x in m.mentions:
            k = self.lx.resolve(view, x.marker, m.mentions)
            if k is not AMBIGUOUS and k == key.encode():
                return FN_CHAR + letter + chr(MARKER_CHAR0 + x.marker)
        if NUMBER_RE.fullmatch(key) and key in m.encoded().decode("utf-8", "replace").split(" "):
            return FN_CHAR + letter + key
        return self.unknown if not m.mentions else None

    def held_family(self, view: str, forms: list[Form]) -> str:
        fams = sorted({f.family for f in forms if f.family != "multi"})
        return fams[_h(self.seed, "family", view) % len(fams)]

    def surfaces(self, view, slot: str, key_of) -> list[tuple[str, str]]:
        """(key, surface) pairs a view's slot is filled with."""
        out = []
        objs = [o for o in self.topic.objects if o.cls in view.classes]
        syn: dict[str, list[str]] = defaultdict(list)
        for s in self.qd.synonyms:
            syn[s.key or f"{s.relation}={s.value}"].append(s.synonym)
        if slot == "name":
            out = [(o.key, n) for o in objs for n in [o.name, *syn.get(o.key, [])]]
        elif slot == "key":
            out = [(o.key, o.key) for o in objs]
        else:
            rel = view.relation
            for v in key_of:
                out.append((v, v))
                for s in syn.get(f"{rel}={v}", []):
                    out.append((v, s))
        return out

    def run(self, out_dir: Path) -> dict:
        d, rng = self.d, self.rng
        letters = {v.name: v.letter for v in self.img.views}
        fact_lines: list[tuple[str, str]] = []
        held_combo, held_fam, val = [], [], []
        per_view: Counter = Counter()
        held_f = {}
        num_words = {str(v): k for k, v in self.qd.lang.numbers.items() if len(k) > 3}
        articles = list(self.qd.lang.articles)
        for vname, forms in self.qd.forms.items():
            view = self.topic.views[vname]
            iv = self.img.view(vname)
            held_f[vname] = self.held_family(vname, forms)
            trained = [f for f in forms if f.family != held_f[vname]]
            held = [f for f in forms if f.family == held_f[vname]]
            keys = [k.decode() for k in self.img.candidate_keys(iv)]
            if view.kind == "reverse":
                vals = sorted(slot_values(self.topic, view)["v"])
                keys = vals or keys
            for slot in sorted({f.slot for f in forms}):
                pairs = self.surfaces(view, slot, keys)
                by_key: dict[str, list[str]] = defaultdict(list)
                for k, s in pairs:
                    by_key[k].append(s)
                for key, surfs in sorted(by_key.items()):
                    outcome, _ = self.img.lookup(iv, key.encode())
                    sf = [f for f in trained if f.slot == slot]
                    if not sf:
                        continue
                    row = {"kind": "fact", "view": vname, "letter": letters[vname], "key": key}
                    combo_held = _h(self.seed, "combo", vname, key) % 1000 < d.combo_holdout * 1000
                    if combo_held:
                        q = fill(rng.choice(sf).text, rng.choice(surfs))
                        held_combo.append({**row, "prompt": q})
                        continue
                    n = d.forms_per_combo if outcome == "fact" else max(1, d.forms_per_combo // 2)
                    for f in rng.sample(sf, min(n, len(sf))):
                        for _ in range(1 + d.noisy_copies):
                            s = rng.choice(surfs)
                            if slot == "name":
                                s = name_surface(s, rng, d.typo_rate, d.inflect_rate)
                                if (
                                    articles
                                    and rng.random() < 0.4
                                    and article_free(f.text, articles)
                                ):
                                    s = rng.choice(articles) + " " + s
                            elif slot == "v" and s in num_words and rng.random() < 0.2:
                                s = num_words[s]
                            q = fill(form_noise(f.text, rng), s)
                            m, mk = self.marked(q)
                            t = self.target(m, mk, letters[vname], iv, key)
                            if t is None:
                                self.stats["unresolvable"] += 1
                                continue
                            if t == self.unknown:
                                self.stats["lexicon_miss"] += 1
                            if _h(self.seed, "val", q) % 1000 < d.val_share * 1000:
                                val.append({**row, "prompt": q})
                                continue
                            fact_lines.append((q, t))
                            per_view[vname] += 1
                    if outcome == "fact" and held:
                        hf = [f for f in held if f.slot == slot]
                        if hf:
                            q = fill(rng.choice(hf).text, rng.choice(surfs))
                            held_fam.append({**row, "prompt": q, "family": held_f[vname]})
        missing = [v for v in self.qd.forms if per_view[v] == 0]
        if missing:
            raise DataError(f"views without a training example: {missing}")
        # small views (few keys) are repeated up to VIEW_MIN lines so every view is learned
        by_v: dict[str, list] = defaultdict(list)
        for q, t in fact_lines:
            by_v[t[1] if t.startswith(FN_CHAR) else ""].append((q, t))
        for v, ls in list(by_v.items()):
            if v and len(ls) < VIEW_MIN:
                fact_lines += ls * (VIEW_MIN // len(ls))
        uniq: dict[str, dict] = {}
        for r in val:
            uniq.setdefault(r["prompt"], r)
        val = list(uniq.values())
        by_view = defaultdict(list)
        for r in held_fam:
            by_view[r["view"]].append(r)
        held_fam = []
        for v in sorted(by_view):
            rows = by_view[v]
            rng.shuffle(rows)
            held_fam += rows[:FAMILY_SAMPLE]

        # "I don't know" negatives: made-up names in forms with a name slot.
        other: list[tuple[str, str]] = []
        name_forms = [f for fs in self.qd.forms.values() for f in fs
                      if f.slot == "name" and f.family != held_f[f.view]]  # fmt: skip
        for _ in range(max(20, len(fact_lines) // 50)):
            fake = rng.choice(_SYL_A) + rng.choice(_SYL_B) + rng.choice(_SYL_C)
            q = fill(rng.choice(name_forms).text, fake)
            m, _mk = self.marked(q)
            if not m.mentions:
                other.append((q, self.unknown))
        explain, held_explain = self.text_lines(other)

        def repeat(lines, share):
            if not lines or d.mix_facts <= 0:
                return lines
            want = len(fact_lines) * share / d.mix_facts
            return lines * max(1, round(want / len(lines)))

        lines_b: list[tuple[str, str]] = []
        bench = all_questions()
        held_norm = {norm_q(r["prompt"]) for r in held_combo + held_fam + val + held_explain}
        lines = []
        mix = (fact_lines + repeat(explain, d.mix_explain)
               + repeat(other, 1.0 - d.mix_facts - d.mix_explain))  # fmt: skip
        for q, a in mix:
            n = norm_q(q)
            if n in bench:
                self.stats["dropped_bench"] += 1
                continue
            if n in held_norm:
                self.stats["dropped_heldout"] += 1
                continue
            _m, mk = self.marked(q)
            if not self.fits(mk, a):
                self.stats["too_long"] += 1
                continue
            lines.append((mk, a))
            # design B (classifier): the typed question and its class (view letter or text)
            lines_b.append((q, a[1] if a.startswith(FN_CHAR) else ""))
        rng.shuffle(lines)
        (out_dir / "train.txt").write_text("".join(f"{q}\t{a}\n" for q, a in lines),
                                           encoding="utf-8")  # fmt: skip
        rng.shuffle(lines_b)
        (out_dir / "train_b.tsv").write_text("".join(f"{q}\t{c}\n" for q, c in lines_b),
                                             encoding="utf-8")  # fmt: skip
        sets = {"heldout_combo.jsonl": held_combo, "heldout_family.jsonl": held_fam,
                "val.jsonl": val, "heldout_explain.jsonl": held_explain,
                "demo.jsonl": [{"prompt": q, "expected": a} for q, a in lines[:200]]}  # fmt: skip
        for name, rows in sets.items():
            with (out_dir / name).open("w", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        digest = hashlib.sha256()
        for name in ["train.txt", "knowledge.utki", *sets]:
            digest.update((out_dir / name).read_bytes())
        (out_dir / "dataset.sha256").write_text(digest.hexdigest() + "\n")
        summary = {
            "topic": self.topic.id,
            "codes_crc": f"{self.img.codes_crc:08x}",
            "markers": self.ab.markers,
            "vocab_size": self.ab.vocab_size,
            "train_examples": len(lines),
            "fact_lines": len(fact_lines),
            "per_view": dict(sorted(per_view.items())),
            "held_families": held_f,
            "families": list(FAMILIES),
            "rates": {"typo": d.typo_rate, "inflect": d.inflect_rate, "val": d.val_share},
            "sets": {k.removesuffix(".jsonl"): len(v) for k, v in sets.items()},
            "stats": dict(sorted(self.stats.items())),
            "sha256": digest.hexdigest(),
        }
        (out_dir / "datagen.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1)
                                              + "\n", encoding="utf-8")  # fmt: skip
        return summary

    def text_lines(self, other: list) -> tuple[list, list]:
        """Explanations (reviewed rows), greetings/persona/refusals: as spec 006 (config files)."""
        d, rng = self.d, self.rng
        explain, held = [], []
        for pat in d.explanations:
            for path in sorted(TRAINING_ROOT.glob(pat)):
                for r in _read_tsv(path):
                    if r.get("reviewed", "").lower() != "yes" or r.get("check", "ok") != "ok":
                        continue
                    if len(r["answer"]) > EXPLAIN_MAX:
                        continue
                    qs = [q.strip() for q in r["questions"].split("|") if q.strip()]
                    if len(qs) >= 2 and _h(self.seed, "explain", r["id"]) % 1000 < (
                        d.explain_holdout * 1000
                    ):
                        held.append({"prompt": qs[-1], "kind": "explain", "answer": r["answer"]})
                        qs = qs[:-1]
                    for q in qs:
                        for v in dict.fromkeys([q, add_noise(q, rng)]):
                            explain.append((v, r["answer"]))
        if d.free_facts:
            for f in load_facts(_expand(d.free_facts, TRAINING_ROOT)):
                for q in (x.strip() for x in f.subject.split("|")):
                    other.append((q, f.object))
        aug = load_augment([], [], d.augment_refusals, TRAINING_ROOT)
        refusal = next((a for q, a in other if a != self.unknown), self.unknown)
        for q, _src in aug.refusals:
            other.append((q, refusal))
        return explain, held


def generate(cfg: Config, out_dir: Path, seed: int) -> dict:
    return Gen(cfg, out_dir, seed).run(out_dir)
