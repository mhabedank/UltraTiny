"""Question data of a topic: language data, question forms, synonyms
(specs/009-fragen-verstehen/contracts/topic-questions.md, data-model.md "Question form",
"Language data", "Lexicon entry").

Nothing here names a topic; the German specifics live in training/data/lang/de.toml.
"""

from __future__ import annotations

import itertools
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from ..alphabet import Alphabet
from ..datagen import TRAINING_ROOT, allowed_source_prefixes
from ..knowledge.topic import NAME_MAX, Topic, TopicError, read_tsv, source_error

LANG_DIR = TRAINING_ROOT / "data" / "lang"
FAMILIES = ("w", "imp", "kurz", "satz", "alltag", "multi")
MIN_FORMS = 10
MIN_FAMILIES = 4
MAX_QUESTION = 70  # bench suites' max_question (console limit at context 104)
MAX_WORDS = 4  # a lexicon entry spans at most 4 words (contracts/lexicon.md §3)
SLOT_RE = re.compile(r"\{(name|key|v)\}")
SLOTS_BY_KIND = {"forward": {"name", "key"}, "self": {"name", "key"},
                 "profile": {"name", "key"}, "reverse": {"v"}}  # fmt: skip


# ---------------------------------------------------------------- language data


def norm_bytes(b: bytes, fold: list[tuple[bytes, bytes]]) -> bytes:
    """contracts/lexicon.md §1 on bytes, exactly as the C lexicon: lower case for A–Z and the
    UTF-8 letters Ä Ö Ü only; fold pairs in order; every byte that is not a–z, 0–9 or ≥ 0x80
    becomes a space, except a comma between two digits; runs of spaces collapse; trimmed."""
    out = bytearray()
    i, n = 0, len(b)
    while i < n:
        c = b[i]
        if 65 <= c <= 90:
            out.append(c + 32)
        elif c == 0xC3 and i + 1 < n and b[i + 1] in (0x84, 0x96, 0x9C):
            out += bytes((0xC3, b[i + 1] + 0x20))
            i += 1
        else:
            out.append(c)
        i += 1
    t = bytes(out)
    for a, r in fold:
        t = t.replace(a, r)
    t = bytes(
        c
        if (97 <= c <= 122 or 48 <= c <= 57 or c >= 0x80)
        or (c == 44 and 0 < j < len(t) - 1 and 48 <= t[j - 1] <= 57 and 48 <= t[j + 1] <= 57)
        else 32
        for j, c in enumerate(t)
    )  # a decimal comma between two digits stays ("196,97")
    return b" ".join(x for x in t.split(b" ") if x)


@dataclass
class Lang:
    """data-model.md "Language data" (fold, suffixes, stopwords, numbers)."""

    code: str
    fold: list[tuple[str, str]]
    suffixes: list[str]  # longest first
    stopwords: frozenset[str]
    numbers: dict[str, int]
    path: Path
    articles: tuple[str, ...] = ()

    def norm(self, s: str) -> str:
        """contracts/lexicon.md §1 (byte-exact with runtime/src/lexicon.c)."""
        return norm_bytes(s.encode("utf-8"), self.fold_bytes).decode("utf-8", "replace")

    @property
    def fold_bytes(self) -> list[tuple[bytes, bytes]]:
        return [(a.encode(), b.encode()) for a, b in self.fold]


def load_lang(code: str, lang_dir: Path = LANG_DIR) -> Lang:
    path = lang_dir / f"{code}.toml"
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise TopicError([f"{path}: {e}"]) from e
    errors = []
    fold = [tuple(p) for p in raw.get("fold", [])]
    if any(len(p) != 2 or not p[0] or not p[1] for p in fold):
        errors.append(f"{path}: fold entries must be [from, to] pairs")
    tmp = Lang(code, fold, [], frozenset(), {}, path)  # for normalising the lists themselves
    suffixes = sorted({tmp.norm(s) for s in raw.get("suffixes", [])}, key=lambda s: (-len(s), s))
    stop = [tmp.norm(s) for s in raw.get("stopwords", [])]
    numbers = {tmp.norm(k): int(v) for k, v in raw.get("numbers", {}).items()}
    if any(not s or " " in s for s in stop + suffixes + list(numbers)):
        errors.append(f"{path}: suffixes, stop words and number words must be single words")
    dup = sorted(set(stop) & set(numbers))
    if dup:
        errors.append(f"{path}: words are both stop words and number words: {dup}")
    if len(set(stop)) != len(stop):
        errors.append(f"{path}: duplicate stop words")
    if errors:
        raise TopicError(errors)
    articles = tuple(str(a) for a in raw.get("articles", []))
    return Lang(code, fold, suffixes, frozenset(stop), numbers, path, articles)


# ---------------------------------------------------------------- forms and synonyms


@dataclass
class Form:
    """data-model.md "Question form" (view, text, family) plus its slot."""

    view: str
    text: str
    family: str
    slot: str  # name | key | v


@dataclass
class Synonym:
    """synonyms.tsv row: target = object key, or (relation, value) for a value."""

    synonym: str
    key: str | None
    relation: str | None
    value: str | None
    source: str
    origin: str


@dataclass
class QuestionData:
    lang: Lang
    forms: dict[str, list[Form]]
    inflections: dict[str, str]  # normalised typed form -> normalised entry form
    synonyms: list[Synonym]
    files: list[Path] = field(default_factory=list)


def fill(text: str, surface: str) -> str:
    return SLOT_RE.sub(lambda _m: surface, text, count=1)


def slot_values(topic: Topic, view, derived: list | None = None) -> dict[str, list[str]]:
    """Surfaces a view's slot can take: names and keys of objects of its classes, values of its
    relation (explicit and derived facts)."""
    classes = set(view.classes)
    objs = [o for o in topic.objects if o.cls in classes]
    facts = list(topic.facts) + list(derived or [])
    vals = sorted({f.value for f in facts if f.relation == view.relation}) if view.relation else []
    return {"name": [o.name for o in objs], "key": [o.key for o in objs], "v": vals}


def load_questions(
    topic: Topic,
    derived: list | None = None,
    alphabet: Alphabet | None = None,
    allowed: set[str] | None = None,
    test_questions: set[str] | None = None,
) -> QuestionData | None:
    """Load and validate questions.toml and synonyms.tsv (contracts/topic-questions.md).
    Returns None for a topic without a question side. Raises TopicError (file and view named)."""
    if topic.questions_file is None:
        return None
    ab = alphabet or Alphabet(fn=True)
    allowed = allowed if allowed is not None else allowed_source_prefixes()
    lang = load_lang(topic.language)
    qf = topic.questions_file
    try:
        raw = tomllib.loads(qf.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise TopicError([f"{qf}: {e}"]) from e
    errors: list[str] = []
    if test_questions is None:
        from ..bench.suite import all_questions

        test_questions = all_questions()

    def nq(s: str) -> str:
        return " ".join(re.sub(r"[?.!,]", " ", s.lower()).split())

    forms: dict[str, list[Form]] = {}
    vraw = raw.get("views", {})
    for vname in vraw:
        if vname not in topic.views:
            errors.append(f"{qf.name}: [views.{vname!r}]: unknown view")
    for vname, view in topic.views.items():
        where = f"{qf.name}: [views.{vname!r}]"
        entries = vraw.get(vname, {}).get("forms", [])
        if not entries:
            errors.append(f"{where}: no forms (every view must be askable, FR-009)")
            continue
        surf = slot_values(topic, view, derived)
        out = []
        for i, e in enumerate(entries):
            w = f"{where} form {i + 1}"
            text, family = str(e.get("text", "")), str(e.get("family", ""))
            if family not in FAMILIES:
                errors.append(f"{w}: family {family!r} not in {FAMILIES}")
            slots = SLOT_RE.findall(text)
            if len(slots) != 1 or re.search(r"\{(?!name\}|key\}|v\})", text):
                errors.append(f"{w}: {text!r} needs exactly one slot {{name}}, {{key}} or {{v}}")
                continue
            slot = slots[0]
            if slot not in SLOTS_BY_KIND[view.kind]:
                errors.append(f"{w}: slot {{{slot}}} not allowed in a {view.kind} view")
                continue
            if bad := ab.invalid_chars(SLOT_RE.sub("", text)):
                errors.append(f"{w}: characters outside the model alphabet: {sorted(bad)}")
            shortest = min(surf[slot], key=len, default="")
            if len(fill(text, shortest)) > MAX_QUESTION:  # longer fills are skipped by datagen
                errors.append(f"{w}: longer than {MAX_QUESTION} characters even with {shortest!r}")
            if not SLOT_RE.search(text) and nq(text) in test_questions:
                errors.append(f"{w}: equal to a benchmark test question")
            out.append(Form(vname, text, family, slot))
        fams = {f.family for f in out}
        if len(out) < MIN_FORMS or len(fams) < MIN_FAMILIES:
            errors.append(
                f"{where}: {len(out)} forms in {len(fams)} families "
                f"(need ≥ {MIN_FORMS} in ≥ {MIN_FAMILIES})"
            )
        forms[vname] = out
    inflections = {}
    for typed, entry in raw.get("inflections", {}).items():
        t, e = lang.norm(typed), lang.norm(str(entry))
        if not t or not e or " " in t or " " in e:
            errors.append(f"{qf.name}: inflections: {typed!r} = {entry!r} must be single words")
        inflections[t] = e
    if errors:
        raise TopicError(errors)

    synonyms = _load_synonyms(topic, lang, ab, allowed, derived)
    return QuestionData(lang, forms, inflections, synonyms, [qf, *topic.synonym_files])


def _load_synonyms(topic: Topic, lang: Lang, ab: Alphabet, allowed, derived) -> list[Synonym]:
    errors: list[str] = []
    keys = {o.key: o for o in topic.objects}
    facts = list(topic.facts) + list(derived or [])
    values = {(f.relation, f.value) for f in facts}
    # normalised name -> target, to find synonyms that collide with names of other targets
    taken: dict[str, str] = {lang.norm(o.name): o.key for o in topic.objects}
    out = []
    for path in topic.synonym_files:
        for lineno, r in read_tsv(path, ("target", "synonym", "source")):
            where = f"{path.name}:{lineno}"
            tgt, syn = r["target"], r["synonym"]
            rel = val = key = None
            if "=" in tgt:
                rel, _, val = tgt.partition("=")
                if (rel, val) not in values:
                    errors.append(f"{where}: target {tgt!r}: no such value of a relation")
            elif tgt in keys:
                key = tgt
            else:
                errors.append(f"{where}: target {tgt!r}: not an object key or relation=value")
            n = lang.norm(syn)
            if not syn or len(syn.encode()) > NAME_MAX or ab.invalid_chars(syn):
                errors.append(f"{where}: synonym {syn!r}: empty, > {NAME_MAX} B or bad characters")
            if len(n.split()) > MAX_WORDS:
                errors.append(f"{where}: synonym {syn!r} has more than {MAX_WORDS} words")
            if n in lang.stopwords:
                errors.append(f"{where}: synonym {syn!r} is a stop word")
            if n in taken and taken[n] != tgt:
                errors.append(f"{where}: synonym {syn!r} already names {taken[n]!r}")
            taken.setdefault(n, tgt)
            if e := source_error(r["source"], allowed):
                errors.append(f"{where}: {e}")
            out.append(Synonym(syn, key, rel, val, r["source"], where))
    if errors:
        raise TopicError(errors)
    return out


def all_forms(qd: QuestionData) -> list[Form]:
    return list(itertools.chain.from_iterable(qd.forms.values()))
