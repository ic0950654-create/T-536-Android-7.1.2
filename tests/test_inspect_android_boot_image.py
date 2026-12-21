#!/usr/bin/env python3
"""Synthetic tests for the read-only legacy Android boot image inspector."""
from __future__ import annotations

import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "inspect_android_boot_image.py"
SPEC = importlib.util.spec_from_file_location("inspect_android_boot_image", MODULE_PATH)
INSPECTOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSPECTOR)

PAGE = 2048


def make_image():
    kernel = b"K" * 3000
    ramdisk = b"R" * 1000
    kernel_offset = PAGE
    ramdisk_offset = kernel_offset + INSPECTOR.align(len(kernel), PAGE)
    component_end = ramdisk_offset + INSPECTOR.align(len(ramdisk), PAGE)
    header = INSPECTOR.HEADER_PREFIX.pack(
        b"ANDROID!", len(kernel), 0x10008000,
        len(ramdisk), 0x11000000,
        0, 0, 0x10000100, PAGE, 0, 0,
    )
    image = bytearray(PAGE)
    image[:len(header)] = header
    image.extend(kernel)
    image.extend(bytes(ramdisk_offset - len(image)))
    image.extend(ramdisk)
    image.extend(bytes(component_end - len(image)))
    image.extend(b"DTBH" + bytes(128))
    return bytes(image)


class BootImageInspectorTests(unittest.TestCase):
    def inspect_bytes(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "boot.img"
            path.write_bytes(data)
            return INSPECTOR.inspect(path)

    def test_legacy_component_offsets_and_dtbh_candidate(self):
        report = self.inspect_bytes(make_image())
        self.assertEqual(report["checks"], "PASS")
        self.assertEqual(report["kernel"]["offset"], PAGE)
        self.assertEqual(report["ramdisk"]["offset"], PAGE + 4096)
        self.assertEqual(report["dtbh_magic_candidates"], [PAGE + 4096 + 2048])

    def test_bad_magic_rejected(self):
        data = bytearray(make_image())
        data[0:8] = b"NOTBOOT!"
        with self.assertRaisesRegex(ValueError, "bad Android boot magic"):
            self.inspect_bytes(bytes(data))

    def test_invalid_page_size_rejected(self):
        data = bytearray(make_image())
        struct.pack_into("<I", data, 36, 3000)
        with self.assertRaisesRegex(ValueError, "implausible page size"):
            self.inspect_bytes(bytes(data))

    def test_truncated_kernel_rejected(self):
        data = bytearray(make_image()[:PAGE + 10])
        with self.assertRaisesRegex(ValueError, "kernel range exceeds"):
            self.inspect_bytes(bytes(data))


if __name__ == "__main__":
    unittest.main()
