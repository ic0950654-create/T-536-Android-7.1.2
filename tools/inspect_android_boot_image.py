#!/usr/bin/env python3
"""Read-only inspector for legacy Android boot images (header v0 field prefix).

It reads the common legacy header fields, computes page-aligned component
ranges, and reports DTBH magic candidates in the trailing region. It does
not unpack/modify images, infer bootloader support, or create boot images.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

MAGIC = b"ANDROID!"
HEADER_PREFIX = struct.Struct("<8s10I")
DTBH_MAGIC = b"DTBH"


def align(value: int, page: int) -> int:
    return (value + page - 1) // page * page


def find_all(data: bytes, needle: bytes, start: int):
    offsets = []
    cursor = start
    while True:
        found = data.find(needle, cursor)
        if found < 0:
            return offsets
        offsets.append(found)
        cursor = found + 1


def inspect(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < HEADER_PREFIX.size:
        raise ValueError("file is shorter than the 40-byte legacy header prefix")

    (magic, kernel_size, kernel_addr, ramdisk_size, ramdisk_addr,
     second_size, second_addr, tags_addr, page_size, dt_size, unused) = HEADER_PREFIX.unpack_from(data)

    if magic != MAGIC:
        raise ValueError(f"bad Android boot magic {magic!r}")
    if page_size < 512 or page_size > 65536 or page_size & (page_size - 1):
        raise ValueError(f"implausible page size: {page_size}")
    if kernel_size == 0 or ramdisk_size == 0:
        raise ValueError("legacy boot image requires non-empty kernel and ramdisk")

    kernel_offset = page_size
    ramdisk_offset = kernel_offset + align(kernel_size, page_size)
    second_offset = ramdisk_offset + align(ramdisk_size, page_size)
    component_end = second_offset + align(second_size, page_size) if second_size else second_offset

    if kernel_offset + kernel_size > len(data):
        raise ValueError("kernel range exceeds file length")
    if ramdisk_offset + ramdisk_size > len(data):
        raise ValueError("ramdisk range exceeds file length")
    if component_end > len(data):
        raise ValueError("component ranges exceed file length")
    if dt_size and component_end + dt_size > len(data):
        raise ValueError("DTBH size field extends beyond file length")

    tail = data[component_end:]
    candidates = [component_end + x for x in find_all(tail, DTBH_MAGIC, 0)]

    return {
        "file": str(path),
        "length": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "header_magic": magic.decode("ascii"),
        "legacy_header_prefix_bytes": HEADER_PREFIX.size,
        "page_size": page_size,
        "dtbh_size_header_field": dt_size,
        "unused_header_field": unused,
        "kernel": {
            "offset": kernel_offset, "size": kernel_size,
            "load_address": f"0x{kernel_addr:08x}",
            "padded_end": ramdisk_offset,
        },
        "ramdisk": {
            "offset": ramdisk_offset, "size": ramdisk_size,
            "load_address": f"0x{ramdisk_addr:08x}",
            "padded_end": second_offset,
        },
        "second": {
            "offset": second_offset if second_size else None,
            "size": second_size,
            "load_address": f"0x{second_addr:08x}" if second_size else None,
            "padded_end": component_end,
        },
        "tags_address": f"0x{tags_addr:08x}",
        "component_end_offset": component_end,
        "dtbh_header_offset": component_end if dt_size else None,
        "dtbh_header_size": dt_size,
        "post_dtbh_trailer_offset": component_end + dt_size if dt_size else None,
        "post_dtbh_trailer_bytes": len(data) - component_end - dt_size if dt_size else None,
        "trailing_bytes_after_components": len(data) - component_end,
        "dtbh_magic_candidates": candidates,
        "checks": "PASS",
        "warning": (
            "DTBH magic is only a candidate marker. This tool does not validate "
            "DTBH contents, Samsung signatures, bootloader acceptance, or device compatibility."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boot_image", type=Path)
    args = parser.parse_args()
    if not args.boot_image.is_file():
        parser.error(f"input file not found: {args.boot_image}")
    try:
        report = inspect(args.boot_image)
    except (OSError, ValueError, struct.error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
