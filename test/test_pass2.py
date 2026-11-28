import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from errors import AssemblerError
from pass2 import format1_code, format2_code


class TestFormat12(unittest.TestCase):
    def test_format1(self):
        self.assertEqual(format1_code("FIX"), "C4")

    def test_format2_two_registers(self):
        self.assertEqual(format2_code("RMO", "A,S", 1), "AC04")
        self.assertEqual(format2_code("COMPR", "A,S", 1), "A004")

    def test_format2_one_register(self):
        self.assertEqual(format2_code("CLEAR", "A", 1), "B400")
        self.assertEqual(format2_code("TIXR", "T", 1), "B850")

    def test_format2_numbers(self):
        self.assertEqual(format2_code("SVC", "5", 1), "B050")
        self.assertEqual(format2_code("SHIFTL", "A,4", 1), "A403")

    def test_invalid_register(self):
        with self.assertRaises(AssemblerError) as cm:
            format2_code("CLEAR", "Q", 3)
        self.assertEqual(str(cm.exception), "Error at line 3: Invalid register 'Q'")


if __name__ == "__main__":
    unittest.main()