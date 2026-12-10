"""One lab run end to end (contracts/lab-cli.md `ut lab run`; data-model.md LabRun, LabResult).

data (cached per topic and seed) → train → steppers (float, int) → threshold on validation
(`qa`) → spec 007 benchmark through `LabSubject` → costs → result file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import platform
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..config import Config, load_config
from ..datagen import read_jsonl
from ..train import alphabet_for, git_commit
from .shapes import load_shape

RESULT_FORMAT = "lab-run/1"
TRAINING = Path(__file__).resolve().parents[3]
REPO = TRAINING.parent
QA_ONLY = {"unseen", "unknown", "offtopic", "robust", "reverse", "kurzarbeit", "s3"}


@dataclass
class LabConfig:
    cfg: Config
    topic: str
    task: str
    suite: Path
    sizes: list[str]
    seeds: list[int]
    cores: list[str]
    path: Path


def load_lab_config(path: str | Path) -> LabConfig:
    path = Path(path)
    raw = tomllib.loads(path.read_text(encoding="utf-8")).get("lab", {})
    cfg = load_config(path)
    return LabConfig(
        cfg=cfg,
        topic=raw["topic"],
        task=raw.get("task", "qa"),
        suite=(path.parent / raw["suite"]).resolve(),
        sizes=list(raw.get("sizes", ["60k", "200k", "600k"])),
        seeds=[int(x) for x in raw.get("seeds", [1, 2, 3])],
        cores=list(raw.get("cores", ["T0", "T1", "G", "S", "R"])),
        path=path,
    )


def result_name(core: str, size: str, seed: int, budget: float, weights: str) -> str:
    name = f"{core}-{size}-s{seed}"
    if budget != 1:
        name += f"-b{budget:g}"
    if weights == "ternary":
        name += "-tern"
    return name + ".json"


def result_path(root: Path, lc: LabConfig, task: str, core, size, seed, budget, weights) -> Path:
    return Path(root) / lc.topic / task / result_name(core, size, seed, budget, weights)


# ---------------------------------------------------------------- data


def qa_data(lc: LabConfig, seed: int, root: Path) -> Path:
    import os
    import shutil
    import time

    from ..questions.datagen import generate

    data = root / lc.topic / f"data-s{seed}"
    if (data / "datagen.json").exists():
        return data
    # Parallel runs of one seed (Spark) must never read a half-written data set: generate into a
    # private directory and rename it in one step; a run that loses the race uses the winner's.
    tmp = root / lc.topic / f".data-s{seed}.{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    generate(lc.cfg, tmp, seed)
    try:
        tmp.rename(data)
    except OSError:
        shutil.rmtree(tmp, ignore_errors=True)
        for _ in range(60):  # the winner's rename is atomic; wait only if it is not visible yet
            if (data / "datagen.json").exists():
                break
            time.sleep(1)
    return data


# ---------------------------------------------------------------- steppers and subjects


def _subject(
    mode: str,
    shape,
    state,
    model,
    out: Path,
    ab,
    image: Path | None,
    meta: dict,
    info: dict,
    task: str,
):
    from ..bench.subject import LabSubject
    from .intsim import FloatStepper, IntStepper, TorchPrefixStepper
    from .stepref import StepRef

    if shape.core in ("T0", "T1"):
        if mode == "int":
            from ..reference import Reference

            stepper = Reference(out / "model.utny")  # the C runtime's bit-exact oracle
        else:
            stepper = TorchPrefixStepper(model, shape.ctx_len)
        window = shape.ctx_len
    else:
        stepper = (IntStepper if mode == "int" else FloatStepper)(shape, state)
        window = None
    ctx = shape.ctx_len
    ref = StepRef(stepper, ab, ctx, meta, shape.params)
    return LabSubject(ref, image if task == "qa" else None, info, window)


def choose_threshold(subject, data: Path, limit: int | None = None) -> dict:
    """As `ut pipeline`: margin threshold on the validation split (specs/009 R7)."""
    from ..questions.pipeline import expected_answer
    from ..questions.threshold import choose

    ans = subject.answerer
    if ans is None or ans.path != "A":
        return {"threshold": 0.0, "note": f"path {getattr(ans, 'path', None)}"}
    ans.threshold = np.float32(0.0)
    res = []
    for r in read_jsonl(data / "val.jsonl")[:limit]:
        a = ans.answer(r["prompt"])
        res.append(
            {
                "ok": a["printed"] == expected_answer(ans.img, r),
                "decision": a["decision"],
                "margin": None if a["margin"] is None else float(a["margin"]),
            }
        )
    th = choose(res)
    ans.threshold = np.float32(th["threshold"])
    subject.ref.m.meta["margin"] = f"{th['threshold']:.6g}"
    th["n"] = len(res)
    return th


def _kpis(bench: dict) -> dict:
    keep = ("F1", "F2", "F3", "F4", "F5", "F8", "F9", "S1", "S2", "S3")
    return {k: v for k, v in bench["kpis"].items() if k in keep}


# ---------------------------------------------------------------- run


def run(
    lc: LabConfig,
    core: str,
    size: str,
    seed: int,
    task: str | None = None,
    budget: float = 1.0,
    weights: str = "int8",
    device: str = "auto",
    steps: int | None = None,
    eval_limit: int | None = None,
    out_root: Path | None = None,
    results: Path | None = None,
    force_gate: bool = False,
    board_dir: Path | None = None,
    log=print,
) -> dict:
    from ..bench.pc import run_pc
    from ..bench.suite import load_suite
    from .costs import full_costs
    from .train import load_core, train_core

    task = task or lc.task
    out_root = Path(out_root or TRAINING / "runs" / "lab")
    results = Path(results or REPO / "bench" / "results" / "lab" / "runs")
    board_dir = Path(board_dir or REPO / "bench" / "results" / "lab" / "board")
    if weights == "ternary":
        from .gates import ternary_gate_open

        ok, why = ternary_gate_open(board_dir)
        if not ok and not force_gate:
            raise SystemExit(f"kernel gate not met ({why}); ternary training refused (FR-020)")

    if task == "qa":
        data = qa_data(lc, seed, out_root)
        ab = alphabet_for(lc.cfg, data)
        image = data / "knowledge.utki"
        train_data = data
    else:
        from .corpus import build_corpus

        ab, tokens, corpus_info = build_corpus(lc, out_root)
        image = None
        train_data = tokens
    shape = load_shape(core, size, ab.vocab_size)
    name = result_name(core, size, seed, budget, weights)
    out = out_root / lc.topic / task / name.removesuffix(".json")
    status, meta, err = "ok", None, None
    for attempt in (1, 2):  # a failed seed is rerun once with the same seed (spec edge case)
        try:
            meta = train_core(
                lc.cfg, shape, task, train_data, ab, out, seed, device, budget, weights, steps, log
            )
            break
        except (FloatingPointError, RuntimeError) as e:
            err = str(e)
            log(f"run failed (attempt {attempt}): {e}")
            status = "failed" if attempt == 1 else "unstable"
    if meta is None:
        result = {
            "format": RESULT_FORMAT,
            "run": _run_block(lc, task, core, size, seed, budget, weights, force_gate, "unstable"),
            "shape": shape.to_dict(),
            "error": err,
            "costs": full_costs(shape),
            "env": _env(),
        }
        _write(result, result_path(results, lc, task, core, size, seed, budget, weights))
        return result
    status = "ok"
    shape, state, model = load_core(out)
    if weights == "ternary":
        from .cores import ternarize_state

        state = ternarize_state(state)
    meta_m: dict = {"name": f"lab-{core}-{size}", "seed": seed}
    if task == "qa":
        from ..knowledge.image import Image

        img = Image(image.read_bytes())
        meta_m.update({"codes": f"{img.codes_crc:08x}", "topic": img.topic, "margin": "0"})
    if shape.core in ("T0", "T1"):
        from ..cli import cmd_export

        cmd_export(
            argparse.Namespace(
                ckpt=str(out / "ckpt.pt"),
                out=str(out / "model.utny"),
                facts=str(image) if image else None,
                margin="0",
            )
        )
    board = _board_entries(board_dir)
    costs = full_costs(shape, board)
    info = {
        "arch": core,
        "size": costs["weight_bytes"],
        "params": shape.params,
        "ctx_len": shape.ctx_len,
        "vocab": shape.vocab,
        "arena": costs["arena_bytes"],
        "name": meta_m["name"],
        "seed": seed,
    }
    suite = load_suite(lc.suite)
    blocks, th_all = {}, {}
    for mode in ("float", "int"):
        log(f"== evaluate ({mode})")
        subj = _subject(mode, shape, state, model, out, ab, image, dict(meta_m), info, task)
        if task == "qa":
            th_all[mode] = choose_threshold(subj, train_data, eval_limit)
            only = QA_ONLY & set(suite.sets)
        else:
            only = {"s1", "s2"}
        if eval_limit:
            suite_l = _limited(suite, eval_limit)
        else:
            suite_l = suite
        bench = run_pc(
            suite_l, model=out, facts=image, label=info["name"], only=only, log=log, subject=subj
        )
        blocks[mode] = {
            **_kpis(bench),
            "too_long": sum(1 for r in bench["items"] if r.get("too_long")),
        }
        if mode == "int":
            blocks[mode]["bench"] = bench
            blocks[mode]["saturations"] = 0  # int32 cannot overflow, see intsim.py
    if shape.core in ("T0", "T1") and task == "qa":  # UTNY with the int threshold, for the board
        cmd_export(
            argparse.Namespace(
                ckpt=str(out / "ckpt.pt"),
                out=str(out / "model.utny"),
                facts=str(image),
                margin=f"{th_all['int']['threshold']:.6g}",
            )
        )
    result = {
        "format": RESULT_FORMAT,
        "run": _run_block(lc, task, core, size, seed, budget, weights, force_gate, status),
        "shape": shape.to_dict(),
        "train": {
            k: meta[k]
            for k in (
                "steps",
                "qat_steps",
                "final_loss",
                "wall_time_s",
                "device",
                "git_commit",
                "data_sha256",
                "torch",
                "threads",
                "train_examples",
            )
        },
        "threshold": th_all,
        "costs": costs,
        "float": blocks["float"],
        "int": blocks["int"],
        "env": _env(),
    }
    if task == "lm":
        result["corpus"] = corpus_info
    if eval_limit:
        result["run"]["eval_limit"] = eval_limit
    if err:
        result["run"]["retried"] = err
    _write(result, result_path(results, lc, task, core, size, seed, budget, weights))
    return result


XL_ROLES = {"unseen_xl", "unknown_xl", "offtopic_xl"}


def rescore(
    lc: LabConfig,
    result_file: Path,
    modes: tuple[str, ...] = ("int",),
    out_root: Path | None = None,
    log=print,
) -> dict:
    """Evaluate an already trained `qa` run on the large sets (F1X/F3X/F4X, specs/011) and merge
    the KPIs into its result file. The threshold chosen at training time is kept; nothing is
    retrained."""
    from ..bench.pc import run_pc
    from ..bench.suite import load_suite
    from ..knowledge.image import Image
    from .train import load_core

    out_root = Path(out_root or TRAINING / "runs" / "lab")
    result_file = Path(result_file)
    r = json.loads(result_file.read_text(encoding="utf-8"))
    run_ = r["run"]
    if run_["task"] != "qa":
        raise SystemExit("rescore: only question runs (task qa)")
    suite = load_suite(lc.suite)
    only = XL_ROLES & set(suite.sets)
    if not only:
        raise SystemExit(f"rescore: suite {lc.suite} has no *_xl sets")
    name = result_name(run_["core"], run_["size"], run_["seed"], run_["budget"], run_["weights"])
    out = out_root / lc.topic / "qa" / name.removesuffix(".json")
    data = qa_data(lc, run_["seed"], out_root)
    ab = alphabet_for(lc.cfg, data)
    image = data / "knowledge.utki"
    shape, state, model = load_core(out)
    if run_["weights"] == "ternary":
        from .cores import ternarize_state

        state = ternarize_state(state)
    img = Image(image.read_bytes())
    info = {
        "arch": shape.core,
        "size": r["costs"]["weight_bytes"],
        "params": shape.params,
        "ctx_len": shape.ctx_len,
        "vocab": shape.vocab,
        "name": f"lab-{shape.core}-{shape.size}",
        "seed": run_["seed"],
    }
    for mode in modes:
        th = float(r.get("threshold", {}).get(mode, {}).get("threshold", 0.0))
        meta = {
            "name": info["name"],
            "seed": run_["seed"],
            "codes": f"{img.codes_crc:08x}",
            "topic": img.topic,
            "margin": f"{th:.6g}",
        }
        subj = _subject(mode, shape, state, model, out, ab, image, meta, info, "qa")
        if subj.answerer is not None:
            subj.answerer.threshold = np.float32(th)
        log(f"== rescore {name} ({mode}) on {sorted(only)}")
        bench = run_pc(
            suite, model=out, facts=image, label=info["name"], only=only, log=log, subject=subj
        )
        for k in ("F1X", "F3X", "F4X"):
            if k in bench["kpis"]:
                r.setdefault(mode, {})[k] = bench["kpis"][k]
    r.setdefault("rescore", {})["xl_suite"] = suite.info()
    _write(r, result_file)
    return r


def _limited(suite, n: int):
    """Smoke runs: the first n items per set and the first n characters of each S1 section."""
    import copy

    s = copy.copy(suite)
    s.sets = {k: v[:n] for k, v in suite.sets.items()}
    s.s1 = {k: v[: 20 * n] for k, v in suite.s1.items()}
    s.s2 = suite.s2[: max(1, n // 4)]
    return s


def _run_block(lc, task, core, size, seed, budget, weights, force_gate, status) -> dict:
    return {
        "topic": lc.topic,
        "task": task,
        "core": core,
        "size": size,
        "seed": seed,
        "budget": budget,
        "weights": weights,
        "force_gate": force_gate,
        "status": status,
        "config": lc.path.name,
    }


def _env() -> dict:
    return {"commit": git_commit(), "date": dt.date.today().isoformat(), "host": platform.node()}


def _board_entries(board_dir: Path | None = None) -> list[dict]:
    from .gates import board_entries

    return board_entries(board_dir)


def _write(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
