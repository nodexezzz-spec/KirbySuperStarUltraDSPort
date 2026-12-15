import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "nds_inspect", Path(__file__).with_name("nds_inspect.py"))
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)

class NdsInspectorTests(unittest.TestCase):
    def make_rom(self, invalid=False):
        data = bytearray(0x4000)
        data[0:12] = b"TEST GAME\0\0\0"
        data[0x0C:0x10] = b"ABCD"
        data[0x10:0x12] = b"01"
        struct.pack_into("<III", data, 0x20, 0x200, 0x200, 0x02000000)
        struct.pack_into("<I", data, 0x2C, 0x100)
        struct.pack_into("<II", data, 0x30, 0x400, 0x400)
        struct.pack_into("<I", data, 0x3C, 0x100 if not invalid else 0x50000)
        return data

    def test_reads_header_and_valid_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            rom = Path(tmp) / "sample.nds"
            rom.write_bytes(self.make_rom())
            result = module.inspect(rom)
            self.assertEqual(result["title"], "TEST GAME")
            self.assertEqual(result["game_code"], "ABCD")
            self.assertTrue(result["arm9"]["range_valid"])
            self.assertTrue(result["arm7"]["range_valid"])

    def test_rejects_section_outside_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            rom = Path(tmp) / "bad.nds"
            rom.write_bytes(self.make_rom(invalid=True))
            with self.assertRaises(ValueError):
                module.inspect(rom)

if __name__ == "__main__":
    unittest.main()
