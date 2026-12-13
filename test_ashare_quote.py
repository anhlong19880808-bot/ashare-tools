#!/usr/bin/env python3
"""Offline unit tests (no network): prefix mapping + payload parsing."""
import unittest

from ashare_quote import market_prefix, parse
from screen_example import screen
from ashare_quote import Quote


class TestPrefix(unittest.TestCase):
    def test_shanghai(self):
        self.assertEqual(market_prefix("603186"), "sh")
        self.assertEqual(market_prefix("605376"), "sh")  # 605 is Shanghai

    def test_shenzhen(self):
        self.assertEqual(market_prefix("002409"), "sz")
        self.assertEqual(market_prefix("300502"), "sz")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            market_prefix("12345")
        with self.assertRaises(ValueError):
            market_prefix("900001")


SAMPLE = (
    'v_sh603186="1~华正新材~603186~50.00~48.00~48.50~100000~0~0~'
    + "~".join(["0"] * 21)
    + '~20261214093000~2.00~4.17~51.00~47.50~50.00/100000/500000000~'
    + '100000~50000.0~1.0~30.0";'
)


class TestParse(unittest.TestCase):
    def test_parse_sample(self):
        quotes = parse(SAMPLE)
        self.assertEqual(len(quotes), 1)
        q = quotes[0]
        self.assertEqual(q.code, "603186")
        self.assertEqual(q.name, "华正新材")
        self.assertAlmostEqual(q.price, 50.0)
        self.assertAlmostEqual(q.change_pct, 4.17)

    def test_parse_none_match(self):
        self.assertEqual(parse('v_sz605376="pv_none_match";'), [])


class TestScreen(unittest.TestCase):
    def test_screen_reasons(self):
        q = Quote(code="603186", name="华正新材", price=50.0, prev_close=48.0,
                  open=48.5, high=50.2, low=47.5, change_pct=4.17,
                  volume_lots=100000, amount_wan=50000, timestamp="")
        hits = screen([q])
        self.assertEqual(len(hits), 1)
        self.assertTrue(any("strong move" in r for r in hits[0][1]))


if __name__ == "__main__":
    unittest.main()
