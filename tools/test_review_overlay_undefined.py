import unittest

from review_overlay_undefined import parse_undefined, count_occurrences


class UndefinedReviewTest(unittest.TestCase):
    def test_parse_histogram(self):
        log = """[audit] UNDEFINED encodings (distinct=1 arm, 1 thumb):
    ARM   0x0CF312FF  x11
    THUMB 0xBB34      x29
[audit] end
"""
        self.assertEqual(parse_undefined(log), [
            ("ARM", 0x0CF312FF, 11),
            ("THUMB", 0xBB34, 29),
        ])

    def test_count_requires_matching_pc_and_mode(self):
        blob = bytes.fromhex("ff12f30c 34bb 0000")
        count, pcs = count_occurrences(blob, "ARM", 0x0CF312FF, 0x02001000,
                                       {(0x02001000, "A"), (0x02001004, "T")})
        self.assertEqual(count, 1)
        self.assertEqual(pcs, ["0x02001000"])

    def test_thumb_mode_is_not_arm_mode(self):
        blob = bytes.fromhex("34bb")
        count, pcs = count_occurrences(blob, "THUMB", 0xBB34, 0x02001000,
                                       {(0x02001000, "A")})
        self.assertEqual(count, 1)
        self.assertEqual(pcs, [])


if __name__ == '__main__':
    unittest.main()
