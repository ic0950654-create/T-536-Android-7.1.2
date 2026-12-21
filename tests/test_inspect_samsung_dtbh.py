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


def make_block():
    # Minimal FDT-shaped payloads for parser structure tests; these are not
    # genuine compiled DTBs and must never be used for device builds.
    fdt = b"\xd0\x0d\xfe\xed" + struct.pack(">I", 40) + bytes(32)
    padded = fdt + bytes(PAGE - len(fdt))
    count = 2
    header_size = INSPECTOR.HEADER.size + count * INSPECTOR.ENTRY.size + 4
    payload_start = INSPECTOR.align(header_size, PAGE)
    entries = []
    for index in range(count):
        offset = payload_start + index * PAGE
        entries.append((7870, 0x50A6, 0x217584DA, index, index,
                        offset, PAGE, 0x20))
    header = INSPECTOR.HEADER.pack(b"DTBH", 2, count)
    table = b"".join(INSPECTOR.ENTRY.pack(*entry) for entry in entries)
    marker = struct.pack("<I", 0)
    return header + table + marker + bytes(payload_start - len(header) - len(table) - 4) + padded * count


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
