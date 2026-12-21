#!/usr/bin/env python3
"""Read-only structural inspector for Samsung Qualcomm-style DTBH v2 blocks.

Input must be the DTBH block itself, not a complete Samsung boot image.
No files are written or modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

MAGIC = b"DTBH"
FDT_MAGIC = b"\xd0\x0d\xfe\xed"
ENTRY = struct.Struct("<8I")
HEADER = struct.Struct("<4sII")


def align(value: int, page: int) -> int:
    return (value + page - 1) // page * page


def inspect(path: Path, page: int) -> dict:
    data = path.read_bytes()
    if len(data) < HEADER.size:
        raise ValueError("file is shorter than the 12-byte DTBH header")

    magic, version, count = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise ValueError(f"bad magic {magic!r}; expected {MAGIC!r}")
    if version != 2:
        raise ValueError(f"unsupported DTBH version {version}")
    if count == 0 or count > 64:
        raise ValueError(f"implausible entry count: {count}")

    table_end = HEADER.size + count * ENTRY.size
    marker_end = table_end + 4
    if marker_end > len(data):
        raise ValueError("entry table or end marker exceeds file length")

    marker = struct.unpack_from("<I", data, table_end)[0]
    if marker != 0:
        raise ValueError(f"unexpected end marker 0x{marker:08x}")

    payload_start = align(marker_end, page)
    if payload_start > len(data):
        raise ValueError("padded header exceeds file length")

    entries = []
    for index in range(count):
        chip, platform, subtype, hw_rev, hw_rev_end, offset, size, space = (
            ENTRY.unpack_from(data, HEADER.size + index * ENTRY.size)
        )
        if offset % page:
            raise ValueError(f"entry {index}: payload offset {offset} is not {page}-byte aligned")
        if size == 0 or size % page:
            raise ValueError(f"entry {index}: padded size {size} is invalid")
        if offset < payload_start or offset + size > len(data):
            raise ValueError(f"entry {index}: payload range is outside the DTBH block")
        if data[offset:offset + 4] != FDT_MAGIC:
            raise ValueError(f"entry {index}: payload does not begin with FDT magic")

        # Flattened Device Tree header stores totalsize as a big-endian u32 at byte 4.
        fdt_size = struct.unpack_from(">I", data, offset + 4)[0]
        if fdt_size < 40 or fdt_size > size:
            raise ValueError(f"entry {index}: invalid FDT totalsize {fdt_size} for padded size {size}")

        entries.append({
            "index": index,
            "chip": chip,
            "platform": f"0x{platform:08x}",
            "subtype": f"0x{subtype:08x}",
            "hw_rev": hw_rev,
            "hw_rev_end": hw_rev_end,
            "offset": offset,
            "padded_size": size,
            "fdt_totalsize": fdt_size,
            "space": f"0x{space:08x}",
            "fdt_sha256": hashlib.sha256(data[offset:offset + fdt_size]).hexdigest(),
        })

    # Validate that payload offsets are contiguous in table order, as emitted by
    # the inspected dtbtool implementation, and that the block has no truncation.
    expected_offset = payload_start
    for entry in entries:
        if entry["offset"] != expected_offset:
            raise ValueError(
                f"entry {entry['index']}: expected contiguous offset {expected_offset}, "
                f"found {entry['offset']}"
            )
        expected_offset += entry["padded_size"]

    if expected_offset != len(data):
        raise ValueError(
            f"block length mismatch: entries end at {expected_offset}, file length is {len(data)}"
        )

    return {
        "file": str(path),
        "length": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "magic": magic.decode("ascii"),
        "version": version,
        "entry_count": count,
        "page_size": page,
        "header_payload_offset": payload_start,
        "entries": entries,
        "structural_checks": "PASS",
        "note": "Structure only; not proof of bootloader acceptance or device compatibility.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtbh", type=Path, help="extracted DTBH block")
    parser.add_argument("--page-size", type=int, default=2048)
    args = parser.parse_args()
    if args.page_size <= 0 or args.page_size & (args.page_size - 1):
        parser.error("--page-size must be a positive power of two")
    if not args.dtbh.is_file():
        parser.error(f"input file not found: {args.dtbh}")
    try:
        result = inspect(args.dtbh, args.page_size)
    except (OSError, ValueError, struct.error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
