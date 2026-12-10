"""Comparison rule and gates of the lab report (FR-012, FR-017, FR-020, FR-022; data-model.md Gate).

Decisions use the int (board) results. A difference counts only when it exceeds
max(spec 007 noise threshold, 2 × seed standard deviation); anything missing makes a condition
`not_measured` and the gate `open` (FR-023: no extrapolation).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

NOISE = {
    "F1X": 3.0,
    "F3X": 3.0,
    "F4X": 3.0,
    "F1": 3.0,
    "F2": 0.5,
    "F3": 3.0,
    "F4": 3.0,
    "F5": 3.0,
    "F8": 3.0,
    "S1": 0.02,
    "S3": 2.0,
}
HIGHER_BETTER = {
    "F1X": True,
    "F3X": True,
    "F4X": False,
    "F1": True,
    "F2": False,
    "F3": True,
    "F4": False,
    "F5": True,
    "F8": True,
    "S1": False,
    "S3": True,
}
TERNARY_RATIO = 1.5
FLASH_SHARE_MAX = 0.05
ARENA_SHARE = 0.5
SPEEDUP = 1.05
SIZE_ORDER = ("600k", "200k", "60k")
RECURRENT = ("G", "S", "R")
MIN_SEEDS = 3


# ---------------------------------------------------------------- loading


def load_results(root: Path) -> list[dict]:
    root = Path(root)
    out = []
    for p in sorted(root.rglob("*.json")) if root.exists() else []:
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        r["_file"] = str(p.relative_to(root))
        out.append(r)
    return out


def kpi_value(r: dict, kpi: str, mode: str = "int"):
    v = r.get(mode, {}).get(kpi, {})
    return (
        v.get("value")
        if isinstance(v, dict) and v.get("status", "measured") == "measured"
        else None
    )


def group(results: list[dict], topic: str, task: str, budget: float = 1, weights: str = "int8"):
    """{(core, size): [result per seed]} of finished runs."""
    out: dict = {}
    for r in results:
        run = r.get("run", {})
        if r.get("format") != "lab-run/1":
            continue
        if (run.get("topic"), run.get("task"), run.get("budget", 1), run.get("weights")) != (
            topic,
            task,
            budget,
            weights,
        ):
            continue
        if run.get("eval_limit"):
            continue  # smoke runs never decide anything
        out.setdefault((run["core"], run["size"]), []).append(r)
    for v in out.values():
        v.sort(key=lambda r: r["run"]["seed"])
    return out


def stats(runs: list[dict], kpi: str, mode: str = "int") -> dict:
    vals = [kpi_value(r, kpi, mode) for r in runs if r["run"].get("status") == "ok"]
    vals = [v for v in vals if v is not None]
    if not vals:
        return {"n": 0, "mean": None, "sd": None, "values": []}
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return {"n": len(vals), "mean": statistics.fmean(vals), "sd": sd, "values": vals}


def compare(a: dict, b: dict, kpi: str) -> dict:
    """a against b: better / worse / equal / not_measured (FR-012 noise rule)."""
    if a["mean"] is None or b["mean"] is None:
        return {"verdict": "not_measured", "diff": None, "threshold": None}
    diff = a["mean"] - b["mean"]
    thr = max(NOISE.get(kpi, 0.0), 2 * max(a["sd"] or 0.0, b["sd"] or 0.0))
    if abs(diff) <= thr:
        v = "equal"
    else:
        v = "better" if (diff > 0) == HIGHER_BETTER.get(kpi, True) else "worse"
    return {"verdict": v, "diff": round(diff, 3), "threshold": round(thr, 3)}


# ---------------------------------------------------------------- eligibility and ranking


def eligibility(runs: list[dict]) -> dict:
    if not runs:
        return {"flash": "not_measured", "arena": "not_measured", "time": "not_measured"}
    e = dict(runs[0]["costs"]["eligible"])
    if any(r["run"].get("status") == "unstable" for r in runs):
        e["stable"] = "unstable"
    return e


def is_eligible(e: dict) -> bool | None:
    """True / False, or None when only time is still pending."""
    if "over" in (e.get("flash"), e.get("arena"), e.get("time")) or e.get("stable") == "unstable":
        return False
    if e.get("flash") != "ok" or e.get("arena") != "ok":
        return None if "not_measured" in (e.get("flash"), e.get("arena")) else False
    return True if e.get("time") == "ok" else None


def costs_of(runs: list[dict]) -> dict:
    return runs[0]["costs"] if runs else {}


def rank(cands: list[str], g: dict, size: str) -> list[str]:
    """FR-012 tie rule: higher F1; tie → lower arena, faster µs/char, fewer weight bytes."""

    def key(c):
        runs = g.get((c, size), [])
        st = stats(runs, "F1X") if stats(runs, "F1X")["n"] else stats(runs, "F1")
        co = costs_of(runs)
        us = (co.get("us_per_char") or {}).get("value")
        return (
            -(st["mean"] if st["mean"] is not None else -1e9),
            co.get("arena_bytes", 1e9),
            us if us is not None else 1e12,
            co.get("weight_bytes", 1e9),
        )

    order = sorted(cands, key=key)
    # equal F1 within the noise rule → the tie keys above already decide; nothing else to do
    return order


def _cond(cid: str, text: str, state: str, value=None, limit=None) -> dict:
    return {"id": cid, "text": text, "state": state, "value": value, "limit": limit}


# ---------------------------------------------------------------- gate 012 (FR-022)


def gate_012(results: list[dict], topic: str = "schach") -> dict:
    g = group(results, topic, "qa")
    size = next((z for z in SIZE_ORDER if ("T0", z) in g), None)
    if size is None:
        return {
            "name": "012",
            "verdict": "open",
            "conditions": [],
            "recommendation": "Noch kein T0-Ergebnis: Kerntabelle nicht gemessen.",
            "size": None,
        }
    t0 = g[("T0", size)]
    t0_arena = costs_of(t0)["arena_bytes"]
    t0_us = (costs_of(t0).get("us_per_char") or {}).get("value")

    def check(core: str) -> tuple[list[dict], bool | None]:
        runs = g.get((core, size), [])
        conds = []
        if not runs:
            return [_cond(f"{core}:runs", f"{core} {size} gemessen", "not_measured")], None
        for k0 in ("F1", "F3", "F4"):
            # the large LLM-checked sets decide when both sides have them (F1X, F3X, F4X)
            kx = k0 + "X"
            k = kx if stats(runs, kx)["n"] and stats(t0, kx)["n"] else k0
            c = compare(stats(runs, k), stats(t0, k), k)
            st = {"better": "met", "equal": "met", "worse": "not_met"}.get(
                c["verdict"], "not_measured"
            )
            conds.append(
                _cond(
                    f"{core}:{k}",
                    f"{core} {k} nicht schlechter als T0",
                    st,
                    c["diff"],
                    c["threshold"],
                )
            )
        co = costs_of(runs)
        arena_ok = co["arena_bytes"] < ARENA_SHARE * t0_arena
        us = (co.get("us_per_char") or {}).get("value")
        if arena_ok:
            st = "met"
        elif us is None or t0_us is None:
            st = "not_measured"
        else:
            st = "met" if us * SPEEDUP < t0_us else "not_met"
        conds.append(
            _cond(
                f"{core}:gain",
                f"{core} Arena < ½ T0 ({t0_arena} B) oder > 5 % schneller",
                st,
                co["arena_bytes"],
                int(ARENA_SHARE * t0_arena),
            )
        )
        seeds = min(stats(runs, "F1")["n"], stats(t0, "F1")["n"])
        conds.append(
            _cond(
                f"{core}:seeds",
                f"{core} und T0 mit mindestens {MIN_SEEDS} Seeds (FR-006)",
                "met" if seeds >= MIN_SEEDS else "not_measured",
                seeds,
                MIN_SEEDS,
            )
        )
        el = is_eligible(eligibility(runs))
        conds.append(
            _cond(
                f"{core}:budget",
                f"{core} in den Produkt-Budgets (FR-001)",
                {True: "met", False: "not_met", None: "not_measured"}[el],
            )
        )
        states = [c["state"] for c in conds]
        ok = False if "not_met" in states else (None if "not_measured" in states else True)
        return conds, ok

    rec_ranked = rank([c for c in RECURRENT if (c, size) in g], g, size)
    conditions, best, best_ok = [], None, False
    for c in rec_ranked:
        conds, ok = check(c)
        conditions += conds
        if best is None and ok is not False:
            best, best_ok = c, ok
    t1_conds, t1_ok = check("T1")
    conditions += t1_conds
    if t1_ok is not False and best is not None:
        c = compare(stats(g.get(("T1", size), []), "F1"), stats(g[(best, size)], "F1"), "F1")
        t1_ok = (
            None
            if c["verdict"] == "not_measured"
            else (t1_ok if c["verdict"] != "worse" else False)
        )
    t1_measured = ("T1", size) in g
    if not rec_ranked and not t1_measured:
        verdict, rec = "open", "Noch keine Kandidaten außer T0 gemessen."
    elif best is None and not t1_measured:
        verdict, rec = (
            "no",
            (
                "Kein rekurrenter Kandidat erfüllt die Bedingungen (FR-022 c); "
                "T1 ist noch nicht gemessen."
            ),
        )
    elif t1_ok is True or (t1_ok is None and best is None):
        verdict = "go" if t1_ok else "open"
        rec = (
            f"Transformer-Format behalten und auf T1 verschlanken ({_shape_txt(g, 'T1', size)}); "
            "kein neues Format (FR-022 b)."
        )
    elif best is not None:
        verdict = "go" if best_ok else "open"
        co = costs_of(g[(best, size)])
        rec = (
            f"Spec 012 mit {best} bei {size} starten ({_shape_txt(g, best, size)}), Arena "
            f"{co['arena_bytes']} B statt T0 {t0_arena} B (FR-022 a)."
        )
    else:
        verdict, rec = (
            "no",
            "Der Transformer bleibt (FR-022 c): kein Kandidat erfüllt die Bedingungen.",
        )
    if verdict == "open" and (best is not None or t1_measured):
        rec = "Vorläufig: " + rec + " Offene Bedingungen stehen als nicht gemessen in der Tabelle."
    return {
        "name": "012",
        "size": size,
        "topic": topic,
        "verdict": verdict,
        "conditions": conditions,
        "recommendation": rec,
    }


def _shape_txt(g: dict, core: str, size: str) -> str:
    runs = g.get((core, size), [])
    if not runs:
        return "nicht gemessen"
    s = runs[0]["shape"]
    params = f"{s['params']:,}".replace(",", ".")
    return f"{s['n_layers']} × {s['d_model']}, d_ff {s['d_ff']}, {params} Parameter"


# ---------------------------------------------------------------- gate 013 (FR-017)


def gate_013(hybrid: list[dict], board: list[dict], core_us: dict | None = None) -> dict:
    conds = []
    if not hybrid:
        return {
            "name": "013",
            "verdict": "open",
            "conditions": [_cond("hybrid", "Hybrid-Vorversuch gelaufen", "not_measured")],
            "recommendation": "Hybrid-Vorversuch noch nicht gelaufen.",
        }
    h = sorted(hybrid, key=lambda x: x["core"])[0]
    sizes = sorted(h["mix"], key=float)
    core_st = _st(h["core_s1"])
    gains = {}
    for z in sizes:
        m = _st(h["mix"][z])
        gains[z] = (core_st["mean"] - m["mean"], max(NOISE["S1"], 2 * max(core_st["sd"], m["sd"])))
    big = sizes[-1]
    g, thr = gains[big]
    conds.append(
        _cond(
            "s1_gain",
            f"S1 Mischung@{big} MB um mehr als die Rauschschwelle unter Kern allein (3 Seeds)",
            "met" if g > thr and len(h["core_s1"]) >= 3 else "not_met",
            round(g, 4),
            round(thr, 4),
        )
    )
    mono = all(gains[a][0] <= gains[b][0] for a, b in zip(sizes, sizes[1:], strict=False))
    conds.append(
        _cond(
            "grows",
            "Gewinn wächst mit der Tabellengröße",
            "met" if mono else "not_met",
            {z: round(gains[z][0], 4) for z in sizes},
        )
    )
    fl = next((e for e in board if e.get("bench") == "flash/rand32x8"), None)
    us = (core_us or {}).get(h["core"])
    if fl is None or us is None:
        conds.append(
            _cond(
                "flash",
                "8 zufällige Flash-Lesezugriffe < 5 % der Zeit pro Zeichen des Partner-Kerns",
                "not_measured",
            )
        )
    else:
        share = fl["us_median"] / us
        conds.append(
            _cond(
                "flash",
                "8 zufällige Flash-Lesezugriffe < 5 % der Zeit pro Zeichen",
                "met" if share < FLASH_SHARE_MAX else "not_met",
                round(share, 4),
                FLASH_SHARE_MAX,
            )
        )
    conds.append(_cond("s3", "S3 nicht schlechter (Bewertungsbogen)", "not_measured"))
    st = [c["state"] for c in conds]
    verdict = "no" if "not_met" in st else ("open" if "not_measured" in st else "go")
    rec = {
        "go": "Spec 013 bauen (Flash-N-Gramm-Gedächtnis mit Mischer).",
        "no": "Roadmap-Schritt 8 (Spec 013) streichen: das Gate des Vorversuchs ist nicht erfüllt.",
        "open": "Spec 013 noch nicht entschieden: Bedingungen ohne Messung sind offen.",
    }[verdict]
    if verdict == "open" and "not_met" not in st and conds[0]["state"] == "met":
        rec += " Die PC-Bedingungen sind erfüllt."
    return {
        "name": "013",
        "verdict": verdict,
        "conditions": conds,
        "recommendation": rec,
        "core": h["core"],
    }


def _st(vals: list[float]) -> dict:
    return {"mean": statistics.fmean(vals), "sd": statistics.stdev(vals) if len(vals) > 1 else 0.0}


# ---------------------------------------------------------------- sub-bit gate (FR-020)


def kernel_ratios(board: list[dict]) -> dict:
    by = {e["bench"]: e for e in board if e.get("us_median")}
    out = {}
    for rows in (128, 512):
        base = by.get(f"matvec/int8/{rows}x128")
        if not base:
            continue
        for k in ("bit2", "tern", "lut"):
            e = by.get(f"matvec/{k}/{rows}x128")
            if e:
                out[f"{k}/{rows}"] = round(base["us_median"] / e["us_median"], 3)
    return out


def gate_ternary(board: list[dict]) -> dict:
    r = kernel_ratios(board)
    if not r:
        cond = _cond(
            "ratio",
            f"bester Sub-Bit-Kernel ≥ {TERNARY_RATIO}× int8 bei gleicher Parameterzahl",
            "not_measured",
        )
        return {
            "name": "ternary",
            "verdict": "open",
            "conditions": [cond],
            "ratios": r,
            "recommendation": "Sub-Bit-Gewichte: Kernel-Vergleich auf dem Board steht aus.",
        }
    best_k = max(r, key=r.get)
    ok = r[best_k] >= TERNARY_RATIO
    cond = _cond(
        "ratio",
        f"bester Sub-Bit-Kernel ≥ {TERNARY_RATIO}× int8 bei gleicher Parameterzahl",
        "met" if ok else "not_met",
        r[best_k],
        TERNARY_RATIO,
    )
    rec = (
        f"Ternäres Training verfolgen: {best_k} ist {r[best_k]}× so schnell wie int8 (FR-020)."
        if ok
        else f"Sub-Bit-Gewichte nicht verfolgen: bester Kernel {best_k} nur {r[best_k]}× int8. "
        "Wiedervorlage: ≥ 1,5× pro Zeichen bei gleicher Parameterzahl, oder ein Schritt braucht "
        "ein Netz über den 672-KB-Bereich bei int8 (subbit-gewichte)."
    )
    return {
        "name": "ternary",
        "verdict": "go" if ok else "no",
        "conditions": [cond],
        "ratios": r,
        "recommendation": rec,
    }


def board_entries(board_dir: Path) -> list[dict]:
    out: list[dict] = []
    d = Path(board_dir)
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        r = json.loads(p.read_text(encoding="utf-8"))
        if r.get("env", {}).get("host_only"):
            continue  # host timings are no board measurement
        out += r.get("entries", [])
    return out


def ternary_gate_open(board_dir: Path) -> tuple[bool, str]:
    g = gate_ternary(board_entries(board_dir))
    if g["verdict"] == "go":
        return True, g["recommendation"]
    r = g.get("ratios") or {}
    return False, ("no board kernel result" if not r else f"best ratio {max(r.values())}")
