import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from errors import AssemblerError
from main import assemble, read_source, output_path


#Assembles a file in the test folder and returns the object program lines

def assemble_file(*parts):
    return assemble(read_source(os.path.join(HERE, *parts)))


class TestActualPrograms(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(assemble_file("sample.asm"),
                         ["H^COPY  ^001000^000009", "T^001000^06^010005^0F2000", "E^001000"])

    def test_basic(self):
        self.assertEqual(assemble_file("basic.asm"), [
            "H^PROG  ^000100^00001A",
            "T^000100^14^010005^692011^0F200B^032003^3F2FF1^48454C4C4F",
            "T^000117^03^000005",
            "E^000100"])

    def test_formats(self):
        self.assertEqual(assemble_file("actual", "formats.asm"), [
            "H^DEMO  ^000000^00001E",
            "T^000000^17^B410^B400^C4^AC04^4B100014^57A009^3E200A^4F0000^4F0000",
            "T^00001B^03^000000",
            "M^000008^05",
            "E^000000"])

    def test_literals(self):
        self.assertEqual(assemble_file("actual", "literals.asm"), [
            "H^LITS  ^000000^001010",
            "T^000000^0D^032007^6910100D^074000^454F46",
            "T^00100D^03^000001",
            "M^000004^05",
            "E^000000"])

    def test_error_program(self):
        with self.assertRaises(AssemblerError) as cm:
            assemble_file("actual", "error.asm")
        self.assertEqual(str(cm.exception), "Error at line 3: Undefined symbol 'MISSING'")

    def test_example(self):
        self.assertEqual(assemble_file("actual", "example.asm"), [
            "H^MAIN  ^004000^00103D",
            "T^004000^1E^69105033^B410^750006^53A018^57A01B^B850^3B2FF5^4B105036^034006^0F4000",
            "T^00401E^0C^534009^3E200C^414243444546",
            "T^005036^07^4F0000^454F46^05",
            "M^004001^05",
            "M^004015^05",
            "E^004000"])

    def test_guide_demo(self):
        self.assertEqual(assemble_file("demo.asm"), [
            "H^DEMO  ^000000^000013",
            "T^000000^0D^C8^A003^010005^0F2004^4B100010",
            "T^000010^03^4F0000",
            "M^00000A^05",
            "E^000000"])

class TestOutputPath(unittest.TestCase):
    def test_output_path(self):
        self.assertEqual(output_path("test/actual/basic.asm"), "test/actual/basic.obj")
        self.assertEqual(output_path("prog.asm"), "prog.obj")
        self.assertEqual(output_path("noext"), "noext.obj")


if __name__ == "__main__":
    unittest.main()