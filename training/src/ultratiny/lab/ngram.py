"""Hashed 8-order n-gram table and PPM prediction (research R8; data-model.md NgramTable).

Row layout (32 bytes): u16 check tag, then 15 × (u8 symbol, u8 count); count 0 = empty slot.
Context (order k = 1..8, last k tokens) → FNV-1a 32 over [k, tokens…] → row = h mod rows,
tag = h >> 16. Per row the context with the largest total count wins (ties: smaller hash); its
15 most frequent next symbols are kept (ties: smaller symbol), counts scaled so the largest is
≤ 255. The build is deterministic: same tokens and size → identical bytes (FR-018).
A prediction reads exactly one row per order: 8 row reads per character once 8 tokens are known.
"""

from __future__ import annotations

import hashlib

import numpy as np

ORDERS = 8
ROW = 32
SLOTS = 15
FNV_BASIS = np.uint32(2166136261)
FNV_PRIME = np.uint32(16777619)


def _fnv_vec(cols: list[np.ndarray]) -> np.ndarray:
    h = np.full(cols[0].shape, FNV_BASIS, dtype=np.uint32)
    for c in cols:
        h = ((h ^ c.astype(np.uint32)) * FNV_PRIME).astype(np.uint32)
    return h


def ctx_hash(order: int, ctx: list[int] | np.ndarray) -> int:
    h = np.uint32(FNV_BASIS)
    for v in [order, *[int(x) for x in ctx]]:
        h = np.uint32((int(h) ^ (v & 0xFF)) * int(FNV_PRIME) & 0xFFFFFFFF)
    return int(h)


class NgramTable:
    def __init__(self, data: bytes, rows: int):
        self.data = data
        self.rows = rows
        a = np.frombuffer(data, dtype=np.uint8).reshape(rows, ROW)
        self.tag = a[:, 0].astype(np.uint16) | (a[:, 1].astype(np.uint16) << 8)
        self.sym = a[:, 2::2]
        self.cnt = a[:, 3::2]
        self.reads = 0

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()

    def lookup(self, order: int, ctx) -> tuple[np.ndarray, np.ndarray] | None:
        h = ctx_hash(order, ctx)
        r = h % self.rows
        self.reads += 1
        if int(self.tag[r]) != (h >> 16):
            return None
        c = self.cnt[r]
        keep = c > 0
        if not keep.any():
            return None
        return self.sym[r][keep], c[keep].astype(np.float64)


def build(tokens: np.ndarray, size_bytes: int, orders: int = ORDERS) -> NgramTable:
    tokens = np.asarray(tokens, dtype=np.int64)
    rows = size_bytes // ROW
    best_h = np.zeros(rows, dtype=np.uint64)
    best_tot = np.zeros(rows, dtype=np.int64)
    filled = np.zeros(rows, dtype=bool)
    payload = np.zeros((rows, ROW), dtype=np.uint8)
    for k in range(1, orders + 1):
        n = len(tokens) - k
        cols = [np.full(n, k, dtype=np.int64)] + [tokens[i : i + n] for i in range(k)]
        h = _fnv_vec([c & 0xFF for c in cols]).astype(np.uint64)
        nxt = tokens[k : k + n].astype(np.uint64)
        key, cnt = np.unique((h << np.uint64(8)) | nxt, return_counts=True)
        kh, ks = key >> np.uint64(8), (key & np.uint64(0xFF)).astype(np.int64)
        uh, start, tot_n = np.unique(kh, return_index=True, return_counts=True)
        totals = np.add.reduceat(cnt, start)
        rr = (uh % np.uint64(rows)).astype(np.int64)
        # per row the context with the largest total, ties → smaller hash (uh is sorted)
        order = np.lexsort((uh, -totals, rr))
        first = np.ones(len(order), dtype=bool)
        first[1:] = rr[order][1:] != rr[order][:-1]
        win = order[first]
        for i in win:
            r = int(rr[i])
            t = int(totals[i])
            if filled[r] and (
                t < best_tot[r] or (t == best_tot[r] and int(uh[i]) > int(best_h[r]))
            ):
                continue
            s0, n0 = int(start[i]), int(tot_n[i])
            syms, cs = ks[s0 : s0 + n0], cnt[s0 : s0 + n0]
            top = np.lexsort((syms, -cs))[:SLOTS]
            syms, cs = syms[top], cs[top]
            mx = int(cs.max())
            if mx > 255:
                cs = np.maximum(1, (cs * 255 + mx // 2) // mx)
            row = np.zeros(ROW, dtype=np.uint8)
            tag = int(uh[i]) >> 16
            row[0], row[1] = tag & 0xFF, tag >> 8
            row[2 : 2 + 2 * len(syms) : 2] = syms
            row[3 : 3 + 2 * len(cs) : 2] = cs
            payload[r] = row
            best_h[r], best_tot[r], filled[r] = uh[i], t, True
    return NgramTable(payload.tobytes(), rows)


def ppm(table: NgramTable, history: list[int], vocab: int, orders: int = ORDERS):
    """PPM-C style blend from the highest matching order down to a uniform floor.
    Returns (p over vocab, features dict)."""
    p = np.zeros(vocab, dtype=np.float64)
    esc = 1.0
    matched = [0] * orders
    top_total = 0.0
    top_order = 0
    o2 = None
    for k in range(orders, 0, -1):
        if len(history) < k:
            continue
        hit = table.lookup(k, history[-k:])
        if k == 2:
            o2 = hit
        if hit is None:
            continue
        syms, cs = hit
        tot, dist = cs.sum(), len(cs)
        matched[k - 1] = 1
        if top_order == 0:
            top_order, top_total = k, tot
        np.add.at(p, syms.astype(np.int64), esc * cs / (tot + dist))
        esc *= dist / (tot + dist)
    p += esc / vocab
    q = np.full(vocab, 1.0 / vocab)
    if o2 is not None:
        syms, cs = o2
        tot, dist = cs.sum(), len(cs)
        q = np.full(vocab, dist / (tot + dist) / vocab)
        np.add.at(q, syms.astype(np.int64), cs / (tot + dist))
    feats = {"matched": matched, "top_order": top_order, "top_total": top_total}
    return p, q, feats
