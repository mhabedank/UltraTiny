"""Write runtime test fixtures for the knowledge engine (specs/006 T009/T019, specs/008 T019).

- runtime/tests/fixtures/kb_mini.utki + kb_mini_cases.tsv: the `mini` fixture topic
  (training/tests/fixtures/topics/mini) compiled to UTKI v1, and its golden query cases from the
  Python reference (every view kind, lists, not-applicable, unknown keys)
- runtime/tests/fixtures/tiny_v2.utny + tiny_v2_golden.json: a random tiny UTNY v2 model (with
  <fn>) and golden cases incl. the printed text with the chemistry image (models/chemie.utki)
- runtime/tests/fixtures/q_tiny.utny + q_tiny_qcases.tsv: a tiny UTNY v3 model with slot markers
  and its question cases (path A, specs/009 T019)

    cd training && uv run python tools/make_runtime_fixtures.py [--check]

--check regenerates the knowledge fixtures and fails if the committed ones differ (used by
pytest); the tiny model is trained here and only has to agree with its own golden file.
"""

from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import torch

from ultratiny.alphabet import FN, Alphabet
from ultratiny.config import ModelConfig
from ultratiny.datagen import TRAINING_ROOT
from ultratiny.export import write_model
from ultratiny.golden import make_golden
from ultratiny.knowledge.commands import make_cases
from ultratiny.knowledge.compile import build as build_image
from ultratiny.knowledge.image import Image
from ultratiny.knowledge.topic import load_topic
from ultratiny.model import TinyLM

FIXTURES = TRAINING_ROOT.parent / "runtime" / "tests" / "fixtures"
MINI = TRAINING_ROOT / "tests" / "fixtures" / "topics" / "mini"
CHEMIE = TRAINING_ROOT.parent / "topics" / "chemie"


# A few question -> target pairs so the tiny model really emits function outputs; the golden file
# then covers forward/reverse lookups, not-applicable, unknown keys and text answers end to end.
TINY_PAIRS = [
    ("Ordnungszahl Kupfer?", "\x01OCu"),
    ("Was ist N?", "\x01sN"),
    ("Hi", "Hallo!"),
    ("Was ist CO?", "\x01fCO"),
    ("Ion von Neon?", "\x01iNe"),
    ("Element 29?", "\x01o29"),
    ("Formel Xyz?", "\x01RXq3"),
    ("Wasser molar?", "\x01mH2O"),
    ("Profil C?", "\x01EC"),
    ("Schalen Eisen?", "\x01hFe"),
    ("Typ Q?", "\x01QCu"),
    ("Wetter?", "Das weiß ich leider nicht."),
]


def train_tiny(ab: Alphabet) -> tuple[TinyLM, ModelConfig]:
    """Tiny v2 model overfitted on TINY_PAIRS (fixture only; not bit-reproducible across torch
    versions, which is fine: the golden file is generated from the written model)."""
    from ultratiny.train import encode_pairs, make_batch

    torch.manual_seed(6)
    torch.set_num_threads(1)
    cfg = ModelConfig(vocab_size=ab.vocab_size, d_model=64, n_layers=2, n_heads=4, d_ff=128,
                      ctx_len=64)  # fmt: skip
    model = TinyLM(cfg)
    ex = encode_pairs(TINY_PAIRS, ab)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    idx = np.arange(len(ex))
    for _ in range(600):
        x, y = make_batch(ex, idx, torch.device("cpu"))
        logits = model(x)
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.eval()
    return model, cfg


# Lexicon edge cases for the mini topic (specs/009 contracts/lexicon.md), on top of the questions
# generated from its forms.
MINI_LEX = [
    "Was ist der Rang von Aastadt?", "Rang des Aastadts", "rang von aastadtt", "Rang von Bestdat",
    "Rang von Bestaxx", "Rang von Bestadxx", "Rang von Aas", "Kürzel von Be?", "Kürzel von be?",
    "Wer hat die Farbe Blaue?", "Wer hat Himmelblau?", "Rang von Alte Hauptstadt",
    "Rang von Langstadt Nummer 05", "Wer hat Platz drei?", "Gruß in Südland?", "gruss in suedland",
    "Aastadt Bestadt Cestadt Desstadt Zettstadt", "Rang von Nordland", "Welcher Rang", "",
    "„Aastadt“? (Rang)", "Lage von Nordland, Südland und Langland?", "Rang der Staedter",
    "  Rang   von\tCestadt!!  ", "Platz 1?", "Was hat Platz 12345678?",
]  # fmt: skip


def lex_cases(image: bytes, topic_root, extra: list[str]) -> bytes:
    import tempfile
    from pathlib import Path

    from ultratiny.questions.forms import load_questions
    from ultratiny.questions.lexicon import Lexicon, sample_questions, write_cases

    topic = load_topic(topic_root)
    qd = load_questions(topic, test_questions=set())
    qs = sample_questions(qd, topic) + extra
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "c.tsv"
        write_cases(Lexicon(Image(image)), qs, p)
        return p.read_bytes()


# Question pairs for the tiny v3 fixture (specs/009 T019): (question, view, key) or (question,
# None, text). The model input is the typed line plus the lexicon's markers (model-io.md §2).
Q_PAIRS = [
    ("Welche Ordnungszahl hat Kupfer?", "ordnungszahl", "Cu"),
    ("Was ist N?", "symbol_bedeutung", "N"),
    ("Welches Element hat die Ordnungszahl 29?", "ordnungszahl<", "29"),
    ("Welche Elemente sind Halogene?", "familie<", "Halogenen"),
    ("Wie viele Elektronen hat Natrium?", "elektronen", "Na"),
    ("Formel von Kochsalz?", "formel", "NaCl"),
    ("Was ist CO?", "formel_bedeutung", "CO"),
    ("Ion von Neon?", "ion", "Ne"),
    ("In welcher Periode steht Eisen?", "periode", "Fe"),
    ("Welche Elemente stehen in Gruppe 1?", "gruppe_nr<", "1"),
    ("Hi", None, "Hallo!"),
    ("Wetter?", None, "Das weiß ich leider nicht."),
]
Q_PROMPTS = [q for q, _, _ in Q_PAIRS] + [
    "Welche Ordnungszahl hat Magnesuim?", "welche ordnungszahl hat kupfer", "Ordnungszahl Zink?",
    "Was ist Na?", "Welches Element hat die Ordnungszahl 30?", "Welche Elemente sind Edelgase?",
    "Wie viele Elektronen hat das Atom des Natriums?", "Formel von Natron?", "Was ist Co?",
    "Ion von Argon?", "In welcher Periode steht Zypherium?", "Welche Elemente stehen in Gruppe 19?",
    "Hallo", "Was ist Berlin?", "Natrium Kalium Lithium Rubidium Caesium",
]  # fmt: skip


def train_q_tiny(chem: bytes) -> tuple[bytes, bytes, bytes, bytes]:
    """Tiny UTNY v3 model overfitted on Q_PAIRS with the chemistry image, plus its question cases
    from the Python console reference (questions/answer.py)."""
    import tempfile
    from pathlib import Path

    from ultratiny.alphabet import MARKER_CHAR0
    from ultratiny.questions.datagen import model_input
    from ultratiny.questions.lexicon import Lexicon
    from ultratiny.questions.pipeline import write_cases
    from ultratiny.train import encode_pairs, make_batch

    img = Image(chem)
    lx = Lexicon(img)
    ab = Alphabet(fn=True, markers=2 * img.n_classes + 1)
    pairs = []
    for q, view, key in Q_PAIRS:
        m = lx.mark(q)
        if view is None:
            target = key
        else:
            v = img.view(view)
            mk = [
                x.marker for x in m.mentions if lx.resolve(v, x.marker, m.mentions) == key.encode()
            ]
            target = "\x01" + v.letter + (chr(MARKER_CHAR0 + mk[0]) if mk else key)
        pairs.append((model_input(q, m, ab), target))
    torch.manual_seed(9)
    torch.set_num_threads(1)
    cfg = ModelConfig(vocab_size=ab.vocab_size, d_model=64, n_layers=2, n_heads=4, d_ff=128,
                      ctx_len=104)  # fmt: skip
    model = TinyLM(cfg)
    ex = encode_pairs(pairs, ab)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    idx = np.arange(len(ex))
    for _ in range(800):
        x, y = make_batch(ex, idx, torch.device("cpu"))
        logits = model(x)
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.eval()
    state = {k: v.detach().numpy() for k, v in model.state_dict().items()}
    with tempfile.TemporaryDirectory() as d:
        mp = Path(d) / "q.utny"
        meta = {"name": "q-tiny", "topic": img.topic, "codes": f"{img.codes_crc:08x}",
                "classes": str(img.n_classes), "margin": "2"}  # fmt: skip
        write_model(mp, cfg, state, ab, meta)
        cp = Path(d) / "c.tsv"
        write_cases(mp, chem, Q_PROMPTS, cp)
        # design B: a small classifier on the same questions (plus typo variants), its cases
        from ultratiny.questions.classifier import train_classifier

        cls = [(q, img.view(v).letter if v else "") for q, v, _ in Q_PAIRS]
        cls += [(q.lower(), c) for q, c in cls]
        qc, _ = train_classifier(cls * 4, cls, chem, 7, n_buckets=128, dim=8, epochs=30,
                                 log=lambda *_: None)  # fmt: skip
        qb = Path(d) / "b.tsv"
        write_cases(mp, chem, Q_PROMPTS, qb, qc.to_bytes())
        return mp.read_bytes(), cp.read_bytes(), qc.to_bytes(), qb.read_bytes()


def build(train: bool = True) -> dict[str, bytes]:
    data, _ = build_image(load_topic(MINI))
    cases = make_cases(Image(data))
    lines = ["view\tkey\toutcome\tanswer"]
    lines += [f"{v}\t{k.decode()}\t{o}\t{ans.decode()}" for v, k, o, ans in cases]
    files = {"kb_mini.utki": data, "kb_mini_cases.tsv": ("\n".join(lines) + "\n").encode()}
    files["kb_mini_lexcases.tsv"] = lex_cases(data, MINI, MINI_LEX)
    if not train:
        return files
    ab = Alphabet(fn=True)
    chem, _ = build_image(load_topic(CHEMIE))

    model, cfg = train_tiny(ab)
    state = {k: v.detach().numpy() for k, v in model.state_dict().items()}
    tmp = FIXTURES / ".tiny_v2.tmp"
    write_model(tmp, cfg, state, ab, {"name": "tiny-v2"})
    prompts = [q for q, _ in TINY_PAIRS] + ["Ordnungszahl Eisen?", "abc", "Was ist Na?"]
    golden = make_golden(tmp, prompts, max_len=40, facts_bytes=chem)
    files["tiny_v2.utny"] = tmp.read_bytes()
    tmp.unlink()
    (files["q_tiny.utny"], files["q_tiny_qcases.tsv"], files["q_tiny.utqc"],
     files["q_tiny_b_qcases.tsv"]) = train_q_tiny(chem)  # fmt: skip
    files["tiny_v2_golden.json"] = (json.dumps(golden, ensure_ascii=False,
                                               separators=(",", ":")) + "\n").encode()  # fmt: skip
    n_fn = sum(c["tokens"][:1] == [FN] for c in golden["cases"])
    print(f"tiny_v2: {n_fn}/{len(prompts)} golden cases start with <fn>", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument(
        "--kb-only", action="store_true", help="only the knowledge fixtures (no training)"
    )
    a = ap.parse_args()
    files = build(train=not (a.check or a.kb_only))
    bad = []
    for name, data in files.items():
        path = FIXTURES / name
        if a.check and name.startswith(("tiny_v2", "q_tiny")):
            continue
        if a.check:
            if not path.exists() or path.read_bytes() != data:
                bad.append(name)
        else:
            path.write_bytes(data)
            print(f"wrote {path} ({len(data)} B)")
    if bad:
        print("fixtures out of date: " + ", ".join(bad), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    np.set_printoptions(linewidth=200)
    sys.exit(main())
