import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "extract_samsung_pit_from_archive.py"
spec = importlib.util.spec_from_file_location("extract_samsung_pit_from_archive", TOOL)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

PIT = mod.DEFAULT_PIT_NAME

class PitArchiveExtractionTests(unittest.TestCase):
    def test_extracts_only_named_pit(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "firmware.zip"
            output = Path(td) / "out" / PIT
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("AP/large-firmware.tar.md5", b"not extracted")
                z.writestr("firmware/" + PIT, b"synthetic-pit")
            result = mod.extract_pit(archive, output)
            self.assertEqual(output.read_bytes(), b"synthetic-pit")
            self.assertEqual(result["member"], "firmware/" + PIT)

    def test_rejects_missing_pit(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "firmware.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("AP.tar.md5", b"payload")
            with self.assertRaises(ValueError):
                mod.extract_pit(archive, Path(td) / PIT)

    def test_rejects_duplicate_pit_names(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "firmware.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("one/" + PIT, b"one")
                z.writestr("two/" + PIT, b"two")
            with self.assertRaises(ValueError):
                mod.extract_pit(archive, Path(td) / PIT)

    def test_rejects_oversized_pit(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "firmware.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr(PIT, b"x" * (mod.MAX_PIT_BYTES + 1))
            with self.assertRaises(ValueError):
                mod.extract_pit(archive, Path(td) / PIT)

if __name__ == "__main__":
    unittest.main()
