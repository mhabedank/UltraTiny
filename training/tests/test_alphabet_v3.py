"""UTNY v3 alphabet with slot markers (specs/009 contracts/model-io.md §1, task T013)."""

from __future__ import annotations

import numpy as np
import pytest

from ultratiny.alphabet import FN, MARKER0, Alphabet
from ultratiny.config import ModelConfig
from ultratiny.export import read_model, write_model


def test_marker_ids_and_round_trip():
    ab = Alphabet(fn=True, markers=9)  # chemistry: 4 classes
    assert ab.n_special == 15 and ab.vocab_size == 102
    ids = ab.encode("was ist \x0f?\x01O\x0e")
    assert ids[8] == MARKER0 + 1 and ids[10] == FN and ids[12] == MARKER0
    assert ab.decode(ids) == "was ist \x0f?\x01O\x0e"
    assert ab.is_marker(MARKER0 + 8) and not ab.is_marker(MARKER0 + 9)
    assert ab.encode("\x17") == [4]  # marker 9 does not exist: <unk>


def test_from_code_points():
    for m in (0, 3, 9, 17):
        ab = Alphabet(fn=True, markers=m) if m else Alphabet(fn=True)
        back = Alphabet.from_code_points(ab.code_points())
        assert back.markers == m and back.fn and back.symbols == ab.symbols
    with pytest.raises(ValueError):
        Alphabet(fn=False, markers=3)
    with pytest.raises(ValueError):
        Alphabet(fn=True, markers=4)


def test_write_read_v3(tmp_path):
    ab = Alphabet(fn=True, markers=5)
    cfg = ModelConfig(vocab_size=ab.vocab_size, d_model=16, n_layers=1, n_heads=2, d_ff=32,
                      ctx_len=16)  # fmt: skip
    rng = np.random.default_rng(0)
    from ultratiny.model import TinyLM

    state = {k: rng.standard_normal(v.shape).astype(np.float32) * 0.1
             for k, v in TinyLM(cfg).state_dict().items()}  # fmt: skip
    p = tmp_path / "m.utny"
    write_model(p, cfg, state, ab, {"topic": "schach", "codes": "0011aabb", "classes": "2"})
    assert p.read_bytes()[4] == 3
    mf = read_model(p)
    assert mf.alphabet.markers == 5 and mf.meta["codes"] == "0011aabb"
