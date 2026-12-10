"""specs/011 FR-012/FR-017/FR-020/FR-022/FR-023: gates and the report on synthetic results."""

import copy
import json

from ultratiny.lab import gates
from ultratiny.lab.report import build_report


def _res(core, size, seed, f1, f3=70.0, f4=5.0, arena=10000, topic="schach", task="qa"):
    kp = {"F1": f1, "F3": f3, "F4": f4}
    return {
        "format": "lab-run/1",
        "run": {
            "topic": topic,
            "task": task,
            "core": core,
            "size": size,
            "seed": seed,
            "budget": 1,
            "weights": "int8",
            "status": "ok",
        },
        "shape": {"n_layers": 3, "d_model": 80, "d_ff": 240, "params": 200000},
        "costs": {
            "arena_bytes": arena,
            "weight_bytes": 200000,
            "state_bytes": 1000,
            "max_question": 70,
            "us_per_char": {"status": "not_measured"},
            "eligible": {"flash": "ok", "arena": "ok", "time": "pending"},
        },
        "int": {k: {"value": v, "status": "measured"} for k, v in kp.items()},
        "float": {k: {"value": v, "status": "measured"} for k, v in kp.items()},
        "env": {"date": "2026-12-09"},
    }


def _runs(g_f1):
    out = []
    for seed in (1, 2, 3):
        out.append(_res("T0", "200k", seed, 78.0 + seed * 0.1, arena=18832))
        out.append(_res("G", "200k", seed, g_f1 + seed * 0.1, arena=3920))
    return out


def test_noise_rule():
    a = {"mean": 80.0, "sd": 0.5, "n": 3}
    b = {"mean": 78.0, "sd": 0.5, "n": 3}
    assert gates.compare(a, b, "F1")["verdict"] == "equal"  # 2 ≤ max(3, 1)
    a["mean"] = 82.0
    assert gates.compare(a, b, "F1")["verdict"] == "better"
    a["sd"] = 3.0  # 4 ≤ 2 × 3
    assert gates.compare(a, b, "F1")["verdict"] == "equal"
    assert gates.compare({"mean": 3, "sd": 0}, {"mean": 8, "sd": 0}, "F4")["verdict"] == "better"


def test_gate_012_open_without_board_time_but_names_the_core():
    g = gates.gate_012(_runs(78.0))
    assert g["verdict"] == "open" and "G" in g["recommendation"]


def test_gate_012_no_when_recurrent_core_is_worse():
    g = gates.gate_012(_runs(60.0))
    assert g["verdict"] == "no"


def test_gate_012_go_with_board_time():
    runs = _runs(78.0)
    for r in runs:
        r["costs"]["eligible"]["time"] = "ok"
    assert gates.gate_012(runs)["verdict"] == "go"


def test_ternary_gate():
    board = [
        {"bench": "matvec/int8/512x128", "us_median": 100.0},
        {"bench": "matvec/lut/512x128", "us_median": 80.0},
    ]
    assert gates.gate_ternary(board)["verdict"] == "no"
    board[1]["us_median"] = 50.0
    assert gates.gate_ternary(board)["verdict"] == "go"
    assert gates.gate_ternary([])["verdict"] == "open"


def test_gate_013():
    h = {
        "core": "G",
        "core_s1": [3.0, 3.01, 2.99],
        "ppm": {"1": [4.0]},
        "mix": {"0.25": [2.9, 2.9, 2.9], "1": [2.8, 2.8, 2.8], "2": [2.7, 2.7, 2.7]},
    }
    g = gates.gate_013([h], [{"bench": "flash/rand32x8", "us_median": 100.0}], {"G": 10000.0})
    states = {c["id"]: c["state"] for c in g["conditions"]}
    assert states["s1_gain"] == "met" and states["grows"] == "met" and states["flash"] == "met"
    assert g["verdict"] == "open"  # S3 rating is still open
    h2 = copy.deepcopy(h)
    h2["mix"]["2"] = [2.95] * 3
    assert gates.gate_013([h2], [], {})["verdict"] == "no"


def test_report_deterministic_and_check(tmp_path):
    root = tmp_path / "lab"
    (root / "runs" / "schach" / "qa").mkdir(parents=True)
    for r in _runs(78.0):
        p = root / "runs" / "schach" / "qa" / f"{r['run']['core']}-200k-s{r['run']['seed']}.json"
        p.write_text(json.dumps(r))
    (root / "runs" / "x.json").write_text(json.dumps({"format": "other/9"}))
    assert build_report(root) == 0
    first = (root / "report.md").read_text()
    assert build_report(root, check=True) == 0
    assert "nicht gemessen" in first and "Unbekanntes Ergebnisformat" in first
    (root / "report.md").write_text("x")
    assert build_report(root, check=True) == 1


def test_host_only_board_files_are_ignored(tmp_path):
    (tmp_path / "a.json").write_text(
        json.dumps({"env": {"host_only": True}, "entries": [{"bench": "x", "us_median": 1}]})
    )
    assert gates.board_entries(tmp_path) == []
