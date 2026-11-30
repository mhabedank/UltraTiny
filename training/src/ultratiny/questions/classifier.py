"""Design B: hashed-feature question classifier (specs/009-fragen-verstehen research R8/R9,
contracts/classifier-format.md). Training (PyTorch, CPU), int8 export to UTQC v1 and the integer
reference inference that runtime/src/classifier.c mirrors (constitution II and III)."""

from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..knowledge.image import Image
from .lexicon import Lexicon

MAGIC = b"UTQC"
VERSION = 1
HEADER = 64
AREA = 0x10000
MAX_SIZE = int(AREA * 0.9)  # 58,982 B
MARK_LO, MARK_HI = 0x0E, 0x1F  # marker bytes in a marked line
FNV_OFFSET, FNV_PRIME = 2166136261, 16777619
WORD_MAX = 48  # classifier.c: longer words are cut


# ---------------------------------------------------------------- features (contracts §Features)


def fnv1a(b: bytes) -> int:
    h = FNV_OFFSET
    for c in b:
        h = ((h ^ c) * FNV_PRIME) & 0xFFFFFFFF
    return h


def _is_marker(w: bytes) -> bool:
    return len(w) == 1 and MARK_LO <= w[0] < MARK_HI


def features(marked: bytes) -> list[bytes]:
    """W+word, B+word+' '+next, C+trigram of ^word$ (not for markers); digits become '#'."""
    words = [
        bytes(35 if 48 <= c <= 57 else c for c in w[:WORD_MAX]) for w in marked.split(b" ") if w
    ]
    out = [b"W" + w for w in words]
    out += [b"B" + a + b" " + b for a, b in zip(words, words[1:], strict=False)]
    for w in words:
        if _is_marker(w):
            continue
        p = b"^" + w + b"$"
        out += [b"C" + p[i : i + 3] for i in range(len(p) - 2)]
    return out


def buckets(marked: bytes, n_buckets: int) -> list[int]:
    return [fnv1a(f) & (n_buckets - 1) for f in features(marked)]


def round_div(a: int, n: int) -> int:
    """(2a + sign(a)·n) / (2n) with C truncating division: a / n rounded half away from zero."""
    q = 2 * a + (n if a >= 0 else -n)
    r = abs(q) // (2 * n)
    return r if q >= 0 else -r


# ---------------------------------------------------------------- file


@dataclass
class Classifier:
    topic: str
    codes_crc: int
    n_buckets: int
    dim: int
    letters: list[str]  # class -> view letter, "" = text
    e_scale: float
    w_scale: float
    threshold: int
    bias: np.ndarray  # int32 [C]
    W: np.ndarray  # int8 [C, dim]
    E: np.ndarray  # int8 [n_buckets, dim]
    data_sha: int = 0

    def classify(self, marked: bytes) -> tuple[int, int]:
        """(class, margin) with integer math only (classifier.c ut_qc_classify)."""
        bs = buckets(marked, self.n_buckets)
        if not bs:
            return self.letters.index(""), 0
        acc = self.E[bs].astype(np.int64).sum(axis=0)
        n = len(bs)
        hq = np.array([max(-32768, min(32767, round_div(int(a) * 64, n))) for a in acc],
                      dtype=np.int64)  # fmt: skip
        logit = self.W.astype(np.int64) @ hq + self.bias.astype(np.int64)
        logit = logit.astype(np.int64)
        order = sorted(range(len(logit)), key=lambda i: (-int(logit[i]), i))
        top1, top2 = order[0], order[1] if len(order) > 1 else order[0]
        return top1, int(logit[top1] - logit[top2])

    def to_bytes(self) -> bytes:
        C = len(self.letters)
        cls = bytes(ord(c) if c else 0 for c in self.letters)
        cls += b"\0" * (-len(cls) % 4)
        payload = cls + self.bias.astype("<i4").tobytes()
        w = self.W.astype(np.int8).tobytes()
        payload += w + b"\0" * (-len(w) % 4)
        payload += self.E.astype(np.int8).tobytes()
        head = struct.pack(
            "<4sHH16sIHHHHffiIII",
            MAGIC, VERSION, HEADER, self.topic.encode().ljust(16, b"\0"), self.codes_crc,
            self.n_buckets, self.dim, C, 0, self.e_scale, self.w_scale, self.threshold,
            len(payload), zlib.crc32(payload) & 0xFFFFFFFF, self.data_sha,
        )  # fmt: skip
        head += struct.pack("<I", zlib.crc32(head) & 0xFFFFFFFF)
        assert len(head) == HEADER
        return head + payload

    @classmethod
    def from_bytes(cls, data: bytes) -> Classifier | None:
        if len(data) < HEADER or data[:4] != MAGIC:
            return None
        (magic, ver, hs, topic, codes, nb, dim, C, _r, es, ws, th, psize, pcrc, dsha) = (
            struct.unpack_from("<4sHH16sIHHHHffiIII", data, 0)
        )
        if (
            ver != VERSION
            or hs != HEADER
            or zlib.crc32(data[:60]) & 0xFFFFFFFF != struct.unpack_from("<I", data, 60)[0]
        ):
            return None
        payload = data[HEADER : HEADER + psize]
        if len(payload) != psize or zlib.crc32(payload) & 0xFFFFFFFF != pcrc:
            return None
        o = 0
        letters = ["" if b == 0 else chr(b) for b in payload[:C]]
        o = C + (-C % 4)
        bias = np.frombuffer(payload, "<i4", C, o).astype(np.int32)
        o += 4 * C
        W = np.frombuffer(payload, np.int8, C * dim, o).reshape(C, dim)
        o += C * dim + (-(C * dim) % 4)
        E = np.frombuffer(payload, np.int8, nb * dim, o).reshape(nb, dim)
        return cls(topic.rstrip(b"\0").decode(), codes, nb, dim, letters, es, ws, th, bias, W, E,
                   dsha)  # fmt: skip


# ---------------------------------------------------------------- training


def train_classifier(
    pairs: list[tuple[str, str]],
    val: list[tuple[str, str]],
    image: bytes,
    seed: int,
    n_buckets: int = 512,
    dim: int = 24,
    epochs: int = 6,
    log=print,
) -> tuple[Classifier, dict]:
    """pairs/val: (typed question, letter or "" for text). Returns the int8 classifier (threshold
    chosen on val, research R7) and a report."""
    import torch

    img = Image(image)
    lx = Lexicon(img)
    letters = [""] + sorted({v.letter for v in img.views})
    index = {c: i for i, c in enumerate(letters)}

    def enc(qs):
        rows = []
        for q, c in qs:
            if c not in index:
                continue
            rows.append((buckets(lx.mark(q).encoded(), n_buckets), index[c]))
        return rows

    tr, va = enc(pairs), enc(val)
    torch.manual_seed(seed)
    torch.set_num_threads(4)
    emb = torch.nn.EmbeddingBag(n_buckets, dim, mode="mean")
    lin = torch.nn.Linear(dim, len(letters))
    opt = torch.optim.Adam(list(emb.parameters()) + list(lin.parameters()), lr=0.02)
    rng = np.random.default_rng(seed)

    def batch(rows):
        flat, offs, ys = [], [], []
        for b, y in rows:
            offs.append(len(flat))
            flat += b or [0]
            ys.append(y)
        return (torch.tensor(flat), torch.tensor(offs), torch.tensor(ys))

    for ep in range(epochs):
        perm = rng.permutation(len(tr))
        tot = 0.0
        for i in range(0, len(perm), 256):
            x, o, y = batch([tr[j] for j in perm[i : i + 256]])
            loss = torch.nn.functional.cross_entropy(lin(emb(x, o)), y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss) * len(y)
        log(f"classifier epoch {ep + 1}: loss {tot / max(1, len(tr)):.4f}")
    E = emb.weight.detach().numpy().astype(np.float32)
    W = lin.weight.detach().numpy().astype(np.float32)
    b = lin.bias.detach().numpy().astype(np.float32)
    e_scale = float(np.abs(E).max() / 127) or 1.0
    w_scale = float(np.abs(W).max() / 127) or 1.0
    Eq = np.clip(np.round(E / e_scale), -127, 127).astype(np.int8)
    Wq = np.clip(np.round(W / w_scale), -127, 127).astype(np.int8)
    bq = np.round(b * 64 / (e_scale * w_scale)).astype(np.int32)
    qc = Classifier(img.topic, img.codes_crc, n_buckets, dim, letters, e_scale, w_scale, 0, bq, Wq,
                    Eq)  # fmt: skip

    def float_acc(rows):
        if not rows:
            return 0.0
        x, o, y = batch(rows)
        with torch.no_grad():
            return float((lin(emb(x, o)).argmax(1) == y).float().mean())

    res = []
    marks = {}
    for q, c in val:
        if c not in index:
            continue
        mk = marks.setdefault(q, lx.mark(q).encoded())
        k, mg = qc.classify(mk)
        res.append(
            {"margin": mg if letters[k] else None, "ok": k == index[c], "letter": letters[k]}
        )
    int_acc = sum(r["ok"] for r in res) / max(1, len(res))
    from .threshold import choose

    th = choose([r for r in res if r["margin"] is not None])
    qc.threshold = int(th["threshold"])
    rep = {"float_val_acc": round(float_acc(va), 4), "int8_val_acc": round(int_acc, 4),
           "classes": len(letters), "threshold": th, "size": len(qc.to_bytes())}  # fmt: skip
    if rep["float_val_acc"] - rep["int8_val_acc"] > 0.01:
        raise ValueError(f"int8 accuracy more than 1 point below float: {rep}")
    return qc, rep


def read_pairs(path: Path) -> list[tuple[str, str]]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "\t" in line:
            q, c = line.split("\t", 1)
            out.append((q, c))
    return out
