"""Candidate sizes and shapes (research R2, R3; data-model.md CoreShape).

Depth is fixed per size, d_ff = 3·d unless the size rule needs another multiple of 8, d is the
smallest-error multiple of 8 (16 for transformers, 4 heads) within ±10 % of the target. T1 keeps
T0's depth and width with a smaller K/V head (16/12/8) and, only if needed, a shorter context, so
that its arena is at most half of T0's.
"""

from __future__ import annotations

import tomllib
from dataclasses import asdict, dataclass
from pathlib import Path

from ..config import ModelConfig
from ..reference import arena_size
from . import CORES, SIZES

LAYERS = {"60k": 2, "200k": 3, "600k": 4, "tiny": 1}
TARGETS = {**SIZES, "tiny": 6_000}
TOL = 0.10
T0_CTX = 104
REC_CTX = 104  # recurrent cores: console question limit only (research R6)
S_HEADS = 4
R_HEAD = 8
R_RANK = 16
SHAPES_FILE = Path(__file__).resolve().parents[3] / "configs" / "lab" / "shapes.toml"


@dataclass(frozen=True)
class Shape:
    core: str
    size: str
    vocab: int
    d_model: int
    n_layers: int
    d_ff: int
    n_heads: int = 0  # transformers: attention heads; S: cell heads
    ctx_len: int = REC_CTX
    head: int = 0  # R: head size
    rank: int = 0  # R: low rank of decay / rate
    eps: float = 1e-5

    @property
    def params(self) -> int:
        return count_params(self)

    def model_config(self) -> ModelConfig:
        """Transformer shapes as the product ModelConfig (T0/T1 export to UTNY)."""
        if self.core not in ("T0", "T1"):
            raise ValueError(f"{self.core} is not a transformer")
        return ModelConfig(
            vocab_size=self.vocab,
            d_model=self.d_model,
            n_layers=self.n_layers,
            n_heads=self.n_heads,
            n_kv_heads=1,
            d_ff=self.d_ff,
            ctx_len=self.ctx_len,
            norm_eps=self.eps,
        )

    def to_dict(self) -> dict:
        d = asdict(self)
        d["params"] = self.params
        return d


def count_params(s: Shape) -> int:
    d, ff, L, V = s.d_model, s.d_ff, s.n_layers, s.vocab
    ffn = 2 * d * ff + d  # w1, w2, ffn norm
    if s.core in ("T0", "T1"):
        hd = d // s.n_heads
        per = d + 2 * d * d + 2 * d * hd + ffn  # attn norm, wq, wo, wk, wv
        return V * d + s.ctx_len * d + L * per + d
    if s.core == "G":
        per = d + 3 * d * d + ffn  # norm, Wz, Wc, Wo
    elif s.core == "S":
        hd = d // s.n_heads
        per = d + 4 * d * d + 4 * d * hd + d * d + ffn  # norm, W (i,f,z,o), R (block diag), Wo
    elif s.core == "R":
        r = s.rank
        # norm, 5 shift mixes, Wr Wk Wv Wo, decay (A,B,bias), rate (A,B,bias); channel mix: norm,
        # mix, W1, W2 (no ffn norm of the generic block: the channel-mix norm takes its place)
        per = d + 5 * d + 4 * d * d + 2 * (2 * d * r + d) + d + d + 2 * d * ff
    else:
        raise ValueError(s.core)
    return V * d + L * per + d


def _make(core: str, size: str, vocab: int, d: int, ff: int, ctx: int = REC_CTX) -> Shape:
    L = LAYERS[size]
    if core == "T0":
        return Shape(core, size, vocab, d, L, ff, n_heads=4, ctx_len=T0_CTX)
    if core == "T1":
        raise ValueError("T1 is derived from T0 (t1_from_t0)")
    if core == "S":
        return Shape(core, size, vocab, d, L, ff, n_heads=S_HEADS)
    if core == "R":
        return Shape(core, size, vocab, d, L, ff, head=R_HEAD, rank=R_RANK)
    return Shape(core, size, vocab, d, L, ff)


def _search(core: str, size: str, vocab: int, step: int) -> Shape:
    from .costs import MODEL_LIMIT, costs  # costs imports this module

    target = TARGETS[size]
    best, best_key = None, None
    for d in range(step, 513, step):
        for ff in range(max(8, 2 * d), 4 * d + 1, 8):
            s = _make(core, size, vocab, d, ff)
            err = abs(s.params - target) / target
            if err > (0.5 if size == "tiny" else TOL):  # tiny: smoke runs only
                continue
            if costs(s)["weight_bytes"] > MODEL_LIMIT:  # same flash budget for every core
                continue
            key = (abs(ff - 3 * d), err)
            if best_key is None or key < best_key:
                best, best_key = s, key
    if best is None:
        raise ValueError(f"no shape for {core} {size} within ±{TOL:.0%}")
    return best


def t1_from_t0(t0: Shape) -> Shape:
    """T1: T0's width and depth, MQA with a smaller head and full context if that keeps the arena
    at most half of T0's (heads 16, 12, 8), else the longest context with head 8. d_ff then grows
    in steps of 8 until the size is within the tolerance again (the smaller K/V loses weights)."""
    limit = arena_size(t0.model_config()) // (1 if t0.size == "tiny" else 2)  # tiny: smoke only
    tol = 0.5 if t0.size == "tiny" else TOL
    target = TARGETS[t0.size]
    for ctx in range(t0.ctx_len, 7, -1):
        for hd in (16, 12, 8):
            if t0.d_model % hd:
                continue
            base = Shape(
                "T1",
                t0.size,
                t0.vocab,
                t0.d_model,
                t0.n_layers,
                t0.d_ff,
                n_heads=t0.d_model // hd,
                ctx_len=ctx,
            )
            for ff in range(t0.d_ff, 4 * t0.d_model + 1, 8):
                s = Shape(**{**asdict(base), "d_ff": ff})
                if arena_size(s.model_config()) > limit:
                    break
                if abs(s.params - target) / target <= tol:
                    return s
    raise ValueError(f"no T1 shape for {t0.size}: arena <= {limit} B and size within tolerance")


def find_shape(core: str, size: str, vocab: int) -> Shape:
    if core == "T0" and size == "600k":
        return _make("T0", size, vocab, 128, 384)  # today's model, unchanged
    if core in ("T0", "T1"):
        t0 = find_shape("T0", size, vocab) if size == "600k" else _search("T0", size, vocab, 16)
        return t0 if core == "T0" else t1_from_t0(t0)
    # S: head = d / 4 must be a multiple of 4 (32-bit loads of int8 rows on the board)
    return _search(core, size, vocab, 16 if core == "S" else 8)


def table(vocabs: list[int], sizes=("60k", "200k", "600k")) -> list[Shape]:
    return [find_shape(c, z, v) for v in vocabs for z in sizes for c in CORES]


def write_table(shapes: list[Shape], path: Path = SHAPES_FILE) -> None:
    lines = ["# Generated by `ut lab shapes --write` (specs/011 research R3). Do not edit.", ""]
    for s in shapes:
        lines.append(f'[{s.core}."{s.size}".v{s.vocab}]')
        for k, v in s.to_dict().items():
            if k in ("core", "size", "vocab"):
                continue
            lines.append(f"{k} = {v}")
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def load_shape(core: str, size: str, vocab: int, path: Path = SHAPES_FILE) -> Shape:
    """Committed shape if present (keeps runs comparable), else computed."""
    if path.exists():
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
        row = raw.get(core, {}).get(size, {}).get(f"v{vocab}")
        if row:
            row = {k: v for k, v in row.items() if k != "params"}
            return Shape(core=core, size=size, vocab=vocab, **row)
    return find_shape(core, size, vocab)
