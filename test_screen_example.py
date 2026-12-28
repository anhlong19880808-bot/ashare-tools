#!/usr/bin/env python3
"""Offline unit tests (no network): screener export formats and ordering."""
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from ashare_quote import Quote
from screen_example import export_hits, screen, sort_hits, write_export


def quote(code, change_pct, price=10.0, high=10.0, low=9.0,
          amount_wan=6000.0, name="测试"):
    return Quote(code=code, name=name, price=price, prev_close=9.5,
                 open=9.6, high=high, low=low, change_pct=change_pct,
                 volume_lots=12345.0, amount_wan=amount_wan,
                 timestamp="20261228100000")


class TestScreenUnchanged(unittest.TestCase):
    def test_screen_reasons(self):
        hits = screen([quote("603186", 4.2), quote("000001", 0.5,
                                                     amount_wan=10.0,
                                                     high=20.0, low=5.0,
                                                     price=10.0)])
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][0].code, "603186")
        self.assertIn("strong move +4.20%", hits[0][1])


class TestExport(unittest.TestCase):
    def setUp(self):
        self.hits = screen([quote("603186", 4.2),
                            quote("300502", -5.5, name="乙| pipe")])

    def test_sort_by_abs_move(self):
        ordered = [q.code for q, _ in sort_hits(self.hits)]
        self.assertEqual(ordered, ["300502", "603186"])

    def test_csv_round_trip(self):
        rows = list(csv.DictReader(io.StringIO(export_hits(self.hits, "csv"))))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["code"], "300502")
        self.assertEqual(float(rows[0]["change_pct"]), -5.5)
        self.assertIn("strong move -5.50%", rows[0]["reasons"])

    def test_json_structure(self):
        data = json.loads(export_hits(self.hits, "json"))
        self.assertEqual(len(data), 2)
        self.assertIsInstance(data[0]["reasons"], list)
        self.assertEqual(data[1]["code"], "603186")

    def test_markdown_table_and_pipe_escape(self):
        md = export_hits(self.hits, "md")
        lines = [ln for ln in md.splitlines() if ln.startswith("|")]
        self.assertEqual(len(lines), 4)  # header + separator + 2 rows
        self.assertIn("乙\\| pipe", md)

    def test_empty_hits_still_valid(self):
        self.assertEqual(json.loads(export_hits([], "json")), [])
        self.assertEqual(len(export_hits([], "csv").splitlines()), 1)
        self.assertEqual(len(export_hits([], "md").splitlines()), 2)

    def test_bad_format_rejected(self):
        with self.assertRaises(ValueError):
            export_hits(self.hits, "xlsx")

    def test_write_export_default_and_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "hits.json"
            path = write_export(self.hits, "json", out)
            self.assertEqual(path, out)
            self.assertEqual(len(json.loads(out.read_text(encoding="utf-8"))), 2)


if __name__ == "__main__":
    unittest.main()
