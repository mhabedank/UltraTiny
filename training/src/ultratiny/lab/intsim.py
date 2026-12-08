"""One character step of the recurrent lab cores in NumPy (research R5).

`IntStepper` mirrors what a board kernel would do and is the oracle for runtime/lab/utlab_cores.c:
int8 weights with a float32 scale per row, int8 activations quantized per vector right before
every matmul, int32 accumulation, float32 rescale `(acc · w_scale) · x_scale` (reference.matvec),
RMSNorm/residuals/state in float32 with sequential sums, sigmoid and tanh from 256-entry float32
tables. `FloatStepper` runs the same step with float weights and exact σ/tanh; it equals the
PyTorch forward (tests/test_lab_cores.py).

An int32 accumulator cannot overflow here: |acc| ≤ 127² · cols < 2³¹ for cols < 133,000.
"""

from __future__ import annotations

import numpy as np

from ..quant import quantize_rows, quantize_vector
from ..reference import matvec, rmsnorm, seq_sum
from .shapes import Shape

F32 = np.float32
LUT_N = 256
LUT_STEP = F32(16.0)  # entries per unit: range ±8 in steps of 1/16
LUT_CLAMP = F32(9.0)


def _table(fn) -> np.ndarray:
    x = (np.arange(LUT_N, dtype=np.float64) - LUT_N // 2) / float(LUT_STEP)
    return fn(x).astype(F32)


SIG_LUT = _table(lambda x: 1.0 / (1.0 + np.exp(-x)))
TANH_LUT = _table(np.tanh)


def lut_index(x: np.ndarray) -> np.ndarray:
    """clamp(floor(x · 16 + 0.5) + 128, 0, 255), evaluated in float32 like floorf in C."""
    x = np.clip(np.asarray(x, dtype=F32), -LUT_CLAMP, LUT_CLAMP).astype(F32)
    i = np.floor((x * LUT_STEP).astype(F32) + F32(0.5)).astype(np.int32) + LUT_N // 2
    return np.clip(i, 0, LUT_N - 1)


def lut_sigmoid(x: np.ndarray) -> np.ndarray:
    return SIG_LUT[lut_index(x)]


def lut_tanh(x: np.ndarray) -> np.ndarray:
    return TANH_LUT[lut_index(x)]


def exact_sigmoid(x: np.ndarray) -> np.ndarray:
    return (1.0 / (1.0 + np.exp(-np.asarray(x, dtype=np.float64)))).astype(F32)


def exact_tanh(x: np.ndarray) -> np.ndarray:
    return np.tanh(np.asarray(x, dtype=np.float64)).astype(F32)


def seq_dot_rows(m: np.ndarray, v: np.ndarray) -> np.ndarray:
    """m @ v with a sequential float32 sum per row (like a plain C loop)."""
    return seq_sum((m * v[None, :]).astype(F32), axis=1)


class _Lin:
    """One weight matrix in int (rows + scales) or float form."""

    def __init__(self, w: np.ndarray, quant: bool):
        self.quant = quant
        self.rows, self.cols = w.shape
        if quant:
            self.q, self.s = quantize_rows(w)
        else:
            self.w = np.asarray(w, dtype=F32)

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=F32)
        if self.quant:
            xq, xs = quantize_vector(x)
            return matvec((self.q, self.s), xq, xs)
        return seq_dot_rows(self.w, x)

    def mv_q(self, xq: np.ndarray, xs: np.float32, r0: int, r1: int) -> np.ndarray:
        """Rows r0..r1 of the matrix times an already quantized vector (sLSTM heads)."""
        return matvec((self.q[r0:r1], self.s[r0:r1]), xq, xs)


class _Stepper:
    """Shared step machinery; subclasses set `quant`."""

    quant = True

    def __init__(self, shape: Shape, state: dict[str, np.ndarray]):
        self.shape = shape
        self.sd = {k: np.asarray(v, dtype=F32) for k, v in state.items()}
        q = self.quant
        self.sig = lut_sigmoid if q else exact_sigmoid
        self.tanh = lut_tanh if q else exact_tanh
        self.eps = F32(shape.eps)
        emb = self.sd["tok_emb.weight"]
        self.emb = _Lin(emb, q)
        self.lins: dict[str, _Lin] = {}
        for k, v in self.sd.items():
            if k.endswith(".weight") and v.ndim == 2 and k != "tok_emb.weight":
                self.lins[k[: -len(".weight")]] = _Lin(v, q)
        self.window = None
        self.reset()

    def vec(self, key: str) -> np.ndarray:
        return self.sd[key]

    def L(self, name: str) -> _Lin:
        return self.lins[name]

    def embed(self, tok: int) -> np.ndarray:
        if self.quant:
            return (self.emb.q[tok].astype(F32) * self.emb.s[tok]).astype(F32)
        return self.sd["tok_emb.weight"][tok].copy()

    def ffn(self, x: np.ndarray, pre: str, square: bool = False) -> np.ndarray:
        h = rmsnorm(x, self.vec(pre + "norm.weight"), self.eps)
        a = np.maximum(self.L(pre + "w1")(h), F32(0.0)).astype(F32)
        if square:
            a = (a * a).astype(F32)
        return (x + self.L(pre + "w2")(a)).astype(F32)

    def reset(self) -> None:
        d, n = self.shape.d_model, self.shape.n_layers
        self.st = np.zeros((n, d), dtype=F32)
        self.c = np.zeros((n, d), dtype=F32)
        self.n = np.zeros((n, d), dtype=F32)
        if self.shape.core == "R":
            H, hd = d // self.shape.head, self.shape.head
            self.S = np.zeros((n, H, hd, hd), dtype=F32)
            self.hprev = np.zeros((n, d), dtype=F32)
            self.h2prev = np.zeros((n, d), dtype=F32)

    # ------------------------------------------------------------------ cores

    def block_g(self, li: int, x: np.ndarray) -> np.ndarray:
        p = f"blocks.{li}."
        h = rmsnorm(x, self.vec(p + "norm.weight"), self.eps)
        z = self.sig(self.L(p + "wz")(h))
        c = self.L(p + "wc")(h)
        s = self.st[li]
        s = (((F32(1.0) - z) * s).astype(F32) + (z * c).astype(F32)).astype(F32)
        self.st[li] = s
        x = (x + self.L(p + "wo")(s)).astype(F32)
        return self.ffn(x, p + "ffn.")

    def block_s(self, li: int, x: np.ndarray) -> np.ndarray:
        p = f"blocks.{li}."
        d, H = self.shape.d_model, self.shape.n_heads
        hd = d // H
        h = rmsnorm(x, self.vec(p + "norm.weight"), self.eps)
        pre = self.L(p + "w")(h)
        rl = self.L(p + "r")
        rec = np.empty(4 * d, dtype=F32)
        if self.quant:
            sq, ss = quantize_vector(self.st[li])
        for hh in range(H):
            if self.quant:
                r = rl.mv_q(sq[hh * hd : (hh + 1) * hd], ss, hh * 4 * hd, (hh + 1) * 4 * hd)
            else:
                r = seq_dot_rows(rl.w[hh * 4 * hd : (hh + 1) * 4 * hd],
                                 self.st[li, hh * hd : (hh + 1) * hd])  # fmt: skip
            for j in range(4):
                rec[j * d + hh * hd : j * d + (hh + 1) * hd] = r[j * hd : (j + 1) * hd]
        g = (pre + rec).astype(F32)
        ig, fg = self.sig(g[:d]), self.sig(g[d : 2 * d])
        zg, og = self.tanh(g[2 * d : 3 * d]), self.sig(g[3 * d :])
        c = ((fg * self.c[li]).astype(F32) + (ig * zg).astype(F32)).astype(F32)
        n = ((fg * self.n[li]).astype(F32) + ig).astype(F32)
        s = ((og * c).astype(F32) / np.maximum(n, F32(1e-6))).astype(F32)
        self.c[li], self.n[li], self.st[li] = c, n, s
        x = (x + self.L(p + "wo")(s)).astype(F32)
        return self.ffn(x, p + "ffn.")

    def block_r(self, li: int, x: np.ndarray) -> np.ndarray:
        p = f"blocks.{li}."
        d, hd = self.shape.d_model, self.shape.head
        H = d // hd
        h = rmsnorm(x, self.vec(p + "norm.weight"), self.eps)
        xx = (self.hprev[li] - h).astype(F32)
        self.hprev[li] = h
        mix = self.vec(p + "mix")
        xr, xk, xv, xw, xa = ((h + (xx * mix[i]).astype(F32)).astype(F32) for i in range(5))
        r, k, v = self.L(p + "wr")(xr), self.L(p + "wk")(xk), self.L(p + "wv")(xv)
        tw = self.tanh(self.L(p + "aw")(xw))
        w = self.sig((self.L(p + "bw")(tw) + self.vec(p + "bias_w")).astype(F32))
        ta = self.L(p + "aa")(xa)
        a = self.sig((self.L(p + "ba")(ta) + self.vec(p + "bias_a")).astype(F32))
        y = np.empty(d, dtype=F32)
        for hh in range(H):
            sl = slice(hh * hd, (hh + 1) * hd)
            kh = k[sl]
            ss = seq_sum((kh * kh).astype(F32))
            inv = F32(F32(1.0) / np.sqrt(F32(ss + F32(1e-6))))
            kk = (kh * inv).astype(F32)
            S = self.S[li, hh]
            sk = seq_dot_rows(S, kk)
            akk = (a[sl] * kk).astype(F32)
            t1 = (S * w[sl][None, :]).astype(F32)
            t2 = (sk[:, None] * akk[None, :]).astype(F32)
            t3 = (v[sl][:, None] * kh[None, :]).astype(F32)
            S = ((t1 - t2).astype(F32) + t3).astype(F32)
            self.S[li, hh] = S
            y[sl] = seq_dot_rows(S, r[sl])
        x = (x + self.L(p + "wo")(y)).astype(F32)
        h2 = rmsnorm(x, self.vec(p + "cnorm.weight"), self.eps)
        xx2 = (self.h2prev[li] - h2).astype(F32)
        self.h2prev[li] = h2
        xk2 = (h2 + (xx2 * self.vec(p + "cmix")).astype(F32)).astype(F32)
        a2 = np.maximum(self.L(p + "w1")(xk2), F32(0.0)).astype(F32)
        a2 = (a2 * a2).astype(F32)
        return (x + self.L(p + "w2")(a2)).astype(F32)

    def feed(self, tok: int) -> np.ndarray:
        x = self.embed(tok)
        block = {"G": self.block_g, "S": self.block_s, "R": self.block_r}[self.shape.core]
        for li in range(self.shape.n_layers):
            x = block(li, x)
        h = rmsnorm(x, self.vec("final_norm.weight"), self.eps)
        return self.emb(h)

    def state_bytes(self) -> int:
        """Float32 state carried between characters (data-model.md Costs.state_bytes)."""
        d, n = self.shape.d_model, self.shape.n_layers
        per = {"G": d, "S": 3 * d, "R": d * self.shape.head + 2 * d}[self.shape.core]
        return 4 * n * per


class IntStepper(_Stepper):
    quant = True


class FloatStepper(_Stepper):
    quant = False


class TorchPrefixStepper:
    """Float transformer (T0/T1): the PyTorch forward over the whole prefix per character."""

    def __init__(self, model, ctx_len: int):
        import torch

        self.torch = torch
        self.model = model.eval()
        self.window = ctx_len
        self.reset()

    def reset(self) -> None:
        self.toks: list[int] = []

    def feed(self, tok: int) -> np.ndarray:
        self.toks.append(int(tok))
        with self.torch.no_grad():
            out = self.model(self.torch.tensor([self.toks]))[0, -1]
        return out.numpy().astype(F32)
