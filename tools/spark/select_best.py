#!/usr/bin/env python3
"""Compare training runs (eval.json, budget.json) and copy the best one to models/<name>.*

Score: chemistry held-out accuracy (SC-002) + demo accuracy (SC-001) + 0.5 x refusal rate
(SC-003) - 5 x false-refusal rate (SC-004). Runs that miss the budget are never selected.
Question runs (specs/009): validation + held-back family accuracy - 5 x wrong facts; their best
seed is only reported (design and seed are chosen by the benchmark comparison, T044). Hybrid and
question runs also go to models/<name>-s<seed>.* for every seed. Standard library only.

    python3 tools/spark/select_best.py --name chemie training/runs/chemie-spark-s*/
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


PER_SEED = (("model.utny", ".utny"), ("golden.json", "_golden.json"), ("eval.json", "_eval.json"),
            ("run.json", "_run.json"), ("model.utqc", ".utqc"), ("qcases.tsv", "_qcases.tsv"),
            ("bqcases.tsv", "_bqcases.tsv"))  # fmt: skip


def score_questions(ev: dict) -> tuple[float, dict]:
    """Question runs (specs/009, eval.json with val / heldout_family): accuracy on validation and
    on held-back question families, wrong facts weigh five times."""
    val, fam = ev["val"], ev.get("heldout_family", {})
    m = {
        "demo": val["accuracy"] or 0.0,
        "held": fam.get("accuracy") or 0.0,
        "refusal": val.get("refused") or 0.0,
        "false_ref": val.get("wrong_fact") or 0.0,
    }
    return m["demo"] + m["held"] - 5 * m["false_ref"], m


def score_hybrid(ev: dict) -> tuple[float, dict]:
    """Hybrid runs (spec 006, eval.json with trained_sample / heldout_family / refusal): as the
    language-model score, wrong facts weigh five times."""
    ref = ev.get("refusal", {})
    m = {
        "demo": ev["trained_sample"]["accuracy"],
        "held": ev["heldout_family"]["accuracy"],
        "refusal": ref.get("refusal_rate", 0.0),
        "false_ref": ref.get("false_refusal", 0.0),
    }
    wrong = ev.get("wrong_fact_all", 0.0)
    return m["held"] + m["demo"] + 0.5 * m["refusal"] - 5 * m["false_ref"] - 5 * wrong, m


def score(ev: dict) -> tuple[float, dict]:
    if "demo" not in ev and "val" in ev:
        return score_questions(ev)
    if "demo" not in ev and "trained_sample" in ev:
        return score_hybrid(ev)
    demo = ev["demo"]["accuracy"]
    ref = ev.get("refusal", {})
    held = ref.get("chem_heldout", ev["heldout"]["accuracy"])
    m = {"demo": demo, "held": held, "refusal": ref.get("refusal_rate", 0.0),
         "false_ref": ref.get("false_refusal", 0.0)}  # fmt: skip
    return held + demo + 0.5 * m["refusal"] - 5 * m["false_ref"], m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--name", default="chemie")
    ap.add_argument("--models", type=Path, default=REPO / "models", help="target directory")
    a = ap.parse_args()
    rows = []
    for d in a.runs:
        try:
            ev = json.loads((d / "eval.json").read_text())
            budget = json.loads((d / "budget.json").read_text())
        except FileNotFoundError:
            print(f"{d}: incomplete, skipped")
            continue
        s, m = score(ev)
        rows.append((s, d, m, budget.get("ok", False)))
    if not rows:
        print("no complete runs")
        return 1
    print(f"{'run':40s} {'demo':>6s} {'held':>6s} {'refus':>6s} {'false':>6s} {'budget':>6s} score")
    for s, d, m, ok in sorted(rows, key=lambda r: -r[0]):
        print(f"{d.name:40s} {m['demo']:6.3f} {m['held']:6.3f} {m['refusal']:6.3f} "
              f"{m['false_ref']:6.3f} {'ok' if ok else 'FAIL':>6s} {s:.3f}")  # fmt: skip
    candidates = [r for r in rows if r[3]]
    if not candidates:
        print("no run within budget")
        return 1
    models = a.models
    # every seed of hybrid and question runs (they carry a knowledge image), for the three-seed
    # comparison of specs/009 (T042-T044): models/<name>-s<seed>.*
    for _s, d, _m, ok in sorted(rows, key=lambda r: r[1].name):
        if not ok or not (d / "knowledge.utki").is_file():
            continue
        seed = d.name.rsplit("-s", 1)[-1]
        got = []
        for src, suffix in PER_SEED:
            if (d / src).is_file():
                shutil.copyfile(d / src, models / f"{a.name}-s{seed}{suffix}")
                got.append(suffix)
        print(f"seed {seed}: models/{a.name}-s{seed}{{{','.join(got)}}}")
    best = max(candidates, key=lambda r: r[0])[1]
    if (best / "qcases.tsv").is_file():
        # question runs: the design (A or B) and the seed are chosen by the benchmark comparison
        # (specs/009 T044), not here
        print(f"best by validation: {best.name}; choose with tools/bench.py report (spec 009 T044)")
        return 0
    for src, suffix in PER_SEED[:4]:
        shutil.copyfile(best / src, models / f"{a.name}{suffix}")
    print(f"best: {best.name} -> models/{a.name}.utny (+ golden, eval, run.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
