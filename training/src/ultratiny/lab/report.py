"""Lab report (spec story 6, FR-021–FR-023; data-model.md LabReport).

Built only from result files under bench/results/lab/ (runs/, board/, hybrid/), deterministic:
same files → same bytes. Missing numbers are printed as "nicht gemessen", never estimated
from elsewhere. Markdown and HTML share one section model.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from . import CORES, SIZES
from .costs import BASE_MS, FLOAT_WEIGHT, _mats, eligible, rough_ms, us_per_char
from .gates import (
    HIGHER_BETTER,
    board_entries,
    compare,
    costs_of,
    eligibility,
    gate_012,
    gate_013,
    gate_ternary,
    group,
    is_eligible,
    load_results,
    stats,
)
from .shapes import Shape

REPO = Path(__file__).resolve().parents[4]
DEFAULT_ROOT = REPO / "bench" / "results" / "lab"
NM = "nicht gemessen"
STATE_DE = {"met": "erfüllt", "not_met": "nicht erfüllt", "not_measured": NM}
VERDICT_DE = {"go": "go", "no": "nein", "open": "offen"}


# ---------------------------------------------------------------- formatting


def f(v, nd: int = 1) -> str:
    if v is None:
        return NM
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    if isinstance(v, int):
        return f"{v:,}".replace(",", ".")
    return str(v)


def ms(st: dict, nd: int = 1) -> str:
    if st["mean"] is None:
        return NM
    s = f"{st['mean']:.{nd}f}"
    if st["n"] > 1:
        s += f" ± {st['sd']:.{nd}f}"
    return s + f" ({st['n']})"


class Doc:
    def __init__(self):
        self.blocks: list[tuple] = []

    def h(self, level: int, text: str):
        self.blocks.append(("h", level, text))

    def p(self, text: str):
        self.blocks.append(("p", text))

    def ul(self, items: list[str]):
        self.blocks.append(("ul", items))

    def table(self, head: list[str], rows: list[list[str]]):
        self.blocks.append(("table", head, rows))

    def markdown(self) -> str:
        out = []
        for b in self.blocks:
            if b[0] == "h":
                out.append("#" * b[1] + " " + b[2])
            elif b[0] == "p":
                out.append(b[1])
            elif b[0] == "ul":
                out.append("\n".join(f"- {x}" for x in b[1]))
            else:
                _, head, rows = b
                lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                lines += ["| " + " | ".join(r) + " |" for r in rows]
                out.append("\n".join(lines))
        return "\n\n".join(out) + "\n"

    def html(self, title: str) -> str:
        e = html.escape
        o = [
            "<!doctype html><html lang='de'><head><meta charset='utf-8'>",
            "<meta name='viewport' content='width=device-width, initial-scale=1'>",
            f"<title>{e(title)}</title><style>",
            "body{font-family:system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:16px;"
            "line-height:1.45;color:#1d1d1f;background:#fff}",
            "table{border-collapse:collapse;margin:8px 0 16px;font-size:14px;display:block;"
            "overflow-x:auto}th,td{border:1px solid #ccc;padding:4px 8px;text-align:left;"
            "white-space:nowrap}th{background:#f2f2f2}",
            "@media (prefers-color-scheme: dark){body{background:#111;color:#eee}"
            "th{background:#222}th,td{border-color:#444}}",
            "</style></head><body><main>",
        ]
        for b in self.blocks:
            if b[0] == "h":
                o.append(f"<h{b[1]}>{e(b[2])}</h{b[1]}>")
            elif b[0] == "p":
                o.append(f"<p>{e(b[1])}</p>")
            elif b[0] == "ul":
                o.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in b[1]) + "</ul>")
            else:
                _, head, rows = b
                o.append(
                    "<table><thead><tr>"
                    + "".join(f"<th>{e(x)}</th>" for x in head)
                    + "</tr></thead><tbody>"
                )
                for r in rows:
                    o.append("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>")
                o.append("</tbody></table>")
        o.append("</main></body></html>")
        return "\n".join(o) + "\n"


# ---------------------------------------------------------------- sections


def time_split(board: list[dict], t0_shape) -> tuple[list[list[str]], list[str]]:
    """Stage table and the flash/MAC/float/rest split (research R10)."""
    by = {e["bench"]: e for e in board}
    rows, notes = [], []
    positions = sorted({int(k.split("@")[1]) for k in by if k.startswith("total@")})
    if not positions:
        return [], ["Stufenprofil: " + NM + " (Board-Lauf `lab_board.py profile`)."]
    stages = sorted({k.split("/")[1].split("@")[0] for k in by if k.startswith("stage/")})
    for st in stages + ["total"]:
        row = [st]
        for p in positions:
            k = f"stage/{st}@{p}" if st != "total" else f"total@{p}"
            row.append(f(by.get(k, {}).get("us_median")))
        rows.append(row)
    tot = {p: by[f"total@{p}"]["us_median"] for p in positions}
    ssum = {
        p: sum(by.get(f"stage/{s}@{p}", {}).get("us_median", 0) for s in stages) for p in positions
    }
    rows.append(["Summe Stufen / gesamt"] + [f"{ssum[p] / tot[p]:.1%}" for p in positions])
    fl, nos = by.get("split/matvec128_flash"), by.get("split/matvec128_noscale")
    q = by.get("split/quantize")
    p = 52 if 52 in tot else positions[0]
    mv_stages = ("qkv", "wo", "ffn", "head")
    if fl and nos and q and t0_shape is not None and all(f"stage/{x}@{p}" in by for x in mv_stages):
        mats = _mats(t0_shape)
        w = sum(r * c for _, r, c in mats)
        n_rows = sum(r for _, r, _ in mats)
        n_q = sum(c for _, _, c in mats)
        mv = sum(by[f"stage/{x}@{p}"]["us_median"] for x in mv_stages)
        mac_us = w * nos["us_median"] / (128 * 128)  # 128×128 stays in the flash cache
        rescale_us = n_rows * max(0.0, fl["us_median"] - nos["us_median"]) / 128
        quant_us = n_q * q["us_median"] / 128
        flash_us = max(0.0, mv - mac_us - rescale_us - quant_us)
        attn_us = by[f"stage/attn@{p}"]["us_median"]
        norm_us = by.get(f"stage/norm@{p}", {}).get("us_median", 0.0)
        rest = tot[p] - flash_us - mac_us - rescale_us - quant_us - attn_us - norm_us
        t = tot[p]
        notes.append(
            f"Aufteilung bei Position {p} ({f(t)} µs pro Zeichen): Flash-Wartezeit "
            f"{flash_us / t:.1%}, int8-MAC {mac_us / t:.1%}, Attention {attn_us / t:.1%}, "
            f"Quantisierung {quant_us / t:.1%}, Reskalierung {rescale_us / t:.1%}, Normen "
            f"{norm_us / t:.1%}, Rest {rest / t:.1%}. Methode (research R10, nach der ersten "
            "Board-Messung korrigiert): Ein Matvec mit 128 × 128 liegt im Flash-Cache "
            "(aus Flash und aus RAM gleich schnell), sein Tempo pro Gewicht ist die reine "
            "MAC-Zeit. Die Matvec-Stufen des Modells streamen 600 KB pro Zeichen; was sie über "
            "MAC, Reskalierung und Quantisierung hinaus brauchen, ist Flash-Wartezeit."
        )
    else:
        notes.append("Aufteilung Flash/MAC/Gleitkomma: " + NM + " (`lab_board.py split`).")
    return [["Stufe"] + [f"µs @{p}" for p in positions]] + rows, notes


def core_table(results: list[dict], topic: str, task: str, budget: float = 1) -> list[list[str]]:
    g = group(results, topic, task, budget)
    if task == "qa":
        kp = ("F1", "F3", "F4")
        if any("F1X" in r.get("int", {}) for v in g.values() for r in v):
            kp = ("F1", "F3", "F4", "F1X", "F3X", "F4X")
    else:
        kp = ("S1", "S2")
    head = ["Kern", "Größe", "Parameter", "Gewichte B", "Arena B", "Zustand B"]
    head += [f"{k} int" for k in kp] + [
        f"{kp[0]} float",
        f"{kp[0]} vs T0",
        "max. Frage",
        "µs/Zeichen (Board)",
        "Tempo grob geschätzt",
        "Budget",
    ]
    rows = []
    for size in SIZES:
        t0 = g.get(("T0", size), [])
        for core in CORES:
            runs = g.get((core, size), [])
            if not runs:
                continue
            co = costs_of(runs)
            r = [
                core,
                size,
                f(runs[0]["shape"]["params"]),
                f(co["weight_bytes"]),
                f(co["arena_bytes"]),
                f(co["state_bytes"]),
            ]
            for k in kp:
                r.append(ms(stats(runs, k), 2 if k == "S1" else 1))
            r.append(ms(stats(runs, kp[0], "float"), 2 if kp[0] == "S1" else 1))
            if core == "T0":
                r.append("Referenz")
            else:
                c = compare(stats(runs, kp[0]), stats(t0, kp[0]), kp[0])
                word = {
                    "better": "besser",
                    "worse": "schlechter",
                    "equal": "gleich",
                    "not_measured": NM,
                }[c["verdict"]]
                r.append(
                    word
                    if c["diff"] is None
                    else f"{word} ({c['diff']:+g}, Schwelle {c['threshold']:g})"
                )
            r.append(str(co["max_question"]) if co["max_question"] != "state" else "Zustand")
            us = co.get("us_per_char") or {}
            r.append(
                f(us.get("value"))
                + {"estimate": " (Schätzung)", "board_scaled": " (skaliert)"}.get(
                    us.get("source"), ""
                )
            )
            try:
                sh = Shape(**{k: v for k, v in runs[0]["shape"].items() if k != "params"})
                est = rough_ms(sh)
                r.append(f"{est:.0f} ms ≈ {1000 / est:.1f} Z/s".replace(".", ","))
            except (TypeError, ValueError):  # incomplete shape in the result file
                r.append(NM)
            el = is_eligible(eligibility(runs))
            r.append({True: "ok", False: "über Budget", None: "offen (Zeit)"}[el])
            rows.append(r)
    return [head] + rows


def kernel_table(board: list[dict]) -> list[list[str]]:
    rows = []
    for e in sorted(board, key=lambda x: x["bench"]):
        if e["bench"].split("/")[0] not in ("matvec", "table", "float", "core", "flash"):
            continue
        ok = e.get("host_checksum_ok")
        rows.append(
            [
                e["bench"],
                f(e["us_median"]),
                f(e.get("us_worst")),
                str(e.get("reps")),
                f(e.get("arena")),
                {True: "gleich", False: "VERSCHIEDEN", None: "–"}[ok],
            ]
        )
    return [
        ["Benchmark", "µs Median", "µs schlechtester", "Wdh.", "Arena B", "Prüfsumme Host"]
    ] + rows


def gate_block(doc: Doc, g: dict) -> None:
    doc.p(f"**Urteil: {VERDICT_DE[g['verdict']]}.** {g['recommendation']}")
    if g["conditions"]:
        doc.table(
            ["Bedingung", "Zustand", "Wert", "Grenze"],
            [
                [c["text"], STATE_DE[c["state"]], _j(c.get("value")), _j(c.get("limit"))]
                for c in g["conditions"]
            ],
        )


def _j(v) -> str:
    if v is None:
        return "–"
    if isinstance(v, dict):
        return ", ".join(f"{k}: {x}" for k, x in v.items())
    return str(v)


# ---------------------------------------------------------------- build


def build_doc(root: Path) -> Doc:
    runs = load_results(root / "runs")
    board = board_entries(root / "board")
    hybrid = [r for r in load_results(root / "hybrid") if r.get("format") == "lab-hybrid/1"]
    unknown = sorted(
        {r.get("format") for r in runs if r.get("format") not in ("lab-run/1",)} - {None}
    )
    dates = sorted(r.get("env", {}).get("date", "") for r in runs + hybrid)
    doc = Doc()
    doc.h(1, "Kern-Labor: Laborbericht (Spec 011)")
    doc.p(
        f"Erzeugt aus {len(runs)} Lauf-Ergebnissen, {len(board)} Board-Messwerten und "
        f"{len(hybrid)} Hybrid-Ergebnissen; neuestes Ergebnis {dates[-1] if dates else '–'}. "
        "Entscheidungen nutzen die Ganzzahl-Simulation (so rechnet das Board). Ein Unterschied "
        "zählt erst über max(Rauschschwelle aus Spec 007, 2 × Seed-Streuung)."
    )

    from .shapes import find_shape

    t0_shape = find_shape("T0", "600k", 98)
    for r in runs:  # board times are added at report time, so later board runs count
        try:
            sh = Shape(**{k: v for k, v in r["shape"].items() if k != "params"})
        except (KeyError, TypeError, ValueError):
            continue
        us = us_per_char(sh, r["costs"], board)
        r["costs"]["us_per_char"] = us
        r["costs"]["eligible"] = eligible(r["costs"], us)

    doc.h(2, "Empfehlungen")
    has_chem = any(
        r.get("run", {}).get("topic") == "chemie" and r["run"].get("task") == "qa" for r in runs
    )
    main_topic, other = ("chemie", "schach") if has_chem else ("schach", "chemie")
    g12 = gate_012(runs, main_topic)
    doc.h(3, f"Spec 012: Kern ({main_topic.capitalize()}, Größe {g12.get('size') or '–'})")
    gate_block(doc, g12)
    if any(r.get("run", {}).get("topic") == other for r in runs):
        doc.h(3, f"Spec 012: Gegenprobe {other.capitalize()}")
        gate_block(doc, gate_012(runs, other))
    core_us = {}
    for h in hybrid:
        gl = group(runs, "chemie", "lm").get((h["core"], h.get("size", "200k")), [])
        us = (costs_of(gl).get("us_per_char") or {}).get("value") if gl else None
        core_us[h["core"]] = us
    doc.h(3, "Spec 013: Flash-Gedächtnis mit Mischer")
    gate_block(doc, gate_013(hybrid, board, core_us))
    doc.h(3, "Sub-Bit-Gewichte (ternär / 2 Bit)")
    gate_block(doc, gate_ternary(board))

    doc.h(2, "Zeit pro Zeichen auf dem Board (Geschichte 1)")
    table, notes = time_split(board, t0_shape)
    if table:
        doc.table(table[0], table[1:])
    for n in notes:
        doc.p(n)

    for topic, task, title in (
        ("schach", "qa", "Kernvergleich Schach, Fragen (Pfad A)"),
        ("chemie", "qa", "Kernvergleich Chemie, Fragen (Pfad A)"),
        ("chemie", "lm", "Kernvergleich Chemie, Fließtext (S1/S2)"),
    ):
        doc.h(2, title)
        t = core_table(runs, topic, task)
        if len(t) == 1:
            doc.p(f"{NM}.")
            continue
        doc.table(t[0], t[1:])
        doc.p(
            "„Tempo grob geschätzt“ ist keine Messung: die Board-Messung des heutigen Modells "
            f"(T0 600K, 4,8 Zeichen/s ≈ {BASE_MS:.0f} ms pro Zeichen) skaliert mit den "
            "Rechenoperationen pro Zeichen (int8-MACs + Tabellenzugriffe + "
            f"{FLOAT_WEIGHT:g} × Software-Gleitkomma; der Faktor {FLOAT_WEIGHT:g} ist angenommen, "
            "bis die Zeitaufteilung auf dem Board ihn misst). Zielwert ≥ 5 Zeichen/s."
        )
        have = {(r[0], r[1]) for r in t[1:]}
        missing = [f"{c} {z}" for z in SIZES for c in CORES if (c, z) not in have]
        if missing:
            doc.p(f"{NM}: " + ", ".join(missing) + ".")
    second = [r for r in runs if r.get("run", {}).get("budget", 1) != 1]
    doc.h(2, "Zweites Trainingsbudget (FR-010)")
    if second:
        budgets = sorted({r["run"]["budget"] for r in second})
        for b in budgets:
            doc.p(f"Budget × {b:g}:")
            t = core_table(runs, "schach", "qa", b)
            doc.table(t[0], t[1:])
    else:
        doc.p(f"{NM}.")

    doc.h(2, "Kernel und Kern-Schritte auf dem Board (Geschichte 3)")
    kt = kernel_table(board)
    if len(kt) > 1:
        doc.table(kt[0], kt[1:])
    else:
        doc.p(f"{NM} (`lab_board.py kernels/cores/flash`).")

    doc.h(2, "Hybrid-Vorversuch (Geschichte 4)")
    if hybrid:
        for h in sorted(hybrid, key=lambda x: x["core"]):
            rows = [["Kern allein", ms(_s(h["core_s1"]), 3)]]
            for z in sorted(h["ppm"], key=float):
                rows.append([f"PPM allein, {z} MB", ms(_s(h["ppm"][z]), 3)])
            for z in sorted(h["mix"], key=float):
                rows.append([f"Mischung, {z} MB", ms(_s(h["mix"][z]), 3)])
            doc.p(
                f"Partner-Kern {h['core']} ({h.get('size', '200k')}), S1 Themenhälfte in Bit pro "
                f"Zeichen, Mischer {h['mixer_params']} Parameter, "
                f"Arena Kern {f(h['arena_core'])} B, "
                f"mit Mischer {f(h['arena_mix'])} B."
            )
            doc.table(["Variante", "S1 Thema"], rows)
    else:
        doc.p(f"{NM}.")

    doc.h(2, "Offene Messungen")
    open_items = []
    for g in (g12, gate_013(hybrid, board, core_us), gate_ternary(board)):
        for c in g["conditions"]:
            if c["state"] == "not_measured":
                open_items.append(f"Gate {g['name']}: {c['text']}")
    if not any(
        r.get("run", {}).get("topic") == "chemie" and r["run"].get("task") == "qa" for r in runs
    ):
        open_items.append("Chemie-Fragen auf dem Spark (`configs/lab/chemie.toml --device cuda`).")
    for u in unknown:
        open_items.append(f"Unbekanntes Ergebnisformat ignoriert: {u}")
    doc.ul(open_items or ["keine"])
    return doc


def _s(vals: list[float]) -> dict:
    import statistics

    return {
        "n": len(vals),
        "mean": statistics.fmean(vals) if vals else None,
        "sd": statistics.stdev(vals) if len(vals) > 1 else 0.0,
    }


def build_report(root: Path | None = None, check: bool = False) -> int:
    root = Path(root or DEFAULT_ROOT)
    doc = build_doc(root)
    md, ht = doc.markdown(), doc.html("Kern-Labor")
    paths = {root / "report.md": md, root / "report.html": ht}
    if check:
        bad = [
            p.name for p, t in paths.items() if not p.exists() or p.read_text(encoding="utf-8") != t
        ]
        if bad:
            print(f"lab report out of date: {', '.join(bad)} (run `ut lab report`)")
            return 1
        print("lab report current")
        return 0
    for p, t in paths.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8")
    print(f"written: {root / 'report.md'}, {root / 'report.html'}")
    return 0


__all__ = ["build_report", "build_doc", "HIGHER_BETTER", "json"]
