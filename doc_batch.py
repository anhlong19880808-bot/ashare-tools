#!/usr/bin/env python3
"""Batch document utilities / 文档批处理工具 (zero dependencies).

Subcommands / 子命令:
  inventory  List files into a CSV inventory / 生成文件清单 CSV
  convert    Convert text files from one encoding to UTF-8 / 批量转码到 UTF-8
  merge      Merge text files into one, with a heading per file / 合并文本文件
  dedupe     Remove duplicate lines, keeping first occurrence / 文本去重
  rename     Batch-rename files safely (dry-run by default) / 安全批量重命名

Safety defaults / 安全默认:
  * rename is a dry-run unless --apply is given, and never overwrites.
  * convert and dedupe write to a separate output path, never in place
    unless the caller explicitly points the output at the input.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

TEXT_EXTS = {".txt", ".md", ".csv", ".log", ".text"}


def iter_files(root: Path, recursive: bool = False):
    """Yield files under root in sorted order."""
    if root.is_file():
        yield root
        return
    pattern = "**/*" if recursive else "*"
    for p in sorted(root.glob(pattern)):
        if p.is_file():
            yield p


def inventory(root: Path, recursive: bool = False):
    """Return rows: (relative_path, extension, size_bytes, modified_iso)."""
    rows = []
    base = root if root.is_dir() else root.parent
    for p in iter_files(root, recursive=recursive):
        stat = p.stat()
        rows.append(
            (
                str(p.relative_to(base)),
                p.suffix.lower(),
                stat.st_size,
                datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
            )
        )
    return rows


def write_inventory(root: Path, out_csv: Path, recursive: bool = False) -> int:
    rows = inventory(root, recursive=recursive)
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "ext", "size_bytes", "modified"])
        w.writerows(rows)
    return len(rows)


def convert_file(src: Path, dst: Path, from_enc: str = "gbk") -> bool:
    """Convert one text file to UTF-8 with LF newlines. False if undecodable."""
    try:
        text = src.read_bytes().decode(from_enc)
    except (UnicodeDecodeError, LookupError):
        return False
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8", newline="\n")
    return True


def convert_tree(src_dir: Path, dst_dir: Path, from_enc: str = "gbk",
                 exts=None, recursive: bool = True):
    """Convert matching text files; returns (converted, skipped) path lists."""
    exts = exts or TEXT_EXTS
    converted, skipped = [], []
    for p in iter_files(src_dir, recursive=recursive):
        if p.suffix.lower() not in exts:
            continue
        rel = p.relative_to(src_dir) if src_dir.is_dir() else Path(p.name)
        if convert_file(p, dst_dir / rel, from_enc=from_enc):
            converted.append(str(rel))
        else:
            skipped.append(str(rel))
    return converted, skipped


def merge_files(paths, out_path: Path, heading: str = "## {name}") -> int:
    """Merge text files (UTF-8, errors replaced) with a heading per file."""
    parts = []
    count = 0
    for raw in paths:
        p = Path(raw)
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        parts.append(heading.format(name=p.name) + "\n\n" + text.rstrip("\n"))
        count += 1
    out_path.write_text("\n\n".join(parts) + ("\n" if parts else ""),
                        encoding="utf-8", newline="\n")
    return count


def dedupe_lines(text: str):
    """Remove duplicate lines, preserving order. Returns (new_text, removed)."""
    seen = set()
    kept = []
    removed = 0
    for line in text.splitlines():
        if line in seen:
            removed += 1
            continue
        seen.add(line)
        kept.append(line)
    return "\n".join(kept) + ("\n" if kept else ""), removed


def dedupe_file(src: Path, dst: Path) -> int:
    text = src.read_text(encoding="utf-8", errors="replace")
    new_text, removed = dedupe_lines(text)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(new_text, encoding="utf-8", newline="\n")
    return removed


def plan_renames(root: Path, replace_from: str = "", replace_to: str = "",
                 prefix: str = "", suffix: str = "", number: bool = False,
                 start: int = 1, width: int = 3):
    """Plan (old, new) name pairs in root (non-recursive). No overwrites:
    a planned target that already exists (and is not the source) is skipped."""
    plans = []
    files = [p for p in iter_files(root, recursive=False)]
    for i, p in enumerate(files):
        stem = p.stem
        if replace_from:
            stem = stem.replace(replace_from, replace_to)
        if number:
            stem = f"{start + i:0{width}d}_{stem}"
        new_name = f"{prefix}{stem}{suffix}{p.suffix}"
        if new_name == p.name:
            continue
        target = p.with_name(new_name)
        if target.exists():
            continue
        plans.append((p, target))
    return plans


def apply_renames(plans):
    done = []
    for old, new in plans:
        old.rename(new)
        done.append((old, new))
    return done


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Batch document utilities / 文档批处理")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("inventory", help="Write a CSV file inventory / 生成清单")
    p.add_argument("root")
    p.add_argument("--out", default="inventory.csv")
    p.add_argument("--recursive", action="store_true")

    p = sub.add_parser("convert", help="Convert text files to UTF-8 / 批量转码")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--from-enc", default="gbk")
    p.add_argument("--exts", default=",".join(sorted(TEXT_EXTS)),
                   help="comma-separated extensions, e.g. .txt,.md")

    p = sub.add_parser("merge", help="Merge text files / 合并文本")
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)

    p = sub.add_parser("dedupe", help="Remove duplicate lines / 去重")
    p.add_argument("src")
    p.add_argument("--out", required=True)

    p = sub.add_parser("rename", help="Batch rename (dry-run default) / 批量重命名")
    p.add_argument("root")
    p.add_argument("--replace", nargs=2, metavar=("FROM", "TO"), default=None)
    p.add_argument("--prefix", default="")
    p.add_argument("--suffix", default="")
    p.add_argument("--number", action="store_true")
    p.add_argument("--apply", action="store_true", help="actually rename / 真正执行")

    args = ap.parse_args(argv)

    if args.cmd == "inventory":
        n = write_inventory(Path(args.root), Path(args.out), args.recursive)
        print(f"{n} file(s) -> {args.out}")
    elif args.cmd == "convert":
        exts = {e.strip().lower() for e in args.exts.split(",") if e.strip()}
        converted, skipped = convert_tree(Path(args.src), Path(args.dst),
                                          from_enc=args.from_enc, exts=exts)
        print(f"converted: {len(converted)}, skipped (undecodable): {len(skipped)}")
        for name in skipped:
            print(f"  skipped: {name}")
    elif args.cmd == "merge":
        n = merge_files(args.files, Path(args.out))
        print(f"merged {n} file(s) -> {args.out}")
    elif args.cmd == "dedupe":
        removed = dedupe_file(Path(args.src), Path(args.out))
        print(f"removed {removed} duplicate line(s) -> {args.out}")
    elif args.cmd == "rename":
        frm, to = args.replace if args.replace else ("", "")
        plans = plan_renames(Path(args.root), frm, to, args.prefix,
                             args.suffix, number=args.number)
        for old, new in plans:
            print(f"{old.name} -> {new.name}")
        if args.apply:
            apply_renames(plans)
            print(f"renamed {len(plans)} file(s)")
        else:
            print(f"dry-run: {len(plans)} file(s) would be renamed (use --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
