import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from main import read_source
from objwriter import (
    header_record,
    text_records,
    modification_records,
    end_record,
    object_program
)
from pass1 import pass1
from pass2 import pass2

SAMPLE = os.path.join(HERE, "sample.asm")


# Builds a Pass 2 item for the tests.

def item(loc, code, reserve=False, modify=False):
    modifications = []

    if modify:
        modifications.append((loc + 1, "05"))

    return {
        "loc": loc,
        "code": code,
        "reserve": reserve,
        "modify": modify,
        "modifications": modifications,
        "line": 1
    }


class TestObjectWriter(unittest.TestCase):

    def test_header_pads_name(self):
        p = {
            "name": "AB",
            "start": 0x1000,
            "length": 0x20
        }

        self.assertEqual(
            header_record(p),
            "H^AB    ^001000^000020"
        )

    def test_header_truncates_name(self):
        p = {
            "name": "LONGNAME",
            "start": 0,
            "length": 1
        }

        self.assertEqual(
            header_record(p),
            "H^LONGNA^000000^000001"
        )

    def test_text_record_thirty_bytes(self):
        items = [
            item(0, "AA" * 10),
            item(10, "BB" * 10),
            item(20, "CC" * 10),
            item(30, "DD" * 5)
        ]

        self.assertEqual(
            text_records(items),
            [
                "T^000000^1E^" + "AA" * 10 + "^" + "BB" * 10 + "^" + "CC" * 10,
                "T^00001E^05^" + "DD" * 5
            ]
        )

    def test_reserve_starts_new_record(self):
        items = [
            item(0, "AABB"),
            item(2, "", reserve=True),
            item(5, "CC")
        ]

        self.assertEqual(
            text_records(items),
            [
                "T^000000^02^AABB",
                "T^000005^01^CC"
            ]
        )

    def test_instruction_not_split(self):
        items = [
            item(0, "11" * 20),
            item(20, "22" * 12)
        ]

        self.assertEqual(
            text_records(items),
            [
                "T^000000^14^" + "11" * 20,
                "T^000014^0C^" + "22" * 12
            ]
        )

    def test_long_byte_is_split(self):
        self.assertEqual(
            text_records([item(0, "11" * 40)]),
            [
                "T^000000^1E^" + "11" * 30,
                "T^00001E^0A^" + "11" * 10
            ]
        )

    def test_modification_records(self):
        items = [
            item(0x10, "4B100004", modify=True),
            item(0x14, "4F0000")
        ]

        self.assertEqual(
            modification_records(items),
            ["M^000011^05"]
        )

    def test_end_record(self):
        self.assertEqual(
            end_record({"first": 0x1000}),
            "E^001000"
        )

    def test_sample_program(self):
        p = pass1(read_source(SAMPLE))

        self.assertEqual(
            object_program(p, pass2(p)),
            [
                "H^COPY  ^001000^000009",
                "T^001000^06^010005^0F2000",
                "E^001000"
            ]
        )


if __name__ == "__main__":
    unittest.main()