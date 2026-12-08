"""specs/011 FR-017/FR-018 / research R8: n-gram table, PPM prediction, mixer size."""

import numpy as np

from ultratiny.lab.mixer import gate_params
from ultratiny.lab.ngram import build, ppm


def _tokens(n=20000, seed=1):
    rng = np.random.default_rng(seed)
    base = rng.integers(10, 40, size=50)
    return np.tile(base, n // 50)[:n] + (rng.random(n) < 0.05) * 3


def test_build_is_deterministic():
    t = _tokens()
    a, b = build(t, 64 * 1024), build(t, 64 * 1024)
    assert a.data == b.data and len(a.data) == 64 * 1024 and a.rows == 2048


def test_ppm_is_a_distribution_and_reads_8_rows():
    t = _tokens()
    tb = build(t, 64 * 1024)
    tb.reads = 0
    for i in range(20, 60):
        p, q, f = ppm(tb, list(t[i - 8 : i]), 92)
        assert abs(p.sum() - 1) < 1e-9 and abs(q.sum() - 1) < 1e-9 and (p > 0).all()
    assert tb.reads == 40 * 8


def test_repeated_text_is_predicted_well():
    t = _tokens()
    tb = build(t, 64 * 1024)
    bits = [-np.log2(ppm(tb, list(t[i - 8 : i]), 92)[0][t[i]]) for i in range(100, 300)]
    assert np.mean(bits) < 2.0


def test_mixer_is_tiny():
    assert gate_params() < 1000
