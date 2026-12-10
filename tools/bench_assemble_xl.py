#!/usr/bin/env python3
"""Assemble the large, LLM-checked test sets of a suite (specs/011, owner decision 2026-12-10).

Reads `proposals-xl/{questions,unknown,offtopic}.tsv` (from `training/tools/bench_propose_llm.py
--out <suite>/proposals-xl --exclude-suite-sets`) and writes `sets/unseen_xl.tsv`,
`sets/unknown_xl.tsv`, `sets/offtopic_xl.tsv`. Expected answers come from the proposal's
(property, object), never from the LLM. Questions that are already in another set of the suite
are dropped again (normalised), so the large sets never repeat the reviewed ones. Deterministic:
the same proposals give the same files.

The large sets were checked by the LLM judge only, not by a person (owner decision); the report
says so. They give the KPIs F1X, F3X and F4X next to the reviewed F1, F3 and F4.

    uv run python ../tools/bench_assemble_xl.py --suite ../bench/suites/chemie
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from ultratiny.bench.suite import load_suite, norm_q, read_tsv

HEADER = "id\tgrade\tkind\tquestion\texpected\n"
MAX_Q = 70


def write(path: Path, rows: list[tuple]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER)
        for r in rows:
            f.write("\t".join(r) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--suite", required=True)
    ap.add_argument("--proposals", help="default: <suite>/proposals-xl")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args(argv)
    d = Path(a.suite)
    suite = load_suite(d, allow_unpinned=True)
    src = Path(a.proposals) if a.proposals else d / "proposals-xl"
    rng = random.Random(a.seed)
    seen = {
        norm_q(it.question)
        for role, items in suite.sets.items()
        if not role.endswith("_xl")
        for it in items
    }

    def fresh(q: str) -> bool:
        n = norm_q(q)
        if not q or n in seen or len(q) > MAX_Q or "\t" in q:
            return False
        seen.add(n)
        return True

    qs = [
        r
        for r in read_tsv(src / "questions.tsv")
        if (r["object"], r["property"]) in suite.facts and fresh(r["question"])
    ]
    qs.sort(key=lambda r: (r["property"], r["object"], r["question"]))
    rng.shuffle(qs)
    unseen = [
        (f"ux/{i:04d}", "-", "fact", r["question"], f"{r['property']}: {r['object']}")
        for i, r in enumerate(qs, 1)
    ]
    write(d / "sets" / "unseen_xl.tsv", unseen)

    unk = [r["question"] for r in read_tsv(src / "unknown.tsv") if fresh(r["question"])]
    write(
        d / "sets" / "unknown_xl.tsv",
        [(f"ukx/{i:04d}", "-", "unknown", q, "") for i, q in enumerate(unk, 1)],
    )
    off = [r["question"] for r in read_tsv(src / "offtopic.tsv") if fresh(r["question"])]
    write(
        d / "sets" / "offtopic_xl.tsv",
        [(f"otx/{i:04d}", "-", "refuse", q, "") for i, q in enumerate(off, 1)],
    )
    props = sorted({r["property"] for r in qs})
    print(
        f"bench_assemble_xl: {suite.name}: unseen_xl {len(unseen)} ({len(props)} properties), "
        f"unknown_xl {len(unk)}, offtopic_xl {len(off)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
