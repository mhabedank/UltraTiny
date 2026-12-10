#!/usr/bin/env python3
"""Collector for the core lab's measuring firmware (specs/011 contracts/lab-cli.md, lab-serial.md).

    cd training
    uv run python ../tools/lab_board.py --port /dev/ttyUSB0 profile
    uv run python ../tools/lab_board.py --port /dev/ttyUSB0 all --image ../build/G-200k.utlb
    uv run python ../tools/lab_board.py --host-only kernels --image ../build/G-200k.utlb  # no board

Sends one command, collects the JSON lines up to {"done": …}, compares every checksum with the same
benchmark run by `utlab-host` on the same image or model file, and writes
bench/results/lab/board/<date>-<command>[-<image>].json (format lab-board/1). A lost connection is
retried once from the start; benchmarks that never arrive are listed under `lost`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import struct
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
FORMAT = "lab-board/1"
PREFIXES = {
    "profile": ("stage", "total"),
    "split": ("split",),
    "flash": ("flash",),
    "kernels": ("matvec", "table", "float"),
    "cores": ("core",),
}
COMMANDS = ("info", "profile", "split", "kernels", "cores", "flash", "all")


def parse_lines(text: str) -> tuple[dict | None, list[dict], list[dict], dict | None]:
    """(ready line, benchmark entries, errors, done line) from raw output."""
    ready, entries, errors, done = None, [], [], None
    for raw in text.splitlines():
        raw = raw.strip()
        if not raw.startswith("{"):
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if obj.get("ready"):
            ready = obj
        elif "bench" in obj and "us_median" in obj:
            entries.append(obj)
        elif "error" in obj:
            errors.append(obj)
        elif "done" in obj:
            done = obj
    return ready, entries, errors, done


def image_info(path: Path | None) -> dict | None:
    if path is None:
        return None
    data = path.read_bytes()
    out = {
        "file": path.name,
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "kind": data[:4].decode("ascii", "replace").lower(),
    }
    if data[:4] == b"UTLB":
        _, core, _, vocab, d, layers, ff = struct.unpack_from("<HBBHHHH", data, 4)
        params = struct.unpack_from("<I", data, 20)[0]
        out.update(
            {
                "core": "?GSR"[core],
                "vocab": vocab,
                "d": d,
                "layers": layers,
                "d_ff": ff,
                "params": params,
                "size_label": size_label("?GSR"[core], vocab, params),
            }
        )
    return out


def size_label(core: str, vocab: int, params: int) -> str | None:
    """Lab size (60k/200k/600k) of a UTLB image from the shape table."""
    try:
        sys.path.insert(0, str(REPO / "training" / "src"))
        from ultratiny.lab.shapes import find_shape

        for z in ("tiny", "60k", "200k", "600k"):
            if find_shape(core, z, vocab).params == params:
                return z
    except Exception:  # noqa: BLE001 - optional enrichment only
        return None
    return None


def host_checksums(host_exe: Path, cmd: str, image: Path | None, model: Path | None) -> dict:
    args = [str(host_exe)]
    if image:
        args += ["--image", str(image)]
    if model:
        args += ["--model", str(model)]
    host_cmd = cmd if cmd != "flash" else "info"
    out = subprocess.run(args + [host_cmd], capture_output=True, text=True, check=False).stdout
    _, entries, _, _ = parse_lines(out)
    return {e["bench"]: e.get("checksum") for e in entries if e.get("checksum")}


def collect_board(port: str, cmd: str, timeout: float) -> tuple[dict | None, list, list, str]:
    from devlib import Device

    dev = Device(port, timeout=timeout)
    try:
        text = ""
        for attempt in (1, 2):
            dev.drain(0.5)
            dev.type(cmd + "\n")
            try:
                text += dev.read_until('{"done":"' + cmd + '"', timeout=timeout)
                text += dev.read_until("\n", timeout=5)
                break
            except TimeoutError as e:  # lost connection or watchdog reset: try once more
                text += str(e)
                if attempt == 2:
                    break
                time.sleep(2)
        dev.type("info\n")
        info = dev.read_until('{"done":"info"', timeout=20)
    finally:
        dev.close()
    ready, entries, errors, _ = parse_lines(text)
    if ready is None:
        ready, _, _, _ = parse_lines(info)
    return ready, entries, errors, text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("command", choices=COMMANDS)
    ap.add_argument("--port")
    ap.add_argument("--host-only", action="store_true", help="run utlab-host instead of a board")
    ap.add_argument("--image", type=Path, help="UTLB file in the model area (kernels, cores)")
    ap.add_argument(
        "--model",
        type=Path,
        default=REPO / "models" / "nodemcu.utny",
        help="UTNY file in the model area (profile, split)",
    )
    ap.add_argument("--host-exe", type=Path, default=REPO / "build" / "utlab-host")
    ap.add_argument("--out", type=Path, default=REPO / "bench" / "results" / "lab" / "board")
    ap.add_argument("--timeout", type=float, default=900.0)
    a = ap.parse_args(argv)
    uses_model = a.command in ("profile", "split") or (a.command == "all" and a.image is None)
    model = a.model if uses_model else None
    image = a.image if not uses_model else None
    if a.host_only:
        args = (
            [str(a.host_exe)]
            + (["--image", str(image)] if image else [])
            + (["--model", str(model)] if model else [])
        )
        text = subprocess.run(
            args + [a.command], capture_output=True, text=True, check=False
        ).stdout
        ready, entries, errors, _ = parse_lines(text)
        ready = {"lab": 1, "host": True}
    else:
        if not a.port:
            ap.error("--port is required unless --host-only")
        ready, entries, errors, text = collect_board(a.port, a.command, a.timeout)
    if a.command == "all":
        expected = {"profile", "split", "flash"} if model else {"kernels", "cores", "flash"}
    else:
        expected = {a.command} - {"info"}
    host = host_checksums(a.host_exe, a.command, image, model) if a.host_exe.exists() else {}
    for e in entries:
        if e.get("checksum") and e["bench"] in host:
            e["host_checksum_ok"] = e["checksum"] == host[e["bench"]]
        elif e.get("checksum"):
            e["host_checksum_ok"] = None
        if e["bench"].startswith("core/"):
            info = image_info(image) or {}
            e["core"], e["size"] = info.get("core"), info.get("size_label")
    got = {e["bench"].split("/")[0].split("@")[0] for e in entries}
    if a.host_only:
        expected.discard("flash")  # no flash on the host
    lost = sorted(c for c in expected if not got & set(PREFIXES[c]))
    tag = (image or model).stem if (image or model) else ""
    date = dt.date.today().isoformat()
    result = {
        "format": FORMAT,
        "command": a.command,
        "board": ready,
        "image": image_info(image or model),
        "entries": entries,
        "errors": errors,
        "lost": lost,
        "env": {
            "date": date,
            "host_only": a.host_only,
            "commit": subprocess.run(
                ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=REPO
            ).stdout.strip(),
        },
    }
    a.out.mkdir(parents=True, exist_ok=True)
    path = (
        a.out / f"{date}-{a.command}{'-' + tag if tag else ''}{'-host' if a.host_only else ''}.json"
    )
    path.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    bad = [e["bench"] for e in entries if e.get("host_checksum_ok") is False]
    print(
        f"{len(entries)} entries, {len(errors)} errors, lost {lost or '-'}, "
        f"checksum mismatches {bad or '-'} -> {path}"
    )
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
