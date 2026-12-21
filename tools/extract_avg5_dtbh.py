#!/usr/bin/env python3
"""Safely extract the Samsung DTBH block from the exact preserved AVG5 boot.img.

The input boot image is never modified. Extraction is refused unless its
SHA-256 and the recorded DTBH offset match the pinned reference.
"""
from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

EXPECTED_BOOT_SHA256 = "d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762"
EXPECTED_DTBH_OFFSET = 16887808
MAGIC = b"DTBH"
HEADER = struct.Struct("<4sII")
ENTRY = struct.Struct("<8I")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boot_img", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--page-size", type=int, default=2048)
    args = parser.parse_args()

    if not args.boot_img.is_file():
        parser.error(f"boot image not found: {args.boot_img}")
    if args.output.exists():
        parser.error(f"refusing to overwrite existing output: {args.output}")
    page = args.page_size
    if page <= 0 or page & (page - 1):
        parser.error("--page-size must be a positive power of two")

    data = args.boot_img.read_bytes()
    actual_hash = sha256(data)
    if actual_hash != EXPECTED_BOOT_SHA256:
        print("FAIL: input boot.img SHA-256 does not match the pinned AVG5 image",
              file=sys.stderr)
        print(f"expected={EXPECTED_BOOT_SHA256}", file=sys.stderr)
        print(f"actual  ={actual_hash}", file=sys.stderr)
        return 1

    offset = EXPECTED_DTBH_OFFSET
    if offset + HEADER.size > len(data):
        print("FAIL: recorded DTBH offset is outside boot image", file=sys.stderr)
        return 1

    magic, version, count = HEADER.unpack_from(data, offset)
    if magic != MAGIC or version != 2 or count != 4:
        print(f"FAIL: unexpected DTBH header: magic={magic!r}, version={version}, count={count}",
              file=sys.stderr)
        return 1

    table_end = offset + HEADER.size + count * ENTRY.size
    marker_end = table_end + 4
    if marker_end > len(data):
        print("FAIL: DTBH table exceeds boot image", file=sys.stderr)
        return 1
    marker = struct.unpack_from("<I", data, table_end)[0]
    if marker != 0:
        print(f"FAIL: unexpected DTBH end marker 0x{marker:08x}", file=sys.stderr)
        return 1

    entries = []
    for index in range(count):
        values = ENTRY.unpack_from(data, offset + HEADER.size + index * ENTRY.size)
        chip, platform, subtype, hw_rev, hw_rev_end, payload_offset, size, space = values
        if size == 0 or size % page:
            print(f"FAIL: entry {index} has invalid padded size {size}", file=sys.stderr)
            return 1
        if payload_offset % page or payload_offset < offset + page:
            print(f"FAIL: entry {index} has invalid payload offset {payload_offset}", file=sys.stderr)
            return 1
        end = payload_offset + size
        if end > len(data):
            print(f"FAIL: entry {index} extends beyond boot image", file=sys.stderr)
            return 1
        entries.append((payload_offset, end, chip, platform, subtype,
                        hw_rev, hw_rev_end, size, space))

    start = offset
    end = max(item[1] for item in entries)
    ordered = sorted(entries, key=lambda item: item[0])
    cursor = offset + page
    for index, item in enumerate(ordered):
        if item[0] != cursor:
            print(f"FAIL: non-contiguous payload region before sorted entry {index}",
                  file=sys.stderr)
            return 1
        cursor = item[1]
    if cursor != end:
        print("FAIL: inconsistent DTBH end calculation", file=sys.stderr)
        return 1

    block = data[start:end]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(block)
    print(f"PASS extracted {len(block)} bytes")
    print(f"boot_sha256={actual_hash}")
    print(f"dtbh_offset={offset} dtbh_sha256={sha256(block)}")
    for i, item in enumerate(entries):
        _, _, chip, platform, subtype, rev, rev_end, size, space = item
        print(f"entry[{i}] chip={chip} platform=0x{platform:08x} "
              f"subtype=0x{subtype:08x} rev={rev}-{rev_end} "
              f"padded_size={size} space=0x{space:08x}")
    print("Next: run inspect_samsung_dtbh.py on this extracted block.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
