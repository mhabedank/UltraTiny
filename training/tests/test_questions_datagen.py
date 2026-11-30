"""Question generator and console reference (specs/009 tasks T014, T029–T031)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from ultratiny.alphabet import FN_CHAR, MARKER_CHAR0
from ultratiny.bench.suite import all_questions, norm_q
from ultratiny.config import load_config
from ultratiny.questions.datagen import generate
from ultratiny.questions.threshold import choose

CFG = Path(__file__).parents[1] / "configs" / "q-smoke.toml"


@pytest.fixture(scope="module")
def data(tmp_path_factory) -> Path:
    cfg = load_config(CFG)
    cfg = replace(cfg, data=replace(cfg.data, explanations=[], free_facts=[], augment_refusals=[]))
    out = tmp_path_factory.mktemp("q")
    generate(cfg, out, 1234)
    return out


def test_every_view_and_held_family(data):
    s = json.loads((data / "datagen.json").read_text(encoding="utf-8"))
    assert s["markers"] == 9 and s["vocab_size"] == 102
    assert len(s["per_view"]) == 44 and min(s["per_view"].values()) > 0
    lines = (data / "train.txt").read_text(encoding="utf-8").splitlines()
    targets = [ln.split("\t")[1] for ln in lines]
    assert any(t.startswith(FN_CHAR) and MARKER_CHAR0 <= ord(t[-1]) < MARKER_CHAR0 + 9
               for t in targets)  # fmt: skip
    held = [json.loads(x) for x in (data / "heldout_family.jsonl").read_text().splitlines()]
    assert held and all(r["family"] == s["held_families"][r["view"]] for r in held)


def test_no_test_question_in_training(data):
    bench = all_questions()
    for ln in (data / "train.txt").read_text(encoding="utf-8").splitlines():
        q = "".join(c for c in ln.split("\t")[0] if ord(c) >= 0x20)
        assert norm_q(q) not in bench


def test_deterministic(data, tmp_path):
    cfg = load_config(CFG)
    cfg = replace(cfg, data=replace(cfg.data, explanations=[], free_facts=[], augment_refusals=[]))
    generate(cfg, tmp_path, 1234)
    assert (tmp_path / "train.txt").read_bytes() == (data / "train.txt").read_bytes()


def test_threshold_choice():
    res = [{"margin": m, "ok": ok} for m, ok in
           [(0.5, False), (1.0, True), (2.0, True), (3.0, True), (0.7, False)]]  # fmt: skip
    t = choose(res)
    assert t["threshold"] == 1.0 and t["accepted"] == 3 and t["wrong_rate"] == 0.0
    assert choose([{"margin": None, "ok": True}])["threshold"] == 0.0
