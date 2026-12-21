"""Offline unit tests for doc_batch.py / 离线单元测试."""
import csv
import tempfile
import unittest
from pathlib import Path

import doc_batch


class DocBatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_inventory_and_csv(self):
        (self.root / "a.txt").write_text("hello", encoding="utf-8")
        (self.root / "b.md").write_text("# t", encoding="utf-8")
        rows = doc_batch.inventory(self.root)
        self.assertEqual([r[0] for r in rows], ["a.txt", "b.md"])
        self.assertEqual(rows[0][1], ".txt")
        self.assertEqual(rows[0][2], 5)
        out = self.root / "inv.csv"
        self.assertEqual(doc_batch.write_inventory(self.root, out), 2)
        with out.open(encoding="utf-8") as f:
            lines = list(csv.reader(f))
        self.assertEqual(lines[0], ["path", "ext", "size_bytes", "modified"])
        self.assertEqual(len(lines), 3)

    def test_convert_gbk_to_utf8_and_newlines(self):
        src = self.root / "src"
        dst = self.root / "dst"
        src.mkdir()
        (src / "note.txt").write_bytes("发票\r\n金额\r\n".encode("gbk"))
        (src / "skip.bin").write_bytes(b"\xff\xfe\x00\x01")
        converted, skipped = doc_batch.convert_tree(src, dst, exts={".txt", ".bin"})
        self.assertEqual(converted, ["note.txt"])
        self.assertEqual(skipped, ["skip.bin"])
        self.assertEqual((dst / "note.txt").read_text(encoding="utf-8"),
                         "发票\n金额\n")

    def test_merge_with_headings(self):
        (self.root / "1.txt").write_text("one", encoding="utf-8")
        (self.root / "2.txt").write_text("two", encoding="utf-8")
        out = self.root / "merged.md"
        n = doc_batch.merge_files(
            [self.root / "1.txt", self.root / "missing.txt", self.root / "2.txt"],
            out)
        self.assertEqual(n, 2)
        self.assertEqual(out.read_text(encoding="utf-8"),
                         "## 1.txt\n\none\n\n## 2.txt\n\ntwo\n")

    def test_dedupe_lines(self):
        new_text, removed = doc_batch.dedupe_lines("a\nb\na\nc\nb\n")
        self.assertEqual(new_text, "a\nb\nc\n")
        self.assertEqual(removed, 2)
        out = self.root / "out.txt"
        src = self.root / "in.txt"
        src.write_text("x\nx\ny\n", encoding="utf-8")
        self.assertEqual(doc_batch.dedupe_file(src, out), 1)
        self.assertEqual(out.read_text(encoding="utf-8"), "x\ny\n")

    def test_rename_plan_dry_run_and_apply(self):
        (self.root / "report 2026.txt").write_text("x", encoding="utf-8")
        (self.root / "report 2027.txt").write_text("y", encoding="utf-8")
        plans = doc_batch.plan_renames(self.root, replace_from="report ",
                                       replace_to="报告_", prefix="工地_")
        self.assertEqual([n.name for _, n in plans],
                         ["工地_报告_2026.txt", "工地_报告_2027.txt"])
        # dry-run: nothing changed on disk yet
        self.assertTrue((self.root / "report 2026.txt").exists())
        doc_batch.apply_renames(plans)
        self.assertTrue((self.root / "工地_报告_2026.txt").exists())

    def test_rename_numbering_and_no_overwrite(self):
        (self.root / "a.txt").write_text("a", encoding="utf-8")
        (self.root / "001_a.txt").write_text("existing", encoding="utf-8")
        plans = doc_batch.plan_renames(self.root, number=True)
        targets = {n.name for _, n in plans}
        # Sorted order: 001_a.txt first, then a.txt.
        self.assertEqual(targets, {"001_001_a.txt", "002_a.txt"})

    def test_rename_never_overwrites_existing(self):
        (self.root / "a.txt").write_text("a", encoding="utf-8")
        (self.root / "b.txt").write_text("b", encoding="utf-8")
        # a.txt -> b.txt would overwrite the existing b.txt: skipped.
        # b.txt itself is unchanged by the rule, so it is not planned either.
        plans = doc_batch.plan_renames(self.root, replace_from="a",
                                       replace_to="b")
        self.assertEqual(plans, [])


if __name__ == "__main__":
    unittest.main()
