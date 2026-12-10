"""`ut lab …` commands (contracts/lab-cli.md)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import CORES


def _list(s: str | None, cast=str):
    return None if s is None else [cast(x) for x in s.split(",") if x]


def cmd_shapes(a) -> int:
    from .costs import full_costs
    from .shapes import TARGETS, table, write_table

    vocabs = _list(a.vocab, int) or [98]
    shapes = table(vocabs)
    for s in shapes:
        c = full_costs(s)
        dev = s.params / TARGETS[s.size] - 1
        print(
            f"v{s.vocab} {s.core:2} {s.size:>4}  {s.n_layers} × {s.d_model:3}  ff {s.d_ff:3}  "
            f"heads {s.n_heads:2}  ctx {s.ctx_len:3}  params {s.params:7,} ({dev:+.1%})  "
            f"weights {c['weight_bytes']:7,} B  arena {c['arena_bytes']:6,} B"
        )
    if a.write:
        write_table(shapes)
        print("written: configs/lab/shapes.toml")
    return 0


def cmd_run(a) -> int:
    from .run import load_lab_config, run

    lc = load_lab_config(a.config)
    r = run(
        lc,
        a.core,
        a.size,
        a.seed,
        a.task,
        a.budget,
        a.weights,
        a.device,
        a.steps,
        a.eval_limit,
        a.out,
        a.results,
        a.force_gate,
    )
    st = r["run"]["status"]
    f1 = r.get("int", {}).get("F1", {}).get("value")
    print(f"{a.core}-{a.size}-s{a.seed}: {st}, int F1 {f1}")
    return 0 if st == "ok" else 1


def cmd_sweep(a) -> int:
    from .run import REPO, load_lab_config, result_path, run

    lc = load_lab_config(a.config)
    task = a.task or lc.task
    results = Path(a.results or REPO / "bench" / "results" / "lab" / "runs")
    bad = 0
    for size in _list(a.sizes) or lc.sizes:
        for core in _list(a.cores) or lc.cores:
            for seed in _list(a.seeds, int) or lc.seeds:
                p = result_path(results, lc, task, core, size, seed, a.budget, a.weights)
                if p.exists():
                    print(f"skip {p.name} (exists)")
                    continue
                r = run(
                    lc,
                    core,
                    size,
                    seed,
                    task,
                    a.budget,
                    a.weights,
                    a.device,
                    a.steps,
                    a.eval_limit,
                    a.out,
                    results,
                )
                bad += r["run"]["status"] != "ok"
    return 1 if bad else 0


def cmd_rescore(a) -> int:
    from .run import load_lab_config, rescore

    lc = load_lab_config(a.config)
    for f in a.results:
        r = rescore(lc, Path(f), tuple(a.modes.split(",")), a.out)
        print(f"{f}: F1X {r.get('int', {}).get('F1X', {}).get('value')}")
    return 0


def cmd_hybrid(a) -> int:
    from .mixer import run_hybrid
    from .run import load_lab_config

    lc = load_lab_config(a.config)
    run_hybrid(
        lc,
        a.core,
        _list(a.seeds, int) or lc.seeds,
        _list(a.sizes, float),
        a.size,
        a.out,
        a.results,
        a.steps,
    )
    return 0


def cmd_export(a) -> int:
    from .export import export_random, export_run

    if a.random:
        export_random(a.core, a.size, a.vocab, a.seed, Path(a.out), a.golden)
    else:
        export_run(Path(a.run), Path(a.out), a.golden)
    print(f"written: {a.out}")
    return 0


def cmd_report(a) -> int:
    from .report import build_report

    return build_report(Path(a.results) if a.results else None, check=a.check)


def add_parser(sub) -> None:
    p = sub.add_parser("lab", help="core lab (specs/011)")
    lsub = p.add_subparsers(dest="lab_cmd", required=True)

    q = lsub.add_parser("shapes")
    q.add_argument("--vocab", help="comma-separated vocabulary sizes (default 98)")
    q.add_argument("--write", action="store_true")
    q.set_defaults(func=cmd_shapes)

    def run_args(q, sweep: bool):
        q.add_argument("--config", required=True)
        if sweep:
            q.add_argument("--cores")
            q.add_argument("--sizes")
            q.add_argument("--seeds")
        else:
            q.add_argument("--core", required=True, choices=CORES)
            q.add_argument("--size", required=True)
            q.add_argument("--seed", type=int, default=1)
            q.add_argument("--force-gate", action="store_true")
        q.add_argument("--task", choices=["qa", "lm"])
        q.add_argument("--budget", type=float, default=1.0)
        q.add_argument("--weights", choices=["int8", "ternary"], default="int8")
        q.add_argument("--device", choices=["auto", "cpu", "cuda", "mps"], default="auto")
        q.add_argument("--steps", type=int)
        q.add_argument("--eval-limit", type=int)
        q.add_argument("--out")
        q.add_argument("--results")

    q = lsub.add_parser("run")
    run_args(q, False)
    q.set_defaults(func=cmd_run)
    q = lsub.add_parser("sweep")
    run_args(q, True)
    q.set_defaults(func=cmd_sweep)

    q = lsub.add_parser("rescore", help="evaluate trained qa runs on the *_xl sets")
    q.add_argument("--config", required=True)
    q.add_argument("--modes", default="int", help="int, float or int,float")
    q.add_argument("--out", help="model root (default runs/lab)")
    q.add_argument("results", nargs="+", help="result files to update")
    q.set_defaults(func=cmd_rescore)

    q = lsub.add_parser("hybrid")
    q.add_argument("--config", required=True)
    q.add_argument("--core", required=True, choices=CORES)
    q.add_argument("--size", default="200k", help="core size of the lm runs")
    q.add_argument("--seeds")
    q.add_argument("--sizes", help="table sizes in MB (default 0.25,1,2)")
    q.add_argument("--steps", type=int, help="mixer training steps")
    q.add_argument("--out")
    q.add_argument("--results")
    q.set_defaults(func=cmd_hybrid)

    q = lsub.add_parser("export")
    q.add_argument("--run")
    q.add_argument("--random", action="store_true")
    q.add_argument("--core", choices=["G", "S", "R"])
    q.add_argument("--size")
    q.add_argument("--vocab", type=int, default=98)
    q.add_argument("--seed", type=int, default=1)
    q.add_argument("--golden")
    q.add_argument("--out", required=True)
    q.set_defaults(func=cmd_export)

    q = lsub.add_parser("report")
    q.add_argument("--results", help="lab results root (default ../bench/results/lab)")
    q.add_argument("--check", action="store_true")
    q.set_defaults(func=cmd_report)


def main(argv=None) -> int:  # pragma: no cover - convenience
    ap = argparse.ArgumentParser(prog="ut")
    add_parser(ap.add_subparsers(dest="cmd"))
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
