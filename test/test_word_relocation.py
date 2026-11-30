import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from errors import AssemblerError
from pass1 import pass1
from pass2 import pass2
from objwriter import object_program


class TestWordRelocation(unittest.TestCase):

    def assemble(self, source):
        program = pass1(source)
        items = pass2(program)
        return program, items, object_program(program, items)

    def test_absolute_word_has_no_modification(self):
        source = [
            "COPY START 1000",
            "      WORD 5",
            "      END",
        ]

        program, items, records = self.assemble(source)

        self.assertEqual(items[0]["code"], "000005")
        self.assertEqual(items[0]["modifications"], [])
        self.assertEqual(
            [r for r in records if r.startswith("M^")], []
        )

    def test_relocatable_word_generates_six_half_bytes(self):
        source = [
            "COPY START 1000",
            "      WORD BUFFER",
            "BUFFER RESW 1",
            "      END BUFFER",
        ]

        program, items, records = self.assemble(source)

        self.assertEqual(items[0]["code"], "001003")
        self.assertEqual(
            items[0]["modifications"],
            [(0x1000, "06")]
        )
        self.assertIn("M^001000^06", records)

    def test_forward_reference_word(self):
        source = [
            "COPY START 1000",
            "      WORD BUFFER",
            "      RESW 1",
            "BUFFER RESW 1",
            "      END BUFFER",
        ]

        program, items, records = self.assemble(source)

        self.assertEqual(items[0]["code"], "001006")
        self.assertIn("M^001000^06", records)

    def test_format_four_keeps_five_half_bytes(self):
        source = [
            "COPY START 1000",
            "      +JSUB TARGET",
            "TARGET RSUB",
            "      END TARGET",
        ]

        program, items, records = self.assemble(source)

        self.assertIn("M^001001^05", records)

    def test_negative_word_value(self):
        source = [
            "COPY START 0",
            "      WORD -1",
            "      END",
        ]

        program, items, records = self.assemble(source)

        self.assertEqual(items[0]["code"], "FFFFFF")
        self.assertEqual(
            [r for r in records if r.startswith("M^")], []
        )

    def test_word_value_out_of_range(self):
        source = [
            "COPY START 0",
            "      WORD 16777216",
            "      END COPY",
        ]

        with self.assertRaises(AssemblerError):
            self.assemble(source)

    def test_undefined_word_symbol(self):
        source = [
            "COPY START 0",
            "      WORD MISSING",
            "      END COPY",
        ]

        with self.assertRaises(AssemblerError) as context:
            self.assemble(source)

        self.assertIn("Undefined symbol", str(context.exception))


if __name__ == "__main__":
    unittest.main()