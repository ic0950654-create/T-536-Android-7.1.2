#!/usr/bin/env python3
"""Cross-check four T536 DTBs against an extracted Samsung DTBH v2 block.

This is read-only. It does not extract a DTBH from boot.img, build DTBs,
create a DTBH, or generate/flash a boot image.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

EXPECTED = [
    ("exynos7870-matisse10wifi_kor_open_00.dtb", 0, 0),
    ("exynos7870-matisse10wifi_kor_open_01.dtb", 1, 1),
    ("exynos7870-matisse10wifi_kor_open_02.dtb", 2, 2),
    ("exynos7870-matisse10wifi_kor_open_03.dtb", 3, 255),
]
EXPECTED_CHIP = 7870
# Values are from the inspected public Exynos7870 DTBH helper script.
# Confirm these against the preserved AVG5 DTBH before treating as authoritative.
EXPECTED_PLATFORM = 0x50A6
EXPECTED_SUBTYPE = 0x217584DA


def load_inspector(script: Path):
    spec = importlib.util.spec_from_file_location("dtbh_inspector", script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load DTBH inspector: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_cell(dts: str, name: str):
    match = re.search(r"^\\s*" + re.escape(name) +
                      r"\\s*=\\s*<\\s*(0x[0-9a-fA-F]+|[0-9]+)\\s*>\\s*;",
                      dts, re.M)
    return int(match.group(1), 0) if match else None


def read_string(dts: str, name: str):
    match = re.search(r"^\\s*" + re.escape(name) +
                      r'\\s*=\\s*"([^"]*)"\\s*;', dts, re.M)
    return match.group(1) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtb_dir", type=Path)
    parser.add_argument("dtbh", type=Path, help="already-extracted DTBH block")
    parser.add_argument("--dtc", type=Path, required=True)
    parser.add_argument("--page-size", type=int, default=2048)
    parser.add_argument("--tools-dir", type=Path,
                        default=Path(__file__).resolve().parent)
    args = parser.parse_args()

    for p in (args.dtb_dir, args.dtc, args.dtbh):
        if not p.exists():
            parser.error(f"path does not exist: {p}")
    if not args.dtb_dir.is_dir() or not args.dtc.is_file() or not args.dtbh.is_file():
        parser.error("DTB directory, dtc executable, and DTBH input must be valid")

    inspector = load_inspector(args.tools_dir / "inspect_samsung_dtbh.py")
    try:
        report = inspector.inspect(args.dtbh, args.page_size)
    except Exception as exc:
        print(f"FAIL DTBH structural inspection: {exc}", file=sys.stderr)
        return 1

    if report["entry_count"] != len(EXPECTED):
        print(f"FAIL expected {len(EXPECTED)} DTBH entries, found {report['entry_count']}")
        return 1

    failures = []
    entries = report["entries"]
    for index, (filename, rev_start, rev_end) in enumerate(EXPECTED):
        dtb = args.dtb_dir / filename
        if not dtb.is_file():
            failures.append(f"missing DTB: {filename}")
            continue

        decoded = subprocess.run(
            [str(args.dtc), "-I", "dtb", "-O", "dts", str(dtb)],
            capture_output=True, text=True, check=False,
        )
        if decoded.returncode:
            failures.append(f"DTC cannot decode {filename}: {decoded.stderr.strip()}")
            continue

        entry = entries[index]
        dts = decoded.stdout
        raw = dtb.read_bytes()
        fdt_size = entry["fdt_totalsize"]
        checks = {
            "chip": entry["chip"] == EXPECTED_CHIP,
            "platform": int(entry["platform"], 16) == EXPECTED_PLATFORM,
            "subtype": int(entry["subtype"], 16) == EXPECTED_SUBTYPE,
            "revision start": entry["hw_rev"] == rev_start,
            "revision end": entry["hw_rev_end"] == rev_end,
            "DTS chip metadata": read_cell(dts, "model_info-chip") == EXPECTED_CHIP,
            "DTS revision start": read_cell(dts, "model_info-hw_rev") == rev_start,
            "DTS revision end": read_cell(dts, "model_info-hw_rev_end") == rev_end,
            "DTS compatible": bool(
                (read_string(dts, "compatible") or "").startswith("samsung, MATISSE10 WIFI KOR OPEN")
            ),
            "space delimiter": int(entry["space"], 16) == 0x20,
            "payload bytes": len(raw) == fdt_size and raw == args.dtbh.read_bytes()[
                entry["offset"]:entry["offset"] + fdt_size
            ],
        }
        bad = [name for name, passed in checks.items() if not passed]
        if bad:
            failures.append(f"{filename}: " + ", ".join(bad))
        else:
            print(f"PASS pair[{index}]: {filename} "
                  f"sha256={hashlib.sha256(raw).hexdigest()}")

    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1

    print(f"PASS: {len(EXPECTED)} DTBs match the DTBH entries in expected revision order.")
    print(f"DTBH sha256={report['sha256']} length={report['length']}")
    print("Caution: platform/subtype constants are reference-derived; compare them")
    print("with the preserved AVG5 DTBH. Structural match is not bootloader/runtime proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
