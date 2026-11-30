import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from errors import AssemblerError
from main import read_source
from pass1 import pass1
from pass2 import format1_code, format2_code, format34_code, pass2

SAMPLE = os.path.join(HERE, "sample.asm")


#Runs Pass 1 on a program body and returns the program

def assemble1(*body):
    return pass1(["T START 0"] + list(body) + ["        END"])


#Returns the object code of statement number n

def code34(body, n, base=None):
    p = assemble1(*body)
    return format34_code(p["records"][n], p, base)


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

        self.assertEqual(
            str(cm.exception),
            "Error at line 3: Invalid register 'Q'"
        )


class TestFormat34(unittest.TestCase):

    def test_sample_program(self):
        p = pass1(read_source(SAMPLE))
        r = p["records"]

        self.assertEqual(format34_code(r[1], p, None), ("010005", False))
        self.assertEqual(format34_code(r[2], p, None), ("0F2000", False))

    def test_immediate_symbol(self):
        self.assertEqual(
            code34(["        LDA     #FOO", "FOO WORD 1"], 1)[0],
            "012000"
        )

    def test_extended_with_symbol(self):
        body = ["        +JSUB   FOO", "FOO RSUB"]

        self.assertEqual(code34(body, 1), ("4B100004", True))
        self.assertEqual(code34(body, 2), ("4F0000", False))

    def test_extended_immediate_number(self):
        self.assertEqual(
            code34(["        +LDA    #5"], 1),
            ("01100005", False)
        )

    def test_indexed(self):
        self.assertEqual(
            code34(["        STCH    BUF,X", "BUF RESB 1"], 1)[0],
            "57A000"
        )

    def test_indirect(self):
        self.assertEqual(
            code34(["        J       @PTR", "PTR WORD 0"], 1)[0],
            "3E2000"
        )

    def test_pc_relative_backwards(self):
        self.assertEqual(
            code34(["BACK WORD 1", "        LDA     BACK"], 2)[0],
            "032FFA"
        )

    def test_base_relative(self):
        body = ["FIRST LDA TAIL", "BUF RESB 4096", "TAIL WORD 1"]

        self.assertEqual(
            code34(body, 1, 0x1003),
            ("034000", False)
        )

    def test_out_of_range_without_base(self):
        with self.assertRaises(AssemblerError) as cm:
            code34(
                ["FIRST LDA TAIL", "BUF RESB 4096", "TAIL WORD 1"],
                1
            )

        self.assertEqual(
            str(cm.exception),
            "Error at line 2: Address out of range for PC and base relative addressing"
        )

    def test_undefined_symbol(self):
        with self.assertRaises(AssemblerError) as cm:
            code34(["        LDA     NOPE"], 1)

        self.assertEqual(
            str(cm.exception),
            "Error at line 2: Undefined symbol 'NOPE'"
        )

    def test_immediate_too_large(self):
        with self.assertRaises(AssemblerError) as cm:
            code34(["        LDA     #5000"], 1)

        self.assertEqual(
            str(cm.exception),
            "Error at line 2: Value is out of range for this instruction format"
        )


#Runs both passes on a program body and returns the Pass 2 items

def run(*body):
    return pass2(assemble1(*body))


def codes(*body):
    return [i["code"] for i in run(*body)]


class TestPass2(unittest.TestCase):

    def test_sample_program(self):
        items = pass2(pass1(read_source(SAMPLE)))

        self.assertEqual(
            [i["code"] for i in items if i["code"]],
            ["010005", "0F2000"]
        )

        self.assertTrue(items[-1]["reserve"])

    def test_byte_and_word(self):
        self.assertEqual(
            codes(
                "A BYTE C'EOF'",
                "B BYTE X'f1'",
                "C WORD 5",
                "D WORD -1"
            ),
            ["454F46", "F1", "000005", "FFFFFF"]
        )

    def test_invalid_word(self):
        with self.assertRaises(AssemblerError) as cm:
            run("A WORD ABC")

        self.assertEqual(
            str(cm.exception),
            "Error at line 2: Undefined symbol 'ABC'"
        )

    def test_literal_pool(self):
        self.assertEqual(
            codes("        LDA     =C'AB'"),
            ["032000", "4142"]
        )

    def test_reserve_has_no_code(self):
        items = run("A RESW 2", "B RESB 3")

        self.assertEqual(
            [(i["code"], i["reserve"]) for i in items],
            [("", True), ("", True)]
        )

    def test_base_directive(self):
        self.assertEqual(
            codes(
                "        +LDB    #TAIL",
                "        BASE    TAIL",
                "FIRST LDA TAIL",
                "BUF RESB 4096",
                "TAIL WORD 1"
            ),
            ["69101007", "034000", "", "000001"]
        )

    def test_nobase_removes_base(self):
        with self.assertRaises(AssemblerError) as cm:
            run(
                "        +LDB    #TAIL",
                "        BASE    TAIL",
                "        NOBASE",
                "FIRST LDA TAIL",
                "BUF RESB 4096",
                "TAIL WORD 1"
            )

        self.assertEqual(
            str(cm.exception),
            "Error at line 5: Address out of range for PC and base relative addressing"
        )


if __name__ == "__main__":
    unittest.main()