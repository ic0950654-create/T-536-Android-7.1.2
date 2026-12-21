#!/usr/bin/env python3
"""Synthetic tests for the integrated T536 boot image/DTBH inspector."""
from __future__ import annotations

import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "inspect_t536_boot_image.py"
SPEC = importlib.util.spec_from_file_location("inspect_t536_boot_image", SCRIPT)
INTEGRATED = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INTEGRATED)

PAGE = 2048


def make_dtbh():
    fdt = b"\xd0\x0d\xfe\xed" + struct.pack(">I", 40) + bytes(32)
    padded_fdt = fdt + bytes(PAGE - len(fdt))
    header = struct.pack("<4sII", b"DTBH", 2, 1)
    entry = struct.pack("<8I", 7870, 0x50A6, 0x217584DA, 0, 0,
                        PAGE, PAGE, 0x20)
    marker = struct.pack("<I", 0)
    payload_start = PAGE
    prefix = header + entry + marker
    return prefix + bytes(payload_start - len(prefix)) + padded_fdt


def make_boot_image():
    kernel = b"K" * 1000
    ramdisk = b"R" * 100
    kernel_offset = PAGE
    ramdisk_offset = kernel_offset + PAGE
    dtbh_offset = ramdisk_offset + PAGE
    dtbh = make_dtbh()
    header = struct.pack(
        "<8s10I", b"ANDROID!", len(kernel), 0x10008000,
        len(ramdisk), 0x11000000, 0, 0, 0x10000100, PAGE, len(dtbh), 0,
    )
    image = bytearray(PAGE)
    image[:len(header)] = header
    image.extend(kernel)
    image.extend(bytes(ramdisk_offset - len(image)))
    image.extend(ramdisk)
    image.extend(bytes(dtbh_offset - len(image)))
    image.extend(dtbh)
    image.extend(b"SEANDROIDENFORCE" + bytes(272))
    return bytes(image)


class IntegratedInspectorTests(unittest.TestCase):
    def test_derives_complete_dtbh_length(self):
        block = make_dtbh()
        trailer = b"SEANDROIDENFORCE" + bytes(272)
        image = bytes(PAGE) + block + trailer
        length = INTEGRATED.derive_dtbh_length(image, PAGE, PAGE)
        self.assertEqual(length, len(block))
        self.assertEqual(image[PAGE + length:], trailer)

    def test_rejects_bad_dtbh_version(self):
        block = bytearray(make_dtbh())
        struct.pack_into("<I", block, 4, 3)
        image = bytes(PAGE) + bytes(block)
        with self.assertRaisesRegex(ValueError, "unsupported or implausible"):
            INTEGRATED.derive_dtbh_length(image, PAGE, PAGE)

    def test_boot_image_tail_candidate_offset(self):
        boot = INTEGRATED.load_module(
            "boot_inspector_for_test", ROOT / "tools" / "inspect_android_boot_image.py"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "boot.img"
            path.write_bytes(make_boot_image())
            report = boot.inspect(path)
        self.assertEqual(report["dtbh_magic_candidates"], [PAGE * 3])
        self.assertEqual(report["dtbh_size_header_field"], len(make_dtbh()))
        self.assertEqual(report["post_dtbh_trailer_bytes"], 288)


if __name__ == "__main__":
    unittest.main()
