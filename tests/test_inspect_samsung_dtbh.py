#!/usr/bin/env python3
"""Synthetic unit tests for the read-only Samsung DTBH v2 inspector."""
from __future__ import annotations

import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "inspect_samsung_dtbh.py"
SPEC = importlib.util.spec_from_file_location("inspect_samsung_dtbh", MODULE_PATH)
INSPECTOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSPECTOR)

PAGE = 2048


def make_fdt(hw_rev):
    names = [
        "model_info-chip", "model_info-platform", "model_info-subtype",
        "model_info-hw_rev", "model_info-hw_rev_end", "compatible", "model",
    ]
    strings = b""
    offsets = {}
    for name in names:
        offsets[name] = len(strings)
        strings += name.encode() + bytes([0])

    def prop(name, value):
        return (
            struct.pack(">III", 3, len(value), offsets[name])
            + value + bytes((-len(value)) % 4)
        )

    structure = struct.pack(">I", 1) + bytes([0]) + bytes(3)
    structure += prop("model_info-chip", struct.pack(">I", 7870))
    structure += prop("model_info-platform", b"android" + bytes([0]))
    structure += prop("model_info-subtype", b"samsung" + bytes([0]))
    structure += prop("model_info-hw_rev", struct.pack(">I", hw_rev))
    structure += prop("model_info-hw_rev_end", struct.pack(">I", hw_rev))
    structure += prop("compatible", b"samsung, MATISSE10 WIFI KOR OPEN" + bytes([0]) + b"samsung,exynos7870" + bytes([0]))
    structure += prop("model", f"Samsung MATISSE10 WIFI KOR rev{hw_rev:02d} board based on Exynos7870".encode() + bytes([0]))
    structure += struct.pack(">II", 2, 9)

    off_mem = 40
    off_struct = 56
    off_strings = off_struct + len(structure)
    total = off_strings + len(strings)
    header = struct.pack(
        ">10I", 0xD00DFEED, total, off_struct, off_strings, off_mem,
        17, 16, 0, len(strings), len(structure),
    )
    return header + bytes(16) + structure + strings


def make_block():
    count = 2
    header_size = INSPECTOR.HEADER.size + count * INSPECTOR.ENTRY.size + 4
    payload_start = INSPECTOR.align(header_size, PAGE)
    payloads = [make_fdt(index) for index in range(count)]
    padded_payloads = [payload + bytes(PAGE - len(payload)) for payload in payloads]
    entries = []
    offset = payload_start
    for index, payload in enumerate(padded_payloads):
        entries.append((7870, 0x50A6, 0x217584DA, index, index,
                        offset, len(payload), 0x20))
        offset += len(payload)
    header = INSPECTOR.HEADER.pack(b"DTBH", 2, count)
    table = b"".join(INSPECTOR.ENTRY.pack(*entry) for entry in entries)
    marker = struct.pack("<I", 0)
    padding = bytes(payload_start - len(header) - len(table) - 4)
    return header + table + marker + padding + b"".join(padded_payloads)


class InspectorTests(unittest.TestCase):
    def inspect_bytes(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.dtbh"
            path.write_bytes(data)
            return INSPECTOR.inspect(path, PAGE)

    def test_valid_block(self):
        report = self.inspect_bytes(make_block())
        self.assertEqual(report["structural_checks"], "PASS")
        self.assertEqual(report["entry_count"], 2)
        self.assertEqual(report["entries"][1]["hw_rev"], 1)

    def test_bad_magic_rejected(self):
        data = bytearray(make_block())
        data[0:4] = b"NOPE"
        with self.assertRaisesRegex(ValueError, "bad magic"):
            self.inspect_bytes(bytes(data))

    def test_noncontiguous_payload_rejected(self):
        data = bytearray(make_block())
        second_entry_offset = INSPECTOR.HEADER.size + INSPECTOR.ENTRY.size
        values = list(INSPECTOR.ENTRY.unpack_from(data, second_entry_offset))
        values[5] += PAGE
        INSPECTOR.ENTRY.pack_into(data, second_entry_offset, *values)
        with self.assertRaisesRegex(ValueError, "outside the DTBH block|contiguous"):
            self.inspect_bytes(bytes(data))

    def test_selector_metadata_mismatch_rejected(self):
        data = bytearray(make_block())
        second_entry_offset = INSPECTOR.HEADER.size + INSPECTOR.ENTRY.size
        values = list(INSPECTOR.ENTRY.unpack_from(data, second_entry_offset))
        values[3] = 7
        values[4] = 7
        INSPECTOR.ENTRY.pack_into(data, second_entry_offset, *values)
        with self.assertRaisesRegex(ValueError, "selector metadata"):
            self.inspect_bytes(bytes(data))

    def test_unexpected_entry_space_rejected(self):
        data = bytearray(make_block())
        values = list(INSPECTOR.ENTRY.unpack_from(data, INSPECTOR.HEADER.size))
        values[7] = 0
        INSPECTOR.ENTRY.pack_into(data, INSPECTOR.HEADER.size, *values)
        with self.assertRaisesRegex(ValueError, "unexpected DTBH entry space"):
            self.inspect_bytes(bytes(data))

    def test_reversed_hardware_revision_range_rejected(self):
        data = bytearray(make_block())
        values = list(INSPECTOR.ENTRY.unpack_from(data, INSPECTOR.HEADER.size))
        values[3], values[4] = 2, 1
        INSPECTOR.ENTRY.pack_into(data, INSPECTOR.HEADER.size, *values)
        with self.assertRaisesRegex(ValueError, "range is reversed"):
            self.inspect_bytes(bytes(data))

    def test_bad_fdt_totalsize_rejected(self):
        data = bytearray(make_block())
        payload_start = INSPECTOR.align(
            INSPECTOR.HEADER.size + 2 * INSPECTOR.ENTRY.size + 4, PAGE
        )
        struct.pack_into(">I", data, payload_start + 4, PAGE + 1)
        with self.assertRaisesRegex(ValueError, "invalid FDT totalsize"):
            self.inspect_bytes(bytes(data))


if __name__ == "__main__":
    unittest.main()
