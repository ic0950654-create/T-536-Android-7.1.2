import importlib.util
import struct
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "inspect_samsung_pit.py"
spec = importlib.util.spec_from_file_location("inspect_samsung_pit", TOOL)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def make_pit():
    b = bytearray(mod.HEADER_SIZE + mod.ENTRY_SIZE)
    struct.pack_into("<II", b, 0, mod.PIT_MAGIC, 1)
    b[8:16] = b"COM_TAR2"
    b[16:24] = b"SM-T536\0"
    struct.pack_into("<H", b, 24, 1)
    off = mod.HEADER_SIZE
    struct.pack_into("<9I", b, off, 0, 2, 1, 5, 1, 512, 65536, 0, 0)
    b[off+36:off+41] = b"BOOT\0"
    b[off+68:off+77] = b"boot.img\0"
    return bytes(b)

class PitParserTests(unittest.TestCase):
    def test_parses_header_and_partition(self):
        result = mod.parse_pit(make_pit())
        self.assertEqual(result["header"]["entry_count"], 1)
        self.assertEqual(result["entries"][0]["partition_name"], "BOOT")
        self.assertEqual(result["entries"][0]["block_size_raw"], 512)
        self.assertEqual(result["entries"][0]["capacity_bytes_candidate"], 512 * 65536)

    def test_rejects_bad_magic(self):
        b = bytearray(make_pit())
        b[0:4] = b"BAD!"
        with self.assertRaises(ValueError):
            mod.parse_pit(bytes(b))

    def test_rejects_truncated_entry(self):
        with self.assertRaises(ValueError):
            mod.parse_pit(make_pit()[:-1])

    def test_rejects_unreasonable_count(self):
        b = bytearray(make_pit())
        struct.pack_into("<I", b, 4, 9999)
        with self.assertRaises(ValueError):
            mod.parse_pit(bytes(b))

if __name__ == "__main__":
    unittest.main()
