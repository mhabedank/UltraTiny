"""Large LLM-checked sets (specs/011): F1X/F3X/F4X and tools/bench_assemble_xl.py."""

import shutil
import sys
from pathlib import Path

from ultratiny.bench.scoring import fact_kpis
from ultratiny.bench.suite import load_suite, read_tsv

FIX = Path(__file__).parent / "fixtures" / "bench_mini"
sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
import bench_assemble_xl  # noqa: E402


def _rec(s, cls, kind="fact"):
    return {"set": s, "kind": kind, "type": "t", "class": cls, "ok": cls == "correct"}


def test_xl_kpis_only_when_present():
    base = [_rec("unseen", "correct"), _rec("unknown", "refused", "unknown")]
    assert "F1X" not in fact_kpis(base)
    xl = base + [_rec("unseen_xl", "correct"), _rec("unseen_xl", "refused"),
                 _rec("unseen_xl", "wrong"), _rec("unseen_xl", "correct"),
                 _rec("offtopic_xl", "refused", "refuse")]  # fmt: skip
    k = fact_kpis(xl)
    assert k["F1X"]["value"] == 50.0 and k["F1X"]["n"] == 4
    assert k["F4X"]["value"] == 25.0
    assert k["F3X"]["value"] == 100.0
    assert k["F1"]["n"] == 1  # the reviewed set is scored on its own


def test_assemble_xl_drops_known_questions(tmp_path):
    d = tmp_path / "suite"
    shutil.copytree(FIX, d)
    suite = load_suite(d)
    (obj, prop), _ = next(iter(sorted(suite.facts.items())))
    old_q = next(iter(suite.sets["unseen"])).question
    px = d / "proposals-xl"
    px.mkdir()
    (px / "questions.tsv").write_text(
        "property\tobject\tquestion\tsource\n"
        f"{prop}\t{obj}\t{old_q}\tllm:x\n"
        f"{prop}\t{obj}\tGanz neue Frage zu {obj}?\tllm:x\n"
        f"{prop}\tunbekannt\tFrage ohne Fakt?\tllm:x\n",
        encoding="utf-8",
    )
    (px / "unknown.tsv").write_text("question\tsource\nWas ist Fantasium?\tllm:x\n", "utf-8")
    (px / "offtopic.tsv").write_text(
        "question\ttheme\tsource\nWer gewann?\tSport\tllm:x\n", "utf-8"
    )
    assert bench_assemble_xl.main(["--suite", str(d)]) == 0
    ux = read_tsv(d / "sets" / "unseen_xl.tsv")
    assert [r["question"] for r in ux] == [f"Ganz neue Frage zu {obj}?"]
    assert ux[0]["expected"] == f"{prop}: {obj}" and ux[0]["id"] == "ux/0001"
    assert len(read_tsv(d / "sets" / "unknown_xl.tsv")) == 1
    assert len(read_tsv(d / "sets" / "offtopic_xl.tsv")) == 1
