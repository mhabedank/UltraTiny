#!/usr/bin/env python3
"""Question cases on the board (specs/009-fragen-verstehen T020, SC-007, SC-009).

Types every golden question case (`ut questions cases`) with a short delay per character, as a
student would, compares the printed answer byte for byte with the Python console reference, and
reads the lexicon time of each question from `/verstehen` (target <= 20 ms) and the first-character
time from `/info` (target <= 2 s).

    uv run python ../tools/device_questions.py --port /dev/cu.usbserial-0001 \
        --cases ../models/chemie-009_qcases.tsv
    uv run python ../tools/device_questions.py --cases ../models/chemie-009_qcases.tsv \
        --exec "../build/utiny-host --model ../models/chemie-009.utny \
                --facts ../models/chemie.utki --console"

Exit 0 when every case is identical and the time limits hold.
"""

from __future__ import annotations

import argparse
import csv
import re
import shlex
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from devlib import PROMPT, Device, ExecLink  # noqa: E402

LEX_US = re.compile(r"Lexikon-Zeit: (\d+) us")


def read_cases(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--port")
    src.add_argument("--exec", dest="exec_cmd", help="host console (utiny-host ... --console)")
    ap.add_argument("--cases", required=True)
    ap.add_argument("--char-delay", type=float, default=0.12, help="seconds per typed character")
    ap.add_argument("--max-lex-ms", type=float, default=20.0)
    ap.add_argument("--max-first-ms", type=float, default=2000.0)
    ap.add_argument("--timeout", type=float, default=60.0)
    a = ap.parse_args()
    cases = read_cases(Path(a.cases))
    if a.exec_cmd:
        dev = Device(link=ExecLink(shlex.split(a.exec_cmd)), timeout=a.timeout)
        dev.read_until(PROMPT)
        delay = 0.0
    else:
        dev = Device(a.port, timeout=a.timeout)
        dev.reset()
        delay = a.char_delay
    info = dev.info()
    print(f"board: Wissen: {info.get('facts', '?')}")
    for line in info["raw"].split("\r\n"):
        if line.startswith(("Lexikon", "Klassifikator")):
            print(f"board: {line.strip()}")
    fails, lex_ms, first_ms = 0, [], []
    for i, c in enumerate(cases, 1):
        got = dev.ask(c["question"], char_delay=delay)
        if got != c["printed"]:
            fails += 1
            print(f"case {i}: {c['question']!r}\n  got  {got!r}\n  want {c['printed']!r}")
        m = LEX_US.search(dev.command("/verstehen"))
        if m:
            lex_ms.append(int(m.group(1)) / 1000.0)
        fc = dev.info().get("first_char_ms")
        if fc is not None and c.get("decision") != "unsure":
            first_ms.append(fc)
    dev.close()

    def stat(xs):
        return (statistics.median(xs), max(xs)) if xs else (float("nan"), float("nan"))

    lm, lx = stat(lex_ms)
    fm, fx = stat(first_ms)
    print(f"questions: {len(cases)} cases, {fails} different; lexicon ms median {lm:.2f}, "
          f"max {lx:.2f} (target <= {a.max_lex_ms:g}); first character ms median {fm:.0f}, "
          f"max {fx:.0f} (target <= {a.max_first_ms:g})")  # fmt: skip
    ok = fails == 0 and lex_ms and lx <= a.max_lex_ms and (not first_ms or fx <= a.max_first_ms)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
