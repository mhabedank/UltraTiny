"""Hybrid pre-experiment: core + n-gram/PPM table + tiny gate (spec story 4, FR-017; research R8).

    log p_mix = log_softmax(w_core · log p_core + w_ppm · log p_ppm + w_o2 · log p_o2)
    (w_core, w_ppm, w_o2) = gate(11 count features), gate 11 → 16 (tanh) → 3: 243 parameters.

Features: matched flag per order (8), highest matched order / 8, log(1 + total count at the highest
order) / 8, entropy of the core prediction / log(vocab). The core (int simulation, frozen) runs one
pass over the text; the gate is trained on the held-out 5 % of the corpus (never on the S1 text).
"""

from __future__ import annotations

import datetime as dt
import json
import math
import platform
from pathlib import Path

import numpy as np

from .corpus import build_corpus, holdout_tokens
from .ngram import ORDERS, build, ppm

FORMAT = "lab-hybrid/1"
N_FEAT = ORDERS + 3
HIDDEN = 16
MIX_TRAIN_CHARS = 20_000
DEFAULT_MB = (0.25, 1.0, 2.0)


def log_softmax(z: np.ndarray) -> np.ndarray:
    z = z.astype(np.float64)
    m = z.max()
    return z - m - math.log(np.exp(z - m).sum())


def gate_params() -> int:
    return N_FEAT * HIDDEN + HIDDEN + HIDDEN * 3 + 3


def features(core_lp: np.ndarray, f: dict, vocab: int) -> np.ndarray:
    p = np.exp(core_lp)
    ent = float(-(p * core_lp).sum()) / math.log(vocab)
    return np.array(
        [*f["matched"], f["top_order"] / ORDERS, math.log1p(f["top_total"]) / ORDERS, ent],
        dtype=np.float32,
    )


def collect(stepper, table, tokens, vocab: int):
    """Per position t ≥ 1: (features, log p core/ppm/o2, target)."""
    stepper.reset()
    X, L, Y = [], [], []
    logits = stepper.feed(int(tokens[0]))
    hist = [int(tokens[0])]
    for t in range(1, len(tokens)):
        lc = log_softmax(logits)
        p, q, f = ppm(table, hist[-ORDERS:], vocab)
        X.append(features(lc, f, vocab))
        L.append(np.stack([lc, np.log(p), np.log(q)]))
        Y.append(int(tokens[t]))
        if t < len(tokens) - 1:
            logits = stepper.feed(int(tokens[t]))
            hist.append(int(tokens[t]))
    return np.array(X, dtype=np.float32), np.array(L, dtype=np.float32), np.array(Y)


def train_gate(X, L, Y, seed: int, steps: int = 400):
    import torch

    torch.manual_seed(seed)
    net = torch.nn.Sequential(
        torch.nn.Linear(N_FEAT, HIDDEN), torch.nn.Tanh(), torch.nn.Linear(HIDDEN, 3)
    )
    with torch.no_grad():
        net[2].weight.zero_()
        net[2].bias.copy_(torch.tensor([1.0, 0.0, 0.0]))  # start: the core alone
    opt = torch.optim.Adam(net.parameters(), lr=0.01)
    x, lp, y = torch.from_numpy(X), torch.from_numpy(L), torch.from_numpy(Y).long()
    for _ in range(steps):
        w = net(x)
        z = (w[:, :, None] * lp).sum(1)
        loss = torch.nn.functional.cross_entropy(z, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return net


def mix_bits(net, X, L, Y) -> float:
    import torch

    with torch.no_grad():
        w = net(torch.from_numpy(X))
        z = (w[:, :, None] * torch.from_numpy(L)).sum(1)
        lp = torch.log_softmax(z, -1)[torch.arange(len(Y)), torch.from_numpy(Y).long()]
    return float(-lp.mean()) / math.log(2)


def bits_of(L: np.ndarray, Y: np.ndarray, k: int) -> float:
    return float(-L[np.arange(len(Y)), k, Y].mean()) / math.log(2)


def run_hybrid(
    lc,
    core: str,
    seeds: list[int],
    sizes_mb: list[float] | None,
    core_size: str,
    out_root=None,
    results=None,
    steps: int | None = None,
    log=print,
) -> dict:
    from ..bench.lm import clean_text
    from ..bench.suite import load_suite
    from .costs import a16, lab_arena
    from .intsim import IntStepper
    from .run import REPO, TRAINING, _env
    from .train import load_core

    if core not in ("G", "S", "R"):
        raise SystemExit("the hybrid partner is a recurrent lab core (G, S or R)")
    out_root = Path(out_root or TRAINING / "runs" / "lab")
    results = Path(results or REPO / "bench" / "results" / "lab" / "hybrid")
    sizes_mb = list(sizes_mb or DEFAULT_MB)
    ab, train_tok, info = build_corpus(lc, out_root)
    mix_tok = holdout_tokens(lc, out_root)[:MIX_TRAIN_CHARS]
    suite = load_suite(lc.suite)
    topic_key = next(k for k in suite.s1 if k.startswith("topic") or k.startswith("thema"))
    text, _ = clean_text(suite.s1[topic_key], ab)
    s1_tok = np.array(ab.encode(text))
    V = ab.vocab_size
    tables = {}
    for mb in sizes_mb:
        t = build(train_tok, int(mb * 1024 * 1024))
        tables[f"{mb:g}"] = t
        log(f"table {mb:g} MB: {t.rows} rows, sha256 {t.sha256[:12]}")
    res = {
        "format": FORMAT,
        "core": core,
        "size": core_size,
        "seeds": seeds,
        "corpus": info,
        "tables": {},
        "core_s1": [],
        "ppm": {},
        "mix": {},
        "mixer_params": gate_params(),
    }
    for z, t in tables.items():
        res["tables"][z] = {
            "size_bytes": len(t.data),
            "rows": t.rows,
            "sha256": t.sha256,
            "orders": ORDERS,
            "corpus_sha256": info["sha256"],
            "settings": {"hash": "fnv1a32", "slots": 15, "row": 32},
        }
        res["mix"][z] = []
    shape = None
    for seed in seeds:
        run_dir = out_root / lc.topic / "lm" / f"{core}-{core_size}-s{seed}"
        shape, state, _ = load_core(run_dir)
        st = IntStepper(shape, state)
        for z, t in tables.items():
            log(f"seed {seed}, table {z} MB: collecting")
            Xm, Lm, Ym = collect(st, t, mix_tok, V)
            net = train_gate(Xm, Lm, Ym, seed, steps or 400)
            Xs, Ls, Ys = collect(st, t, s1_tok, V)
            if z == next(iter(tables)):
                res["core_s1"].append(round(bits_of(Ls, Ys, 0), 4))
            res["ppm"].setdefault(z, [round(bits_of(Ls, Ys, 1), 4)])
            res["mix"][z].append(round(mix_bits(net, Xs, Ls, Ys), 4))
            log(
                f"seed {seed}, {z} MB: core {res['core_s1'][-1]}, ppm {res['ppm'][z][0]}, "
                f"mix {res['mix'][z][-1]}"
            )
    res["arena_core"] = lab_arena(shape)
    res["arena_mix"] = lab_arena(shape) + 2 * a16(4 * V) + 32
    res["env"] = {**_env(), "host": platform.node(), "date": dt.date.today().isoformat()}
    results.mkdir(parents=True, exist_ok=True)
    path = results / f"{core}.json"
    path.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    log(f"written: {path}")
    return res
