"""PyTorch candidate cores for the lab (research R2, R4).

T0/T1 are the product `TinyLM` (they export to UTNY). G (minGRU), S (sLSTM with sigmoid gates)
and R (RWKV-7 style, head 8) are stacks of pre-RMSNorm residual blocks with a tied embedding /
output head and no position embedding. The recurrence is a plain loop over time; the step math is
written so that `lab/intsim.py` can mirror it operation by operation.

`weights` selects the fake quantization used in training: "float" (none), "int8" (per-row int8
weights + per-vector int8 activations, as model.py QAT) or "ternary" (BitNet b1.58: absmean scale
per row, weights in {-1, 0, +1}, int8 activations; research R12).
"""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F
from torch import nn

from ..model import RMSNorm, TinyLM, _round_ste, fq_rows, fq_vec
from .shapes import Shape

RECURRENT = ("G", "S", "R")


def fq_ternary(w: torch.Tensor) -> torch.Tensor:
    scale = w.detach().abs().mean(dim=-1, keepdim=True).clamp_min(1e-8)
    return torch.clamp(_round_ste(w / scale), -1, 1) * scale


class QLin(nn.Linear):
    """Linear without bias whose weights/inputs are fake-quantized according to `mode`."""

    def __init__(self, n_in: int, n_out: int):
        super().__init__(n_in, n_out, bias=False)
        self.mode = "float"

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.mode == "float":
            return F.linear(x, self.weight)
        w = fq_ternary(self.weight) if self.mode == "ternary" else fq_rows(self.weight)
        return F.linear(fq_vec(x), w)


class FFN(nn.Module):
    def __init__(self, d: int, ff: int, eps: float, square: bool = False):
        super().__init__()
        self.norm = RMSNorm(d, eps)
        self.w1 = QLin(d, ff)
        self.w2 = QLin(ff, d)
        self.square = square

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        a = F.relu(self.w1(self.norm(x)))
        return self.w2(a * a if self.square else a)


class GBlock(nn.Module):
    """minGRU: z = σ(Wz h), c = Wc h, s = (1 − z)·s + z·c, y = Wo s."""

    def __init__(self, s: Shape):
        super().__init__()
        d = s.d_model
        self.norm = RMSNorm(d, s.eps)
        self.wz = QLin(d, d)
        self.wc = QLin(d, d)
        self.wo = QLin(d, d)
        self.ffn = FFN(d, s.d_ff, s.eps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.norm(x)
        z = torch.sigmoid(self.wz(h))
        c = self.wc(h)
        st = torch.zeros_like(x[:, 0])
        out = []
        for t in range(x.shape[1]):
            st = (1 - z[:, t]) * st + z[:, t] * c[:, t]
            out.append(st)
        x = x + self.wo(torch.stack(out, 1))
        return x + self.ffn(x)


class SBlock(nn.Module):
    """sLSTM with sigmoid gates and a block-diagonal recurrent matrix (research R2):
    pre = W h + R s_prev; i, f, o = σ(·); z = tanh(·); c = f·c + i·z; n = f·n + i;
    s = o·c / max(n, eps); y = Wo s."""

    N_EPS = 1e-6

    def __init__(self, sh: Shape):
        super().__init__()
        d, H = sh.d_model, sh.n_heads
        self.H, self.hd = H, d // H
        self.norm = RMSNorm(d, sh.eps)
        self.w = QLin(d, 4 * d)  # rows: i, f, z, o (each d)
        # R as H stacked matrices [4·hd, hd]; stored as one QLin [H·4·hd, hd] for quantization
        self.r = QLin(self.hd, H * 4 * self.hd)
        self.wo = QLin(d, d)
        self.ffn = FFN(d, sh.d_ff, sh.eps)

    def rec(self, s_prev: torch.Tensor) -> torch.Tensor:
        """R s_prev -> [b, 4d] in gate order i, f, z, o (per head blocks)."""
        b = s_prev.shape[0]
        H, hd = self.H, self.hd
        sp = s_prev.view(b, H, hd)
        if self.r.mode != "float":
            sp = fq_vec(s_prev).view(b, H, hd)  # one activation scale for the whole state vector
            w = fq_ternary(self.r.weight) if self.r.mode == "ternary" else fq_rows(self.r.weight)
        else:
            w = self.r.weight
        w = w.view(H, 4 * hd, hd)
        r = torch.einsum("hoi,bhi->bho", w, sp)  # [b, H, 4·hd], per head: i,f,z,o blocks
        return r.view(b, H, 4, hd).transpose(1, 2).reshape(b, 4 * H * hd)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, t, d = x.shape
        pre = self.w(self.norm(x))
        st = torch.zeros(b, d, device=x.device)
        c = torch.zeros_like(st)
        n = torch.zeros_like(st)
        out = []
        for i in range(t):
            g = pre[:, i] + self.rec(st)
            ig, fg, zg, og = g.split(d, dim=-1)
            ig, fg, og = torch.sigmoid(ig), torch.sigmoid(fg), torch.sigmoid(og)
            c = fg * c + ig * torch.tanh(zg)
            n = fg * n + ig
            st = og * c / torch.clamp(n, min=self.N_EPS)
            out.append(st)
        x = x + self.wo(torch.stack(out, 1))
        return x + self.ffn(x)


class RBlock(nn.Module):
    """RWKV-7 style time mix with head 8 and a ReLU² channel mix (research R2, lab variant):
    token shift (h_prev − h) mixed into the inputs of r, k, v, decay w and rate a;
    w = σ(Bw tanh(Aw xw) + bw), a = σ(Ba (Aa xa) + ba), k̂ = k / |k| per head,
    S ← S·diag(w) − (S k̂)(a⊙k̂)ᵀ + v kᵀ, y = Wo (S r)."""

    K_EPS = 1e-6

    def __init__(self, sh: Shape):
        super().__init__()
        d, r = sh.d_model, sh.rank
        self.d, self.hd = d, sh.head
        self.H = d // sh.head
        self.norm = RMSNorm(d, sh.eps)
        self.mix = nn.Parameter(torch.full((5, d), 0.5))  # r, k, v, w, a
        self.wr, self.wk, self.wv, self.wo = (QLin(d, d) for _ in range(4))
        self.aw, self.bw = QLin(d, r), QLin(r, d)
        self.aa, self.ba = QLin(d, r), QLin(r, d)
        self.bias_w = nn.Parameter(torch.full((d,), 2.0))  # σ(2) ≈ 0.88: slow decay at start
        self.bias_a = nn.Parameter(torch.zeros(d))
        self.cnorm = RMSNorm(d, sh.eps)
        self.cmix = nn.Parameter(torch.full((d,), 0.5))
        self.w1 = QLin(d, sh.d_ff)
        self.w2 = QLin(sh.d_ff, d)

    @staticmethod
    def shift(h: torch.Tensor) -> torch.Tensor:
        return F.pad(h, (0, 0, 1, 0))[:, :-1] - h  # h_prev − h, h_prev = 0 at t = 0

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, t, d = x.shape
        H, hd = self.H, self.hd
        h = self.norm(x)
        xx = self.shift(h)
        xr, xk, xv, xw, xa = (h + xx * self.mix[i] for i in range(5))
        r, k, v = self.wr(xr), self.wk(xk), self.wv(xv)
        w = torch.sigmoid(self.bw(torch.tanh(self.aw(xw))) + self.bias_w)
        a = torch.sigmoid(self.ba(self.aa(xa)) + self.bias_a)
        kh = k.view(b, t, H, hd)
        kk = kh / torch.sqrt((kh * kh).sum(-1, keepdim=True) + self.K_EPS)
        S = torch.zeros(b, H, hd, hd, device=x.device)  # [value, key]
        rh, vh = r.view(b, t, H, hd), v.view(b, t, H, hd)
        wh, ah = w.view(b, t, H, hd), a.view(b, t, H, hd)
        out = []
        for i in range(t):
            sk = torch.einsum("bhvk,bhk->bhv", S, kk[:, i])
            S = (
                S * wh[:, i, :, None, :]
                - sk[..., None] * (ah[:, i] * kk[:, i])[:, :, None, :]
                + vh[:, i, :, :, None] * kh[:, i, :, None, :]
            )
            out.append(torch.einsum("bhvk,bhk->bhv", S, rh[:, i]).reshape(b, d))
        x = x + self.wo(torch.stack(out, 1))
        h2 = self.cnorm(x)
        xk2 = h2 + self.shift(h2) * self.cmix
        a2 = F.relu(self.w1(xk2))
        return x + self.w2(a2 * a2)


class RecurrentLM(nn.Module):
    def __init__(self, shape: Shape, dropout: float = 0.0):
        super().__init__()
        self.shape = shape
        block = {"G": GBlock, "S": SBlock, "R": RBlock}[shape.core]
        self.tok_emb = nn.Embedding(shape.vocab, shape.d_model)
        self.blocks = nn.ModuleList(block(shape) for _ in range(shape.n_layers))
        self.final_norm = RMSNorm(shape.d_model, shape.eps)
        self.drop = nn.Dropout(dropout)
        self.weights = "float"
        self.apply(self._init)
        for blk in self.blocks:
            for name in ("wo", "w2"):
                m = getattr(blk, name, None) or getattr(getattr(blk, "ffn", None), name, None)
                if m is not None:
                    nn.init.normal_(m.weight, std=0.02 / math.sqrt(2 * shape.n_layers))

    @staticmethod
    def _init(m: nn.Module) -> None:
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, std=0.02)

    def set_weights(self, mode: str) -> None:
        self.weights = mode
        for m in self.modules():
            if isinstance(m, QLin):
                m.mode = mode

    def emb_weight(self) -> torch.Tensor:
        w = self.tok_emb.weight
        if self.weights == "int8":
            return fq_rows(w)
        if self.weights == "ternary":
            return fq_ternary(w)
        return w

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        ew = self.emb_weight()
        x = self.drop(ew[idx])
        for blk in self.blocks:
            x = blk(x)
        h = self.final_norm(x)
        if self.weights != "float":
            h = fq_vec(h)
        return h @ ew.t()

    def n_params(self) -> int:
        return sum(p.numel() for p in self.parameters())


class TransformerLM(TinyLM):
    """T0/T1: the product model; `set_weights` maps "int8" to its QAT flag."""

    def __init__(self, shape: Shape, dropout: float = 0.0):
        super().__init__(shape.model_config(), dropout)
        self.shape = shape

    def set_weights(self, mode: str) -> None:
        if mode == "ternary":
            raise ValueError("ternary weights are only defined for the recurrent lab cores")
        self.qat = mode == "int8"


def build_core(shape: Shape, dropout: float = 0.0) -> nn.Module:
    if shape.core in ("T0", "T1"):
        return TransformerLM(shape, dropout)
    return RecurrentLM(shape, dropout)


def ternarize_state(state: dict) -> dict:
    """Ternary weights as the board would store them (research R12): every matrix row becomes
    {-1, 0, +1} · mean|row|; vectors (norm gains, mixes, biases) stay as they are."""
    import numpy as np

    out = {}
    for k, v in state.items():
        v = np.asarray(v, dtype=np.float32)
        if v.ndim == 2:
            s = np.maximum(np.abs(v).mean(axis=1, keepdims=True), 1e-8).astype(np.float32)
            v = (np.clip(np.round(v / s), -1, 1) * s).astype(np.float32)
        out[k] = v
    return out
