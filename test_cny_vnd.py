#!/usr/bin/env python3
"""Offline unit tests (no network): amount parsing, conversion, glossary."""
import unittest

from cny_vnd import convert, lookup, parse_amount


class TestParseAmount(unittest.TestCase):
    def test_plain_and_commas(self):
        self.assertEqual(parse_amount("10000"), 10000)
        self.assertEqual(parse_amount("50,000,000"), 50_000_000)

    def test_chinese_shorthand(self):
        self.assertEqual(parse_amount("2.5万"), 25_000)
        self.assertEqual(parse_amount("1亿"), 100_000_000)
        self.assertEqual(parse_amount("100元"), 100)

    def test_vietnamese_shorthand(self):
        self.assertEqual(parse_amount("500k"), 500_000)
        self.assertEqual(parse_amount("1.5tr"), 1_500_000)
        self.assertEqual(parse_amount("2tr5"), 2_500_000)

    def test_garbage(self):
        with self.assertRaises(ValueError):
            parse_amount("abc")


class TestConvert(unittest.TestCase):
    def test_cny_to_vnd_and_back(self):
        self.assertAlmostEqual(convert(10_000, 3900), 39_000_000)
        self.assertAlmostEqual(convert(39_000_000, 3900, from_vnd=True), 10_000)

    def test_bad_rate(self):
        with self.assertRaises(ValueError):
            convert(1, 0)


class TestGlossary(unittest.TestCase):
    def test_chinese_lookup(self):
        self.assertIn(("焊接", "hàn"), lookup("焊接"))

    def test_vietnamese_lookup_without_tones(self):
        hits = lookup("hoa don")
        self.assertIn(("发票", "hóa đơn"), hits)

    def test_no_hit(self):
        self.assertEqual(lookup("量子计算机"), [])


if __name__ == "__main__":
    unittest.main()
