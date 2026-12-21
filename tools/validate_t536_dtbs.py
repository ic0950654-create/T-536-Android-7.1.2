#!/usr/bin/env python3
"""Read-only validator for the four SM-T536 Korean-open DTB candidates.

Requires the pinned kernel's host-built dtc executable. This script never
modifies DTBs and does not create a DTBH or boot image.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

EXPECTED = {
    "exynos7870-matisse10wifi_kor_open_00.dtb": (0, 0),
    "exynos7870-matisse10wifi_kor_open_01.dtb": (1, 1),
    "exynos7870-matisse10wifi_kor_open_02.dtb": (2, 2),
    "exynos7870-matisse10wifi_kor_open_03.dtb": (3, 255),
}


def property_string(dts: str, key: str) -> str | None:
    match = re.search(r"^\\s*" + re.escape(key) +
                      r'\\s*=\\s*"([^"]*)"\\s*;', dts, re.M)
    return match.group(1) if match else None


def property_cell(dts: str, key: str) -> int | None:
    match = re.search(r"^\\s*" + re.escape(key) +
                      r"\\s*=\\s*<\\s*(0x[0-9a-fA-F]+|[0-9]+)\\s*>\\s*;",
                      dts, re.M)
    return int(match.group(1), 0) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtb_dir", type=Path, help="directory containing the four DTB files")
    parser.add_argument("--dtc", type=Path, required=True, help="pinned kernel host dtc executable")
    args = parser.parse_args()

    if not args.dtc.is_file():
        parser.error(f"dtc executable not found: {args.dtc}")
    if not args.dtb_dir.is_dir():
        parser.error(f"DTB directory not found: {args.dtb_dir}")

    failed = False
    for filename, (rev_start, rev_end) in EXPECTED.items():
        dtb = args.dtb_dir / filename
        if not dtb.is_file():
            print(f"FAIL missing: {filename}")
            failed = True
            continue
        if dtb.stat().st_size < 40:
            print(f"FAIL too small: {filename} ({dtb.stat().st_size} bytes)")
            failed = True
            continue

        result = subprocess.run(
            [str(args.dtc), "-I", "dtb", "-O", "dts", str(dtb)],
            check=False, capture_output=True, text=True,
        )
        if result.returncode:
            print(f"FAIL DTC decode: {filename}: {result.stderr.strip()}")
            failed = True
            continue

        dts = result.stdout
        chip = property_cell(dts, "model_info-chip")
        start = property_cell(dts, "model_info-hw_rev")
        end = property_cell(dts, "model_info-hw_rev_end")
        platform = property_string(dts, "model_info-platform")
        subtype = property_string(dts, "model_info-subtype")
        compatible = property_string(dts, "compatible")

        checks = {
            "chip=7870": chip == 7870,
            f"hw_rev={rev_start}": start == rev_start,
            f"hw_rev_end={rev_end}": end == rev_end,
            'platform="android"': platform == "android",
            'subtype="samsung"': subtype == "samsung",
            "T536 Korean-open compatible": bool(
                compatible and "MATISSE10 WIFI KOR OPEN" in compatible
            ),
        }
        bad = [name for name, ok in checks.items() if not ok]
        digest = hashlib.sha256(dtb.read_bytes()).hexdigest()
        status = "FAIL " + ", ".join(bad) if bad else "PASS"
        print(f"{status}: {filename} size={dtb.stat().st_size} sha256={digest}")
        if bad:
            failed = True

    print("NOTE: PASS checks DTB metadata only; it does not prove hardware operation,")
    print("      DTBH compatibility, boot-image packaging, or Android 10 readiness.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
