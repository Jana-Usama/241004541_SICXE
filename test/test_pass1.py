import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from errors import AssemblerError
from main import read_source
from pass1 import pass1

SAMPLE = os.path.join(HERE, "sample.asm")


#Runs pass1 on lines that must fail and returns the error text

def error_text(lines):
    try:
        pass1(lines)
    except AssemblerError as e:
        return str(e)
    return None


class TestStart(unittest.TestCase):
    def test_start_sets_name_and_address(self):
        p = pass1(["COPY START 1000", "        END"])
        self.assertEqual((p["name"], p["start"]), ("COPY", 0x1000))

    def test_no_start_begins_at_zero(self):
        p = pass1(["        LDA     #5", "        END"])
        self.assertEqual((p["name"], p["start"], p["length"]), ("", 0, 3))

    def test_start_without_operand(self):
        p = pass1(["PROG    START", "        END"])
        self.assertEqual((p["name"], p["start"]), ("PROG", 0))

    def test_comment_keeps_line_number(self):
        p = pass1([". comment", "COPY START 1000", "        END"])
        self.assertEqual((p["records"][0]["line"], p["records"][0]["loc"]), (2, 0x1000))

    def test_invalid_hex_start(self):
        self.assertEqual(error_text(["COPY START ZZ"]),
                         "Error at line 1: Invalid hexadecimal number 'ZZ'")

    def test_start_not_first(self):
        self.assertEqual(error_text(["        LDA     #5", "COPY START 1000"]),
                         "Error at line 2: START must be the first statement")

    def test_empty_source(self):
        self.assertEqual(error_text(["", ". only a comment"]),
                         "Error: Source file has no statements")


class TestLengths(unittest.TestCase):
    def test_sample_program_addresses(self):
        p = pass1(read_source(SAMPLE))
        self.assertEqual([r["loc"] for r in p["records"]],
                         [0x1000, 0x1000, 0x1003, 0x1006, 0x1009])

    def test_instruction_formats(self):
        p = pass1(["T START 0", "A FIX", "B CLEAR A", "C LDA #1",
                   "D +JSUB X", "E RSUB", "        END"])
        self.assertEqual([r["loc"] for r in p["records"]],
                         [0x0, 0x0, 0x1, 0x3, 0x6, 0xa, 0xd])
        self.assertEqual(p["length"], 0xd)

    def test_directives(self):
        p = pass1(["T START 0", "A WORD 5", "B RESW 4", "C RESB 10",
                   "D BYTE C'EOF'", "E BYTE X'F1A2'", "        END"])
        self.assertEqual([r["loc"] for r in p["records"]],
                         [0x0, 0x0, 0x3, 0xf, 0x19, 0x1c, 0x1e])
        self.assertEqual(p["length"], 0x1e)

    def test_invalid_opcode(self):
        self.assertEqual(error_text(["T START 0", "        FOO     5", "        END"]),
                         "Error at line 2: Invalid operation code 'FOO'")

    def test_odd_hex_constant(self):
        self.assertEqual(error_text(["T START 0", "A BYTE X'F1A'", "        END"]),
                         "Error at line 2: Hex constant must have an even number of digits")

    def test_bad_resw_number(self):
        self.assertEqual(error_text(["T START 0", "A RESW ZZ", "        END"]),
                         "Error at line 2: Invalid number 'ZZ'")

    def test_word_missing_operand(self):
        self.assertEqual(error_text(["T START 0", "A WORD", "        END"]),
                         "Error at line 2: Missing operand")


class TestSymbols(unittest.TestCase):
    def test_sample_symbols(self):
        p = pass1(read_source(SAMPLE))
        self.assertEqual(p["symtab"], {"FIRST": 0x1000, "RESULT": 0x1006})

    def test_labels_on_directives(self):
        p = pass1(["T START 100", "BUF RESW 2", "NEXT WORD 1", "        END"])
        self.assertEqual(p["symtab"], {"BUF": 0x100, "NEXT": 0x106})

    def test_start_name_not_in_table(self):
        p = pass1(["COPY START 1000", "        END"])
        self.assertEqual(p["symtab"], {})

    def test_duplicate_label(self):
        self.assertEqual(error_text(["T START 0", "A WORD 1", "A WORD 2", "        END"]),
                         "Error at line 3: Duplicate label 'A'")

    def test_duplicate_label_case(self):
        self.assertEqual(error_text(["T START 0", "Loop WORD 1", "LOOP WORD 2", "        END"]),
                         "Error at line 3: Duplicate label 'LOOP'")

    def test_invalid_label(self):
        self.assertEqual(error_text(["T START 0", "1ABC WORD 1", "        END"]),
                         "Error at line 2: Invalid label '1ABC'")


class TestLiterals(unittest.TestCase):
    def test_repeated_literal_once(self):
        p = pass1(["T START 0", "        LDA     =C'EOF'", "        LDA     =C'EOF'",
                   "        LDA     =X'05'", "        END"])
        self.assertEqual({k: (v["address"], v["length"]) for k, v in p["littab"].items()},
                         {"=C'EOF'": (0x9, 3), "=X'05'": (0xc, 1)})
        self.assertEqual(p["locctr"], 0xd)

    def test_ltorg(self):
        p = pass1(["T START 0", "        LDA     =C'AB'", "        LTORG",
                   "        LDA     =C'AB'", "        LDA     =C'CD'", "        END"])
        self.assertEqual({k: v["address"] for k, v in p["littab"].items()},
                         {"=C'AB'": 0x3, "=C'CD'": 0xb})
        self.assertEqual(p["locctr"], 0xd)

    def test_literal_records(self):
        p = pass1(["T START 0", "        LDA     =C'AB'", "        END"])
        self.assertEqual([(r["label"], r["opcode"], r["loc"]) for r in p["records"]],
                         [("T", "START", 0x0), ("", "LDA", 0x0),
                          ("", "END", 0x3), ("*", "=C'AB'", 0x3)])

    def test_invalid_literal(self):
        self.assertEqual(error_text(["T START 0", "        LDA     =Z'1'", "        END"]),
                         "Error at line 2: Invalid literal '=Z'1''")


class TestEnd(unittest.TestCase):
    def test_sample_length_and_first(self):
        p = pass1(read_source(SAMPLE))
        self.assertEqual((p["length"], p["first"]), (0x9, 0x1000))

    def test_literals_count_in_length(self):
        p = pass1(["T START 0", "A LDA =C'AB'", "        END     A"])
        self.assertEqual((p["length"], p["first"]), (0x5, 0x0))

    def test_end_without_operand(self):
        p = pass1(["T START 100", "        LDA     #1", "        END"])
        self.assertEqual((p["length"], p["first"]), (0x3, 0x100))

    def test_forward_label_in_end(self):
        p = pass1(["T START 0", "        LDA     #1", "MAIN WORD 1", "        END     MAIN"])
        self.assertEqual((p["length"], p["first"]), (0x6, 0x3))

    def test_missing_end(self):
        self.assertEqual(error_text(["T START 0", "        LDA     #1"]),
                         "Error: Missing END directive")

    def test_undefined_end_symbol(self):
        self.assertEqual(error_text(["T START 0", "        END     NOPE"]),
                         "Error at line 2: Undefined symbol 'NOPE' in END operand")

    def test_statement_after_end(self):
        self.assertEqual(error_text(["T START 0", "        END", "        LDA     #1"]),
                         "Error at line 3: Statement after END")


if __name__ == "__main__":
    unittest.main()