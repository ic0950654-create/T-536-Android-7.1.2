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



def parse_fdt_root_metadata(fdt: bytes) -> dict:
    """Read Samsung model_info properties from the root FDT node."""
    if len(fdt) < 40 or fdt[:4] != FDT_MAGIC:
        raise ValueError("invalid FDT header")
    (magic, total, off_struct, off_strings, off_mem_rsvmap, version,
     last_comp_version, boot_cpuid, size_strings, size_struct) = struct.unpack_from(">10I", fdt, 0)
    if total > len(fdt) or total < 40:
        raise ValueError("FDT totalsize is outside payload")
    if version < 16 or last_comp_version > version:
        raise ValueError("unsupported FDT version fields")
    struct_end = off_struct + size_struct
    strings_end = off_strings + size_strings
    if off_struct < 40 or struct_end > total or off_strings < 40 or strings_end > total:
        raise ValueError("FDT structure or strings block is out of bounds")
    if off_mem_rsvmap < 40 or off_mem_rsvmap + 16 > total:
        raise ValueError("FDT memory reservation map is out of bounds")

    structure = fdt[off_struct:struct_end]
    strings = fdt[off_strings:strings_end]
    cursor = 0
    depth = 0
    root_props = {}
    saw_root = False

    def padded4(n):
        return (n + 3) & ~3

    while cursor + 4 <= len(structure):
        token = struct.unpack_from(">I", structure, cursor)[0]
        cursor += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = structure.find(bytes([0]), cursor)
            if end < 0:
                raise ValueError("unterminated FDT node name")
            node_name = structure[cursor:end]
            cursor += padded4(end - cursor + 1)
            depth += 1
            if depth == 1:
                if node_name:
                    raise ValueError("FDT root node name is not empty")
                saw_root = True
        elif token == 2:  # FDT_END_NODE
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced FDT_END_NODE")
        elif token == 3:  # FDT_PROP
            if cursor + 8 > len(structure):
                raise ValueError("truncated FDT property header")
            length, nameoff = struct.unpack_from(">II", structure, cursor)
            cursor += 8
            if cursor + length > len(structure):
                raise ValueError("FDT property data exceeds structure block")
            value = structure[cursor:cursor + length]
            cursor += padded4(length)
            if nameoff >= len(strings):
                raise ValueError("FDT property name offset is invalid")
            name_end = strings.find(bytes([0]), nameoff)
            if name_end < 0:
                raise ValueError("unterminated FDT property name")
            if depth == 1:
                name = strings[nameoff:name_end].decode("ascii", errors="strict")
                root_props[name] = value
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            if depth != 0:
                raise ValueError("FDT_END reached before all nodes were closed")
            break
        else:
            raise ValueError(f"unknown FDT structure token 0x{token:08x}")

    if not saw_root:
        raise ValueError("FDT root node is missing")

    def u32(name):
        value = root_props.get(name)
        if value is None:
            return None
        if len(value) != 4:
            raise ValueError(f"root property {name} is not one 32-bit cell")
        return struct.unpack(">I", value)[0]

    def string(name):
        value = root_props.get(name)
        if value is None:
            return None
        if not value.endswith(bytes([0])):
            raise ValueError(f"root property {name} is not NUL-terminated")
        return value[:-1].decode("ascii", errors="strict")

    compatible = root_props.get("compatible")
    compatible_list = []
    if compatible is not None:
        compatible_list = [part.decode("ascii", errors="strict")
                           for part in compatible.rstrip(bytes([0])).split(bytes([0]))]

    return {
        "model_info_chip": u32("model_info-chip"),
        "model_info_platform": string("model_info-platform"),
        "model_info_subtype": string("model_info-subtype"),
        "model_info_hw_rev": u32("model_info-hw_rev"),
        "model_info_hw_rev_end": u32("model_info-hw_rev_end"),
        "compatible": compatible_list,
        "model": string("model"),
    }


def validate_entry_metadata(entry: dict, metadata: dict) -> str:
    """Cross-check DTBH entry selectors against FDT root model_info values."""
    platform_codes = {"android": 0x50A6}
    subtype_codes = {"samsung": 0x217584DA}
    expected = (
        metadata["model_info_chip"] == entry["chip"]
        and metadata["model_info_hw_rev"] == entry["hw_rev"]
        and metadata["model_info_hw_rev_end"] == entry["hw_rev_end"]
        and platform_codes.get(metadata["model_info_platform"]) == int(entry["platform"], 16)
        and subtype_codes.get(metadata["model_info_subtype"]) == int(entry["subtype"], 16)
    )
    required = (
        metadata["model_info_chip"] is not None
        and metadata["model_info_hw_rev"] is not None
        and metadata["model_info_hw_rev_end"] is not None
        and metadata["model_info_platform"] is not None
        and metadata["model_info_subtype"] is not None
    )
    if not required:
        raise ValueError("FDT root is missing one or more Samsung model_info selector properties")
    return "PASS" if expected else "FAIL"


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
        if space != 0x20:
            raise ValueError(f"entry {index}: unexpected DTBH entry space 0x{space:08x}")
        if hw_rev > hw_rev_end:
            raise ValueError(f"entry {index}: hardware revision range is reversed")
        if offset < payload_start or offset + size > len(data):
            raise ValueError(f"entry {index}: payload range is outside the DTBH block")
        if data[offset:offset + 4] != FDT_MAGIC:
            raise ValueError(f"entry {index}: payload does not begin with FDT magic")

        # Flattened Device Tree header stores totalsize as a big-endian u32 at byte 4.
        fdt_size = struct.unpack_from(">I", data, offset + 4)[0]
        if fdt_size < 40 or fdt_size > size:
            raise ValueError(f"entry {index}: invalid FDT totalsize {fdt_size} for padded size {size}")

        fdt = data[offset:offset + fdt_size]
        metadata = parse_fdt_root_metadata(fdt)
        entry = {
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
            "fdt_sha256": hashlib.sha256(fdt).hexdigest(),
            "fdt_root_metadata": metadata,
        }
        entry["selector_metadata_check"] = validate_entry_metadata(entry, metadata)
        if entry["selector_metadata_check"] != "PASS":
            raise ValueError(
                f"entry {index}: DTBH selector metadata does not match FDT root properties"
            )
        entries.append(entry)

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
