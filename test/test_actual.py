import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from errors import AssemblerError
from main import assemble, read_source


#Assembles a file in the test folder and returns the object program lines

def assemble_file(*parts):
    return assemble(read_source(os.path.join(HERE, *parts)))


class TestActualPrograms(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(assemble_file("sample.asm"),
                         ["HCOPY  001000000009", "T001000060100050F2000", "E001000"])

    def test_basic(self):
        self.assertEqual(assemble_file("actual", "basic.asm"), [
            "HPROG  00010000001A",
            "T000100140100056920110F200B0320033F2FF148454C4C4F",
            "T00011703000005",
            "E000100"])

    def test_formats(self):
        self.assertEqual(assemble_file("actual", "formats.asm"), [
            "HDEMO  00000000001E",
            "T00000017B410B400C4AC044B10001457A0093E200A4F00004F0000",
            "T00001B03000000",
            "M00000805",
            "E000000"])

    def test_literals(self):
        self.assertEqual(assemble_file("actual", "literals.asm"), [
            "HLITS  000000001010",
            "T0000000D0320076910100D074000454F46",
            "T00100D03000001",
            "M00000405",
            "E000000"])

    def test_error_program(self):
        with self.assertRaises(AssemblerError) as cm:
            assemble_file("actual", "error.asm")
        self.assertEqual(str(cm.exception), "Error at line 3: Undefined symbol 'MISSING'")


if __name__ == "__main__":
    unittest.main()