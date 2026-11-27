import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from errors import AssemblerError
from parser import (
    is_blank_or_comment,
    remove_blank_and_comments,
    split_line,
    analyze_operand,
)


class TestSkipLines(unittest.TestCase):
    def test_blank_lines(self):
        self.assertTrue(is_blank_or_comment(""))
        self.assertTrue(is_blank_or_comment("      "))

    def test_comment_lines(self):
        self.assertTrue(is_blank_or_comment(". a comment"))
        self.assertTrue(is_blank_or_comment("   . indented comment"))

    def test_instruction_not_ignored(self):
        self.assertFalse(is_blank_or_comment("        STA     RESULT"))

    def test_remove_keeps_line_numbers(self):
        lines = ["COPY START 1000", "", ". a comment", "   ", "FIRST LDA #5"]
        self.assertEqual(
            remove_blank_and_comments(lines),
            [(1, "COPY START 1000"), (5, "FIRST LDA #5")],
        )


class TestSplitLine(unittest.TestCase):
    def test_split_with_label(self):
        self.assertEqual(split_line(1, "FIRST   LDA     #5"), ("FIRST", "LDA", "#5"))

    def test_split_without_label(self):
        self.assertEqual(split_line(2, "        STA     RESULT"), ("", "STA", "RESULT"))

    def test_trailing_comment_dropped(self):
        self.assertEqual(
            split_line(3, "        LDA     BUFFER,X   LOAD FROM BUFFER"),
            ("", "LDA", "BUFFER,X"),
        )

    def test_rsub_ignores_trailing_text(self):
        self.assertEqual(split_line(4, "        RSUB    RETURN TO CALLER"), ("", "RSUB", ""))

    def test_constant_with_spaces(self):
        self.assertEqual(
            split_line(5, "MSG     BYTE    C'HI THERE'   TEXT"),
            ("MSG", "BYTE", "C'HI THERE'"),
        )

    def test_literal_operand(self):
        self.assertEqual(split_line(6, "        LDA     =C'EOF'"), ("", "LDA", "=C'EOF'"))

    def test_lowercase_opcode(self):
        self.assertEqual(split_line(7, "loop    lda     #1"), ("loop", "LDA", "#1"))

    def test_missing_opcode_error(self):
        with self.assertRaises(AssemblerError) as cm:
            split_line(8, "LOOP")
        self.assertEqual(str(cm.exception), "Error at line 8: Missing opcode")

    def test_unterminated_constant_error(self):
        with self.assertRaises(AssemblerError):
            split_line(9, "        BYTE    C'ABC")


class TestAnalyzeOperand(unittest.TestCase):
    def test_analyze_immediate(self):
        r = analyze_operand("LDA", "#5", 1)
        self.assertEqual(r["mode"], "immediate")
        self.assertEqual(r["value"], "5")

    def test_analyze_extended(self):
        r = analyze_operand("+JSUB", "RDREC", 2)
        self.assertTrue(r["extended"])
        self.assertEqual(r["mnemonic"], "JSUB")

    def test_analyze_indirect(self):
        r = analyze_operand("J", "@RETADR", 3)
        self.assertEqual(r["mode"], "indirect")
        self.assertEqual(r["value"], "RETADR")

    def test_analyze_indexed(self):
        r = analyze_operand("STCH", "BUFFER,X", 4)
        self.assertTrue(r["indexed"])
        self.assertEqual(r["value"], "BUFFER")

    def test_analyze_format2_untouched(self):
        r = analyze_operand("RMO", "S,X", 5)
        self.assertFalse(r["indexed"])
        self.assertEqual(r["value"], "S,X")

    def test_analyze_rsub(self):
        r = analyze_operand("RSUB", "", 6)
        self.assertEqual(r["value"], "")

    def test_plus_on_format2_error(self):
        with self.assertRaises(AssemblerError):
            analyze_operand("+CLEAR", "A", 7)

    def test_index_with_immediate_error(self):
        with self.assertRaises(AssemblerError):
            analyze_operand("LDA", "#5,X", 8)


if __name__ == "__main__":
    unittest.main()