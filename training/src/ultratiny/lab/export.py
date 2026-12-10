"""UTLB lab weight image, golden logits and expected kernel checksums (contracts/lab-image.md).

The image holds exactly the numbers `intsim.IntStepper` uses (int8 rows + f32 scales from
`quant.quantize_rows`, f32 vectors, the σ/tanh tables), in the tensor order of
runtime/lab/utlab.h, plus an optional matvec test section (research R11).
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

import numpy as np

from ..quant import quantize_rows, quantize_vector
from ..reference import matvec
from .costs import lab_arena
from .intsim import SIG_LUT, TANH_LUT, IntStepper, lut_sigmoid, lut_tanh
from .shapes import Shape, find_shape

F32 = np.float32
CORE_ID = {"G": 1, "S": 2, "R": 3}
KIND_Q8, KIND_F32 = 0, 1
LEVELS = np.array([-2, -1, 1, 2], dtype=np.int32)
TEST_ROWS = (128, 512)
TEST_COLS = 128


def tensor_order(shape: Shape) -> list[tuple[str, int]]:
    """(state-dict key or table name, kind) in the order of utlab.h."""
    out = [("@sig", KIND_F32), ("@tanh", KIND_F32), ("tok_emb.weight", KIND_Q8)]
    for li in range(shape.n_layers):
        p = f"blocks.{li}."
        if shape.core == "G":
            names = [("norm.weight", 1), ("wz.weight", 0), ("wc.weight", 0), ("wo.weight", 0)]
        elif shape.core == "S":
            names = [("norm.weight", 1), ("w.weight", 0), ("r.weight", 0), ("wo.weight", 0)]
        else:
            names = [
                ("norm.weight", 1),
                ("mix", 1),
                ("wr.weight", 0),
                ("wk.weight", 0),
                ("wv.weight", 0),
                ("aw.weight", 0),
                ("bw.weight", 0),
                ("bias_w", 1),
                ("aa.weight", 0),
                ("ba.weight", 0),
                ("bias_a", 1),
                ("wo.weight", 0),
                ("cnorm.weight", 1),
                ("cmix", 1),
                ("w1.weight", 0),
                ("w2.weight", 0),
            ]
        if shape.core in ("G", "S"):
            names += [("ffn.norm.weight", 1), ("ffn.w1.weight", 0), ("ffn.w2.weight", 0)]
        out += [(p + n, k) for n, k in names]
    out.append(("final_norm.weight", KIND_F32))
    return out


class _Buf:
    def __init__(self, start: int):
        self.parts: list[bytes] = []
        self.off = start

    def add(self, data: bytes) -> int:
        at = self.off
        pad = (-len(data)) % 4
        self.parts.append(data + b"\0" * pad)
        self.off += len(data) + pad
        return at


def _test_section(buf: _Buf, seed: int) -> int:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(TEST_COLS).astype(F32)
    off_x = buf.add(x.tobytes())
    blocks = []
    for rows in TEST_ROWS:
        w = rng.standard_normal((rows, TEST_COLS)).astype(F32)
        q8, s8 = quantize_rows(w)
        b2codes, s2 = bit2_quantize(w)
        tp, st = ternary_quantize(w)
        o = [
            buf.add(q8.tobytes()),
            buf.add(s8.astype(F32).tobytes()),
            buf.add(pack_bit2(b2codes).tobytes()),
            buf.add(s2.tobytes()),
            buf.add(pack_ternary(tp).tobytes()),
            buf.add(st.tobytes()),
        ]
        blocks.append((rows, TEST_COLS, *o))
    head = struct.pack("<II", len(blocks), off_x)
    for b in blocks:
        head += struct.pack("<8I", *b)
    return buf.add(head)


def bit2_quantize(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    s = (np.abs(w).max(axis=1) / 2).astype(F32)
    s[s == 0] = 1
    codes = np.abs((w / s[:, None])[..., None] - LEVELS[None, None, :]).argmin(-1)
    return codes.astype(np.uint32), s


def ternary_quantize(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    s = np.maximum(np.abs(w).mean(axis=1), 1e-8).astype(F32)
    return np.clip(np.round(w / s[:, None]), -1, 1).astype(np.int32), s


def pack_bit2(codes: np.ndarray) -> np.ndarray:
    rows, cols = codes.shape
    c = codes.reshape(rows, cols // 16, 16).astype(np.uint32)
    return (c << (2 * np.arange(16, dtype=np.uint32))).sum(-1).astype(np.uint32)


def pack_ternary(t: np.ndarray) -> np.ndarray:
    rows, cols = t.shape
    g = t.reshape(rows, cols // 32, 32)
    bit = np.uint64(1) << np.arange(32, dtype=np.uint64)
    plus = ((g == 1).astype(np.uint64) * bit).sum(-1).astype(np.uint32)
    minus = ((g == -1).astype(np.uint64) * bit).sum(-1).astype(np.uint32)
    return np.stack([plus, minus], -1).reshape(rows, -1)


def write_image(
    shape: Shape, state: dict, path: Path, random: bool = False, kernels: bool = True, seed: int = 1
) -> bytes:
    if shape.core not in CORE_ID:
        raise ValueError("UTLB holds G, S or R cores")
    order = tensor_order(shape)
    t_off = 64
    buf = _Buf(t_off + 16 * len(order))
    table = []
    for key, kind in order:
        if key == "@sig" or key == "@tanh":
            v = SIG_LUT if key == "@sig" else TANH_LUT
            table.append((0, buf.add(v.astype(F32).tobytes()), 1, len(v), KIND_F32))
            continue
        v = np.asarray(state[key], dtype=F32)
        if kind == KIND_F32:
            flat = v.reshape(-1)
            table.append((0, buf.add(flat.tobytes()), 1, flat.size, KIND_F32))
        else:
            q, s = quantize_rows(v)
            oq = buf.add(q.tobytes())
            os_ = buf.add(s.astype(F32).tobytes())
            table.append((oq, os_, v.shape[0], v.shape[1], KIND_Q8))
    test_off = _test_section(buf, seed) if kernels else 0
    body = b"".join(struct.pack("<IIII", oq, os_, r | (c << 16), k) for oq, os_, r, c, k in table)
    body += b"".join(buf.parts)
    total = 64 + len(body)
    hd = shape.head if shape.core == "R" else (shape.n_heads if shape.core == "S" else 0)
    head = b"UTLB" + struct.pack(
        "<HBBHHHHHHIIIIIII",
        1,
        CORE_ID[shape.core],
        1 if random else 0,
        shape.vocab,
        shape.d_model,
        shape.n_layers,
        shape.d_ff,
        hd,
        shape.rank,
        shape.params,
        lab_arena(shape),
        t_off,
        len(order),
        test_off,
        total,
        zlib.crc32(body) & 0xFFFFFFFF,
    )
    head += struct.pack("<f", shape.eps)
    head += b"\0" * (64 - len(head))
    data = head + body
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(data)
    return data


# ---------------------------------------------------------------- golden and expected checksums


def golden_tokens(vocab: int, n: int = 40, seed: int = 7) -> list[int]:
    return [int(t) for t in np.random.default_rng(seed).integers(0, vocab, size=n)]


def write_golden(shape: Shape, state: dict, path: Path, tokens: list[int] | None = None) -> None:
    tokens = tokens or golden_tokens(shape.vocab)
    st = IntStepper(shape, state)
    lines = [f"UTLB-GOLDEN 1 {len(tokens)} {shape.vocab}"]
    for t in tokens:
        lg = st.feed(t).astype(F32)
        lines.append(f"{t} " + " ".join(f"{x:08x}" for x in lg.view(np.uint32)))
    Path(path).write_text("\n".join(lines) + "\n", encoding="ascii")


def _crc(v: np.ndarray) -> str:
    return f"{zlib.crc32(np.asarray(v, dtype=F32).tobytes()) & 0xFFFFFFFF:08x}"


def expected_checksums(shape: Shape, state: dict, seed: int = 1) -> list[tuple[str, str]]:
    """Checksums the C benchmarks must print for an image written with the same seed."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(TEST_COLS).astype(F32)
    xq, xs = quantize_vector(x)
    out = []
    for rows in TEST_ROWS:
        w = rng.standard_normal((rows, TEST_COLS)).astype(F32)
        q8, s8 = quantize_rows(w)
        out.append((f"matvec/int8/{rows}x{TEST_COLS}", _crc(matvec((q8, s8), xq, xs))))
        codes, s2 = bit2_quantize(w)
        acc = LEVELS[codes] @ xq.astype(np.int32)
        y2 = ((acc.astype(F32) * s2).astype(F32) * xs).astype(F32)
        out.append((f"matvec/bit2/{rows}x{TEST_COLS}", _crc(y2)))
        t, st = ternary_quantize(w)
        acc = t @ xq.astype(np.int32)
        out.append(
            (
                f"matvec/tern/{rows}x{TEST_COLS}",
                _crc(((acc.astype(F32) * st).astype(F32) * xs).astype(F32)),
            )
        )
        out.append((f"matvec/lut/{rows}x{TEST_COLS}", _crc(y2)))
    v = (F32(-8.0) + (np.arange(256, dtype=F32) + F32(0.5)) / F32(16.0)).astype(F32)
    out.append(("table/sigmoid", _crc(lut_sigmoid(v))))
    out.append(("table/tanh", _crc(lut_tanh(v))))
    stp = IntStepper(shape, state)
    V = shape.vocab
    for at in (1, 50):
        stp.reset()
        for i in range(1, at):
            stp.feed(6 + (i * 7) % (V - 6))
        lg = stp.feed(6 + (at * 7) % (V - 6))
        out.append((f"core/{shape.core}/{shape.params}@{at}", _crc(lg)))
    return out


def write_expected(shape: Shape, state: dict, path: Path, seed: int = 1) -> None:
    rows = expected_checksums(shape, state, seed)
    Path(path).write_text("".join(f"{n} {c}\n" for n, c in rows), encoding="ascii")


# ---------------------------------------------------------------- commands


def random_state(shape: Shape, seed: int, noise: float = 0.05) -> dict:
    import torch

    from .cores import build_core

    torch.manual_seed(seed)
    m = build_core(shape)
    with torch.no_grad():
        for p in m.parameters():
            p.add_(torch.randn_like(p) * noise)  # wider than init: gates leave the linear range
    return {k: v.detach().numpy().astype(F32) for k, v in m.state_dict().items()}


def export_random(
    core: str, size: str, vocab: int, seed: int, out: Path, golden: str | None = None
) -> None:
    shape = find_shape(core, size, vocab)
    state = random_state(shape, seed)
    write_image(shape, state, out, random=True, seed=seed)
    if golden:
        write_golden(shape, state, Path(golden))


def export_run(run_dir: Path, out: Path, golden: str | None = None) -> None:
    from .train import load_core

    shape, state, _ = load_core(run_dir)
    write_image(shape, state, out)
    if golden:
        write_golden(shape, state, Path(golden))
