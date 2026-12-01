"""`ut pipeline` for question data (specs/009 contracts/cli.md): datagen → train → export (UTNY
v3) → evaluation with the Python console reference → threshold → re-export → question cases →
design-B classifier (model.utqc, bqcases.tsv; seeded with the run seed) → budget. Nothing here
names a topic."""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

import numpy as np

from ..config import Config
from ..datagen import read_jsonl
from ..knowledge.image import Image
from .answer import Answerer
from .datagen import generate
from .threshold import choose

EVAL_SETS = ("val", "heldout_combo", "heldout_family")
QC_MAX = 58982  # UT_QC_MAX, firmware-nodemcu/include/layout.h


def expected_answer(img: Image, row: dict) -> bytes:
    return img.query_view(img.view(row["view"]), row["key"].encode())


def evaluate(model: Path, image: bytes, data: Path, limit: int | None = None) -> dict:
    ans = Answerer(model, image)
    img = ans.img
    out: dict = {}
    for name in EVAL_SETS:
        rows = read_jsonl(data / f"{name}.jsonl")[:limit]
        res = []
        for r in rows:
            a = ans.answer(r["prompt"])
            ok = a["printed"] == expected_answer(img, r)
            res.append({"prompt": r["prompt"], "ok": ok, "decision": a["decision"],
                        "margin": None if a["margin"] is None else float(a["margin"]),
                        "printed": a["printed"].decode("utf-8", "replace")})  # fmt: skip
        n = len(res)
        refused = sum(r["printed"].startswith(img.t_unknown.decode()) for r in res)
        wrong = sum((not r["ok"]) and r["decision"] in ("fact", "ambiguous") for r in res)
        out[name] = {"n": n, "accuracy": round(sum(r["ok"] for r in res) / n, 4) if n else None,
                     "wrong_fact": round(wrong / n, 4) if n else None,
                     "refused": round(refused / n, 4) if n else None, "_results": res}  # fmt: skip
    return out


def margin_hex(m) -> str:
    """float32 bit pattern as 8 hex digits (exact comparison in C), "-" for text answers; a
    design-B classifier margin (int) as "i" + its 32-bit two's complement."""
    if m is None:
        return "-"
    if isinstance(m, int):
        return f"i{m & 0xFFFFFFFF:08x}"
    return f"{struct.unpack('<I', struct.pack('<f', np.float32(m)))[0]:08x}"


def write_cases(model: Path, image: bytes, questions: list[str], out: Path,
                qc: bytes | None = None) -> int:  # fmt: skip
    """Golden question cases for `utiny-host --q-cases` (question, printed, margin bits)."""
    ans = Answerer(model, image, qc)
    max_q = ans.ref.cfg.ctx_len - 2 - 32
    rows = ["question\tprinted\tmargin\tdecision"]
    seen = set()
    for q in questions:
        q = " ".join(q.replace("\t", " ").split())
        if not q or q in seen or len(q) > max_q or q.startswith("/"):
            continue
        seen.add(q)
        a = ans.answer(q)
        rows.append("\t".join([q, a["printed"].decode("utf-8", "replace"), margin_hex(a["margin"]),
                               a["decision"]]))  # fmt: skip
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(rows) - 1


def run(a, cfg: Config) -> int:
    from ..cli import budget_check_nodemcu, cmd_export
    from ..train import train

    out = Path(a.out)
    data = out / "data"
    print("== datagen (questions, specs/009)")
    stats = generate(cfg, data, a.seed)
    print(json.dumps({k: v for k, v in stats.items() if k != "per_view"}, indent=1,
                     ensure_ascii=False))  # fmt: skip
    image = (data / "knowledge.utki").read_bytes()
    facts = out / "knowledge.utki"
    facts.write_bytes(image)
    print("== train")
    train(cfg, data, out, a.seed, a.device)
    model = out / "model.utny"
    print("== export (UTNY v3)")
    cmd_export(argparse.Namespace(ckpt=str(out / "ckpt.pt"), out=str(model), facts=str(facts),
                                  margin="0"))  # fmt: skip
    print("== eval (Python console reference)")
    rep = evaluate(model, image, data, getattr(a, "eval_limit", None))
    th = choose(rep["val"]["_results"])
    print(f"threshold (val): {th}")
    cmd_export(argparse.Namespace(ckpt=str(out / "ckpt.pt"), out=str(model), facts=str(facts),
                                  margin=f"{th['threshold']:.6g}"))  # fmt: skip
    rep = evaluate(model, image, data, getattr(a, "eval_limit", None))
    results = {k: v.pop("_results") for k, v in rep.items()}
    for k, v in rep.items():
        print(f"{k}: {v}")
    rep["threshold"] = th
    (out / "eval.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    (out / "eval_results.json").write_text(json.dumps(results, ensure_ascii=False) + "\n")
    print("== question cases")
    qs = [r["prompt"] for name in EVAL_SETS for r in read_jsonl(data / f"{name}.jsonl")[:40]]
    n = write_cases(model, image, qs, out / "qcases.tsv")
    print(f"{n} cases -> {out / 'qcases.tsv'}")
    print("== classifier (design B, CPU)")
    from .classifier import read_pairs, train_classifier

    val = [(r["prompt"], r["letter"]) for r in read_jsonl(data / "val.jsonl")]
    qc, qrep = train_classifier(read_pairs(data / "train_b.tsv"), val, image, a.seed)
    qc_bytes = qc.to_bytes()
    (out / "model.utqc").write_bytes(qc_bytes)
    (out / "classifier.json").write_text(json.dumps(qrep, indent=1, ensure_ascii=False) + "\n")
    n = write_cases(model, image, qs, out / "bqcases.tsv", qc_bytes)
    print(f"{out / 'model.utqc'} ({len(qc_bytes)} B), {n} cases -> {out / 'bqcases.tsv'}")
    print("== budget")
    budget = budget_check_nodemcu(model, facts)
    budget["qc_bytes"], budget["qc_budget"] = len(qc_bytes), QC_MAX
    budget["qc_ok"] = len(qc_bytes) <= QC_MAX
    budget["ok"] = budget["ok"] and budget["qc_ok"]
    (out / "budget.json").write_text(json.dumps(budget, indent=2) + "\n")
    print(json.dumps(budget, indent=2))
    if not budget["ok"]:
        print("FAILED: budget")
        return 1
    print("OK")
    return 0
