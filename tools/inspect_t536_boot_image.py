#!/usr/bin/env python3
"""Integrated read-only legacy boot image + Samsung DTBH structural inspector.

Finds DTBH magic candidates in the trailing area of a legacy Android boot
image, derives each candidate block length from its entry table, and validates
the isolated block with inspect_samsung_dtbh.py. It never modifies the input.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import struct
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load helper: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive_dtbh_length(data: bytes, offset: int, page: int) -> int:
    header = struct.Struct("<4sII")
    entry = struct.Struct("<8I")
    if offset < 0 or offset + header.size > len(data):
        raise ValueError("DTBH header exceeds image length")
    magic, version, count = header.unpack_from(data, offset)
    if magic != b"DTBH":
        raise ValueError("candidate does not start with DTBH")
    if version != 2 or count == 0 or count > 64:
        raise ValueError(f"unsupported or implausible DTBH header: version={version}, count={count}")
    table_end = offset + header.size + count * entry.size
    marker_end = table_end + 4
    if marker_end > len(data):
        raise ValueError("DTBH entry table exceeds image length")
    marker = struct.unpack_from("<I", data, table_end)[0]
    if marker != 0:
        raise ValueError("DTBH end marker is not zero")
    # DTBH entry offsets are relative to the start of the DTBH block, not
    # absolute offsets within the enclosing Android boot image.
    payload_start = ((header.size + count * entry.size + 4 + page - 1) // page) * page
    expected_offset = payload_start
    for index in range(count):
        values = entry.unpack_from(data, offset + header.size + index * entry.size)
        payload_offset, padded_size = values[5], values[6]
        if payload_offset != expected_offset:
            raise ValueError(f"DTBH entry {index} is not contiguous")
        expected_offset += padded_size
    length = expected_offset
    if offset + length > len(data):
        raise ValueError("DTBH payload extends beyond boot image")
    return length


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boot_image", type=Path)
    parser.add_argument("--page-size", type=int, default=None,
                        help="override page size; normally read from boot header")
    args = parser.parse_args()
    if not args.boot_image.is_file():
        parser.error(f"input file not found: {args.boot_image}")

    boot = load_module("android_boot_inspector", TOOLS / "inspect_android_boot_image.py")
    dtbh = load_module("samsung_dtbh_inspector", TOOLS / "inspect_samsung_dtbh.py")

    try:
        base = boot.inspect(args.boot_image)
        page = args.page_size or base["page_size"]
        if page != base["page_size"]:
            raise ValueError(
                f"page-size override {page} does not match header page size {base['page_size']}"
            )
        raw = args.boot_image.read_bytes()
        validated = []
        rejected = []
        for candidate in base["dtbh_magic_candidates"]:
            try:
                if base["dtbh_size_header_field"]:
                    if candidate != base["component_end_offset"]:
                        raise ValueError("DTBH candidate does not begin at the header-declared offset")
                block_length = derive_dtbh_length(raw, candidate, page)
                if base["dtbh_size_header_field"] and block_length != base["dtbh_size_header_field"]:
                    raise ValueError(
                        f"DTBH length {block_length} does not match header field "
                        f"{base['dtbh_size_header_field']}"
                    )
                with tempfile.TemporaryDirectory() as tmp:
                    block_path = Path(tmp) / "candidate.dtbh"
                    block_path.write_bytes(raw[candidate:candidate + block_length])
                    report = dtbh.inspect(block_path, page)
                trailer = raw[candidate + block_length:]
                validated.append({
                    "offset": candidate,
                    "length": block_length,
                    "header_declared_length": base["dtbh_size_header_field"] or None,
                    "sha256": report["sha256"],
                    "version": report["version"],
                    "entry_count": report["entry_count"],
                    "structural_checks": report["structural_checks"],
                    "entries": report["entries"],
                    "post_dtbh_trailer_bytes": len(trailer),
                    "post_dtbh_trailer_prefix_hex": trailer[:32].hex(),
                    "post_dtbh_trailer_ascii_prefix": "".join(
                        chr(byte) if 32 <= byte < 127 else "." for byte in trailer[:32]
                    ),
                })
            except (ValueError, OSError, struct.error) as exc:
                rejected.append({"offset": candidate, "reason": str(exc)})

        result = {
            "boot_image": base,
            "dtbh_validated_candidates": validated,
            "dtbh_rejected_candidates": rejected,
            "post_dtbh_trailer_bytes": base["post_dtbh_trailer_bytes"],
            "post_dtbh_trailer_offset": base["post_dtbh_trailer_offset"],
            "overall_structural_result": (
                "PASS" if validated else "NO_VALID_DTbh_CANDIDATE"
            ),
            "warning": (
                "Structural validation only. This does not verify Samsung signatures, "
                "S-BOOT parsing rules, hardware revision selection, or boot success."
            ),
        }
    except (OSError, ValueError, struct.error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0 if validated else 2


if __name__ == "__main__":
    sys.exit(main())
