"""specs/011 FR-007 / research R5: steppers equal the PyTorch cores; table rules; StepRef."""

import numpy as np
import pytest
import torch

from ultratiny.alphabet import Alphabet
from ultratiny.lab.cores import build_core, ternarize_state
from ultratiny.lab.intsim import (
    SIG_LUT,
    FloatStepper,
    IntStepper,
    lut_index,
    lut_sigmoid,
)
from ultratiny.lab.shapes import find_shape
from ultratiny.lab.stepref import StepRef


def _model(core, size="tiny", vocab=98, seed=0):
    torch.manual_seed(seed)
    s = find_shape(core, size, vocab)
    m = build_core(s).eval()
    with torch.no_grad():
        for p in m.parameters():
            p.add_(torch.randn_like(p) * 0.05)
    return s, m, {k: v.detach().numpy() for k, v in m.state_dict().items()}


@pytest.mark.parametrize("core", ["G", "S", "R"])
def test_float_stepper_equals_torch(core):
    s, m, sd = _model(core, "60k")
    toks = list(np.random.RandomState(1).randint(0, s.vocab, 24))
    ref = m(torch.tensor([toks]))[0].detach().numpy()
    st = FloatStepper(s, sd)
    for i, t in enumerate(toks):
        np.testing.assert_allclose(st.feed(t), ref[i], atol=1e-4)


@pytest.mark.parametrize("core", ["G", "S", "R"])
def test_int_stepper_close_to_float(core):
    s, _, sd = _model(core)
    fs, ist = FloatStepper(s, sd), IntStepper(s, sd)
    toks = list(np.random.RandomState(2).randint(0, s.vocab, 20))
    worst = max(np.abs(fs.feed(t) - ist.feed(t)).max() for t in toks)
    assert worst < 0.2


def test_table_index_rule():
    x = np.array([-100, -8, -0.03, 0, 0.03125, 0.04, 7.99, 100], dtype=np.float32)
    idx = lut_index(x)
    assert idx.min() >= 0 and idx.max() <= 255
    assert idx[0] == 0 and idx[-1] == 255
    assert idx[3] == 128 and idx[4] == 129  # 0.03125·16 + 0.5 = 1.0 → floor 1
    assert abs(SIG_LUT[128] - 0.5) < 1e-7
    assert np.all(np.diff(lut_sigmoid(np.linspace(-9, 9, 50).astype(np.float32))) >= 0)


def test_stepref_answers_like_the_console():
    s, _, sd = _model("G")
    ab = Alphabet.for_vocab(s.vocab)
    ref = StepRef(IntStepper(s, sd), ab, 104, {"margin": "0"})
    out = ref.generate_ids(ab.prompt_ids("Hallo"), max_len=5)
    assert 1 <= len(out["tokens"]) <= 5
    with pytest.raises(ValueError):
        ref.generate_ids([1] * 104)


def test_ternary_state_has_three_levels_per_row():
    s, _, sd = _model("G")
    t = ternarize_state(sd)
    w = t["blocks.0.wz.weight"]
    for row in w:
        levels = np.unique(np.round(row / np.abs(row).max(), 6)) if np.abs(row).max() else [0]
        assert set(np.asarray(levels).tolist()) <= {-1.0, 0.0, 1.0}
