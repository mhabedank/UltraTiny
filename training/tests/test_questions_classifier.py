"""Design-B classifier (specs/009 contracts/classifier-format.md, task T036)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ultratiny.questions.classifier import (
    Classifier,
    buckets,
    features,
    fnv1a,
    round_div,
    train_classifier,
)

CHEM = Path(__file__).parents[2] / "models" / "chemie.utki"
PAIRS = [("Welche Ordnungszahl hat Kupfer?", "O"), ("Was ist N?", "s"), ("Hi", ""),
         ("Welche Elemente sind Halogene?", "D"), ("Wetter?", "")]  # fmt: skip


def test_features_and_hash():
    f = features(b"welche ordnungszahl hat 29 \x0e")
    assert b"Wwelche" in f and b"W##" in f and b"Bhat ##" in f and b"W\x0e" in f
    assert b"C^we" in f and not any(x.startswith(b"C") and b"\x0e" in x for x in f)
    assert fnv1a(b"") == 2166136261 and fnv1a(b"a") == 0xE40C292C
    assert all(0 <= b < 64 for b in buckets(b"a b c", 64))


@pytest.mark.parametrize("a, n, want", [(5, 2, 3), (-5, 2, -3), (4, 3, 1), (-4, 3, -1), (0, 7, 0)])
def test_round_div(a, n, want):
    assert round_div(a, n) == want


@pytest.fixture(scope="module")
def qc():
    img = CHEM.read_bytes()
    from ultratiny.knowledge.image import Image

    letters = {v.letter for v in Image(img).views}
    pairs = [(q, c if c in letters or c == "" else "") for q, c in PAIRS]
    return train_classifier(pairs * 8, pairs, img, 3, n_buckets=64, dim=8, epochs=20,
                            log=lambda *_: None)  # fmt: skip


def test_round_trip_and_determinism(qc):
    c, rep = qc
    b = c.to_bytes()
    back = Classifier.from_bytes(b)
    assert back is not None and back.letters.count("") == 1 and back.to_bytes() == b
    c2, _ = train_classifier([(q, x) for q, x in PAIRS] * 8, list(PAIRS), CHEM.read_bytes(), 3,
                             n_buckets=64, dim=8, epochs=20, log=lambda *_: None)  # fmt: skip
    assert c2.to_bytes() == b
    assert rep["size"] == len(b) and rep["int8_val_acc"] >= rep["float_val_acc"] - 0.01


def test_corrupt_is_rejected(qc):
    b = bytearray(qc[0].to_bytes())
    b[-1] ^= 1
    assert Classifier.from_bytes(bytes(b)) is None
    assert Classifier.from_bytes(b"UTKI" + bytes(60)) is None
