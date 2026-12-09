"""specs/011 story 2: one smoke lab run per core writes a valid result (tiny shapes)."""

import json
from pathlib import Path

import pytest

from ultratiny.lab.run import load_lab_config, run

CFG = Path(__file__).parents[1] / "configs" / "lab" / "smoke.toml"


@pytest.mark.parametrize("core", ["T0", "T1", "G", "S", "R"])
def test_smoke_run(core, tmp_path):
    lc = load_lab_config(CFG)
    r = run(
        lc,
        core,
        "tiny",
        1,
        device="cpu",
        steps=10,
        eval_limit=4,
        out_root=tmp_path / "o",
        results=tmp_path / "r",
        log=lambda *a: None,
    )
    p = tmp_path / "r" / "schach" / "qa" / f"{core}-tiny-s1.json"
    saved = json.loads(p.read_text())
    assert saved["run"]["status"] == "ok" and saved["format"] == "lab-run/1"
    for mode in ("float", "int"):
        for k in ("F1", "F3", "F4"):
            v = saved[mode][k]
            assert v.get("status") == "measured" and isinstance(v["value"], (int, float))
        assert saved[mode]["S1"].get("value") is None  # qa runs never claim S1
    # time: "pending" without board results, else from the committed board measurements
    assert saved["costs"]["eligible"]["time"] in ("pending", "ok", "over")
    us = saved["costs"]["us_per_char"]
    assert us.get("status") == "not_measured" or us["value"] > 0
    assert r["shape"]["core"] == core


def test_ternary_refused_without_board_gate(tmp_path):
    lc = load_lab_config(CFG)
    with pytest.raises(SystemExit, match="kernel gate"):
        run(
            lc,
            "G",
            "tiny",
            1,
            weights="ternary",
            device="cpu",
            steps=5,
            eval_limit=2,
            out_root=tmp_path / "o",
            results=tmp_path / "r",
            board_dir=tmp_path / "no-board",  # no kernel result: the gate is not met
            log=lambda *a: None,
        )


def test_ternary_with_forced_gate_is_recorded(tmp_path):
    lc = load_lab_config(CFG)
    r = run(
        lc,
        "G",
        "tiny",
        1,
        weights="ternary",
        device="cpu",
        steps=5,
        eval_limit=2,
        out_root=tmp_path / "o",
        results=tmp_path / "r",
        force_gate=True,
        log=lambda *a: None,
    )
    assert r["run"]["force_gate"] is True and r["run"]["weights"] == "ternary"
