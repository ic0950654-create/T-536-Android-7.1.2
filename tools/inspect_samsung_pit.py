#!/usr/bin/env python3
"""Read-only Samsung PIT parser for the SM-T536 Android 10 project.

Parses the standard 28-byte PIT header and 132-byte partition records.
It never writes to a device, changes a PIT, or generates flash instructions.
The four geometry words are reported raw. A capacity candidate is calculated
as block_size * block_count, but is explicitly marked unverified until checked
against the exact device PIT and independent partition evidence.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

PIT_MAGIC = 0x12349876
HEADER_SIZE = 28
ENTRY_SIZE = 132
MAX_ENTRIES = 512

def c_string(data):
    return data.split(b"\0", 1)[0].decode("ascii", "replace").strip()

def parse_pit(data):
    if len(data) < HEADER_SIZE:
        raise ValueError(f"PIT is too short: {len(data)} bytes; need at least {HEADER_SIZE}")
    magic, count = struct.unpack_from("<II", data, 0)
    if magic != PIT_MAGIC:
        raise ValueError(f"Invalid PIT magic 0x{magic:08X}; expected 0x{PIT_MAGIC:08X}")
    if count < 1 or count > MAX_ENTRIES:
        raise ValueError(f"Unreasonable PIT entry count: {count}")
    required = HEADER_SIZE + count * ENTRY_SIZE
    if len(data) < required:
        raise ValueError(f"Truncated PIT: {count} entries require {required} bytes; got {len(data)}")
    header = {
        "magic": f"0x{magic:08X}",
        "entry_count": count,
        "com_tar2": c_string(data[8:16]),
        "cpu_bl_id": c_string(data[16:24]),
        "logical_unit_count": struct.unpack_from("<H", data, 24)[0],
        "reserved": struct.unpack_from("<H", data, 26)[0],
    }
    entries = []
    names = {}
    for i in range(count):
        off = HEADER_SIZE + i * ENTRY_SIZE
        words = struct.unpack_from("<9I", data, off)
        bin_type, dev_type, part_id, attr, update_attr, block_size, block_count, file_offset, file_size = words
        name = c_string(data[off + 36:off + 68])
        flash_file = c_string(data[off + 68:off + 100])
        fota_file = c_string(data[off + 100:off + 132])
        warnings = []
        if not name:
            warnings.append("empty_partition_name")
        if name:
            names[name] = names.get(name, 0) + 1
        if block_size == 0 or block_count == 0:
            warnings.append("zero_block_size_or_count")
        capacity_candidate = block_size * block_count if block_size and block_count else None
        entries.append({
            "index": i,
            "binary_type_raw": bin_type,
            "device_type_raw": dev_type,
            "partition_id_raw": part_id,
            "attributes_raw": attr,
            "update_attributes_raw": update_attr,
            "block_size_raw": block_size,
            "block_count_raw": block_count,
            "file_offset_raw": file_offset,
            "file_size_raw": file_size,
            "capacity_bytes_candidate": capacity_candidate,
            "partition_name": name,
            "flash_filename": flash_file,
            "fota_filename": fota_file,
            "warnings": warnings,
        })
    duplicates = sorted(name for name, n in names.items() if n > 1)
    return {
        "format": "Samsung PIT (standard 28-byte header / 132-byte entries)",
        "header": header,
        "entries": entries,
        "trailing_bytes": len(data) - required,
        "duplicate_partition_names": duplicates,
        "interpretation_warning": (
            "Raw geometry fields are preserved. capacity_bytes_candidate is only "
            "block_size_raw * block_count_raw; do not treat it as verified partition "
            "capacity or offset until checked against the exact SM-T536 PIT and "
            "independent stock-image/partition evidence."
        ),
    }

def main():
    ap = argparse.ArgumentParser(description="Read-only Samsung PIT metadata parser")
    ap.add_argument("pit_file", help="Samsung .pit binary")
    ap.add_argument("--output", help="Write JSON report to this path (optional)")
    args = ap.parse_args()
    path = Path(args.pit_file)
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2
    data = path.read_bytes()
    report = {
        "tool": "T536-A10DS PIT Inspector",
        "version": "0.1.0",
        "input_file": path.name,
        "file_size_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    try:
        report["pit"] = parse_pit(data)
    except ValueError as exc:
        report["error"] = str(exc)
        result = json.dumps(report, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(result + "\n", encoding="utf-8")
        else:
            print(result)
        return 1
    result = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(result + "\n", encoding="utf-8")
    else:
        print(result)
    return 0

if __name__ == "__main__":
    sys.exit(main())
