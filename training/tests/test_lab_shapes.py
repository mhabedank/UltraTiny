"""specs/011 FR-005/FR-006: candidate shapes, sizes and the committed shape table."""

import pytest

from ultratiny.lab import CORES, SIZES
from ultratiny.lab.costs import MODEL_LIMIT, costs, full_costs
from ultratiny.lab.shapes import SHAPES_FILE, TARGETS, find_shape, load_shape
from ultratiny.reference import arena_size


@pytest.mark.parametrize("size", list(SIZES))
@pytest.mark.parametrize("core", CORES)
def test_size_within_tolerance_and_budget(core, size):
    s = find_shape(core, size, 98)
    assert abs(s.params / TARGETS[size] - 1) <= 0.10
    assert costs(s)["weight_bytes"] <= MODEL_LIMIT
    assert s.d_model % (16 if core in ("T0", "T1", "S") else 8) == 0


@pytest.mark.parametrize("size", list(SIZES))
def test_t1_arena_at_most_half_of_t0(size):
    t0, t1 = find_shape("T0", size, 98), find_shape("T1", size, 98)
    assert arena_size(t1.model_config()) <= arena_size(t0.model_config()) // 2


def test_t0_600k_is_todays_model():
    s = find_shape("T0", "600k", 98)
    assert (s.d_model, s.n_layers, s.d_ff, s.n_heads, s.ctx_len) == (128, 4, 384, 4, 104)


def test_committed_table_is_current():
    assert SHAPES_FILE.exists()
    for core in CORES:
        for size in SIZES:
            assert load_shape(core, size, 98) == find_shape(core, size, 98), (core, size)


def test_eligibility_pending_without_board():
    c = full_costs(find_shape("G", "200k", 98))
    assert c["us_per_char"]["status"] == "not_measured"
    assert c["eligible"] == {"flash": "ok", "arena": "ok", "time": "pending"}
