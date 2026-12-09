"""Costs of one character step per candidate (research R13; data-model.md Costs).

Counts are exact for the lab step as written in intsim.py / utlab_cores.c (and for T0/T1 as in
reference.py / forward.c at the given context position). Time per character comes only from board
results: the measured step of the same core and size, else per-operation costs fitted on board
kernels (marked "estimate"), else "not measured" (FR-023).
"""

from __future__ import annotations

from ..reference import arena_size
from .shapes import Shape

MODEL_LIMIT = 619_315  # mapped model area − 10 % (spec 007 budget rule)
ARENA_LIMIT = 35_840  # ≤ 35 KB and ≥ 10 % reserve
US_PER_CHAR_LIMIT = 200_000  # ≥ 5 characters per second


def a16(n: int) -> int:
    return (n + 15) & ~15


def _mats(s: Shape) -> list[tuple[str, int, int]]:
    """(name, rows, cols) of every int8 matrix a step touches, in step order."""
    d, ff, V = s.d_model, s.d_ff, s.vocab
    out = []
    for _ in range(s.n_layers):
        if s.core in ("T0", "T1"):
            hd = d // s.n_heads
            out += [("wq", d, d), ("wk", hd, d), ("wv", hd, d), ("wo", d, d)]
        elif s.core == "G":
            out += [("wz", d, d), ("wc", d, d), ("wo", d, d)]
        elif s.core == "S":
            hd = d // s.n_heads
            out += [("w", 4 * d, d), ("r", s.n_heads * 4 * hd, hd), ("wo", d, d)]
        elif s.core == "R":
            r = s.rank
            out += [
                ("wr", d, d),
                ("wk", d, d),
                ("wv", d, d),
                ("aw", r, d),
                ("bw", d, r),
                ("aa", r, d),
                ("ba", d, r),
                ("wo", d, d),
            ]
        out += [("w1", ff, d), ("w2", d, ff)]
    out.append(("head", V, d))
    return out


def lab_arena(s: Shape) -> int:
    """Arena of one recurrent step; must equal utlab_arena_size() in runtime/lab/utlab_cores.c."""
    d, ff, V, L = s.d_model, s.d_ff, s.vocab, s.n_layers
    state = {"G": L * d, "S": 3 * L * d, "R": L * d * s.head + 2 * L * d}[s.core]
    hd = d // 4 if s.core == "S" else s.head
    lr = max(4 * hd, s.rank)
    gate = {"G": d, "S": 4 * d, "R": 5 * d}[s.core]
    n = a16(4 * state) + 3 * a16(4 * d) + a16(4 * gate) + a16(4 * ff) + a16(4 * V)
    n += a16(max(d, ff)) + a16(4 * lr)
    if s.core == "R":
        n += a16(4 * 5 * d)
    return n


def costs(s: Shape, pos: int | None = None) -> dict:
    d, V, L = s.d_model, s.vocab, s.n_layers
    mats = _mats(s)
    macs = sum(r * c for _, r, c in mats)
    rows = sum(r for _, r, _ in mats)
    weight_bytes = s.params + 4 * (rows - V)  # int8 weights + f32 scale per row (+ emb rows)
    weight_bytes += 4 * V  # embedding/head scales
    lookups, fl = 0, {"rescale": 2 * rows, "rmsnorm": 3 * d * (2 * L + 1), "quantize": 0}
    fl["quantize"] = 2 * sum(c for _, _, c in mats)
    if s.core in ("T0", "T1"):
        p = s.ctx_len // 2 if pos is None else pos  # average position over a full context
        hd = d // s.n_heads
        att = L * s.n_heads * p * hd  # q·k int8 MACs, plus as many float MACs for p·v
        macs += att
        fl["attention"] = L * s.n_heads * p * (hd + 6)  # p·v sums, scaling, exp polynomial
        state = 0
        arena = arena_size(s.model_config())
        max_q: int | str = s.ctx_len - 34
    else:
        if s.core == "G":
            per_l, fl_l, state_l = d, 4 * d, d
        elif s.core == "S":
            per_l, fl_l, state_l = 4 * d, 9 * d, 3 * d
        else:
            hd = s.head
            per_l = 2 * d + s.rank
            fl_l = 5 * 2 * d + d * (3 * hd + 2 * hd * 4) + 6 * d
            state_l = d * hd + 2 * d
        lookups = L * per_l
        fl["cell"] = L * fl_l
        state = 4 * L * state_l
        arena = lab_arena(s)
        max_q = "state"
    flash = weight_bytes - 4 * V - s.vocab * d + d  # one embedding row is read, not all rows
    flash += V * d + 4 * V  # the tied head reads the whole embedding
    return {
        "weight_bytes": int(weight_bytes),
        "state_bytes": int(state),
        "arena_bytes": int(arena),
        "macs": int(macs),
        "flash_bytes_per_char": int(flash),
        "table_lookups": int(lookups),
        "float_ops": {k: int(v) for k, v in sorted(fl.items())},
        "max_question": max_q,
    }


def us_per_char(s: Shape, c: dict, board: list[dict] | None) -> dict:
    """Board time per character (FR-009, research R13)."""
    if not board:
        return {"status": "not_measured", "reason": "no board result"}
    by = {e["bench"]: e for e in board if e.get("us_median") is not None}
    steps = [
        e
        for e in board
        if e.get("core") == s.core and e.get("size") == s.size and e.get("us_median") is not None
    ]
    if steps:  # the measured step of this core and size; position 50 if present
        e = max(steps, key=lambda x: x.get("pos", 0))
        p = e.get("params") or s.params
        if p == s.params:
            return {"value": round(e["us_median"], 1), "source": "board"}
        # same core and size, other vocabulary (another topic): scaled by the parameter count
        return {"value": round(e["us_median"] * s.params / p, 1), "source": "board_scaled"}
    if s.core == "T0" and s.size == "600k" and "total@52" in by:
        return {"value": by["total@52"]["us_median"], "source": "board"}  # today's model shape
    mac = by.get("matvec/int8/512x128")
    if mac is None:
        return {"status": "not_measured", "reason": "no int8 matvec on the board"}
    per_mac = mac["us_median"] / (512 * 128)
    fsig = by.get("float/sigmoid")
    per_float = fsig["us_median"] / 256 / 8 if fsig else None  # ≈ 8 float ops per sigmoid
    tsig = by.get("table/sigmoid")
    per_lut = tsig["us_median"] / 256 if tsig else 0.0
    if per_float is None:
        return {"status": "not_measured", "reason": "no float timing on the board"}
    us = c["macs"] * per_mac + sum(c["float_ops"].values()) * per_float
    us += c["table_lookups"] * per_lut
    return {"value": round(us, 1), "source": "estimate"}


# Rough speed (not a measurement): the one board value we have is today's model, T0 at 600K,
# T2 = 4.8 characters/s (bench/results/chemie-nodemcu_chemie_board_20261124.json), i.e. ~208 ms
# per answer character at about position 40. Every candidate is scaled from it by its operations
# per character: int8 MACs + table lookups + FLOAT_WEIGHT × software float operations. The weight
# is an assumption until the board split (story 1) measures it.
BASE_MS = 1000 / 4.8
BASE_POS = 40
FLOAT_WEIGHT = 10.0


def rough_ops(s: Shape) -> float:
    c = costs(s, pos=BASE_POS if s.core in ("T0", "T1") else None)
    return c["macs"] + c["table_lookups"] + FLOAT_WEIGHT * sum(c["float_ops"].values())


def rough_ms(s: Shape) -> float:
    """Rough time per character on the board (ms), scaled from the measured T0 600K."""
    from .shapes import find_shape

    base = find_shape("T0", "600k", s.vocab)
    return BASE_MS * rough_ops(s) / rough_ops(base)


def eligible(c: dict, us: dict) -> dict:
    t = (
        "pending"
        if us.get("value") is None
        else ("ok" if us["value"] <= US_PER_CHAR_LIMIT else "over")
    )
    return {
        "flash": "ok" if c["weight_bytes"] <= MODEL_LIMIT else "over",
        "arena": "ok" if c["arena_bytes"] <= ARENA_LIMIT else "over",
        "time": t,
    }


def full_costs(s: Shape, board: list[dict] | None = None) -> dict:
    c = costs(s)
    us = us_per_char(s, c, board)
    c["us_per_char"] = us
    c["eligible"] = eligible(c, us)
    return c
