#!/usr/bin/env python3
"""Example watchlist screener built on ashare_quote.

Screens a watchlist for simple, explainable conditions:
- strong movers: |change| >= threshold
- near intraday high/low (within x% of the day's high/low)
- volume spike proxy: amount (万元) above a floor

Hits can be exported for later review / record-keeping:
- ``--export csv``  : spreadsheet-friendly CSV (reasons joined with ``; ``)
- ``--export json`` : structured JSON (reasons kept as a list)
- ``--export md``   : Markdown table for notes / chat reports

This is a screening *example*, not investment advice. Rules are intentionally
transparent so you can adapt them to your own discipline (position sizing,
stop-loss / take-profit bands, cash reserve, etc.).

Usage
-----
    python3 screen_example.py
    python3 screen_example.py --codes 603186,300502,002409 --min-move 3
    python3 screen_example.py --export csv --out hits.csv
    python3 screen_example.py --export md            # writes screen_hits.md
"""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path

from ashare_quote import Quote, get_quotes

DEFAULT_WATCHLIST = [
    "603186", "605376", "002409", "002463", "300502",
    "688018", "603986", "002378", "000657", "603160",
    "002185", "002902", "000021", "601208",
]

EXPORT_FORMATS = ("csv", "json", "md")
EXPORT_FIELDS = [
    "code", "name", "price", "change_pct", "high", "low",
    "volume_lots", "amount_wan", "timestamp", "reasons",
]


def screen(
    quotes: list[Quote],
    min_move: float = 3.0,
    near_extreme_pct: float = 1.0,
    min_amount_wan: float = 5000.0,
) -> list[tuple[Quote, list[str]]]:
    hits: list[tuple[Quote, list[str]]] = []
    for q in quotes:
        reasons: list[str] = []
        if abs(q.change_pct) >= min_move:
            reasons.append(f"strong move {q.change_pct:+.2f}%")
        if q.high > 0 and q.price >= q.high * (1 - near_extreme_pct / 100):
            reasons.append("near intraday high")
        if q.low > 0 and q.price <= q.low * (1 + near_extreme_pct / 100):
            reasons.append("near intraday low")
        if q.amount_wan >= min_amount_wan:
            reasons.append(f"active amount {q.amount_wan:,.0f} wan CNY")
        if reasons:
            hits.append((q, reasons))
    return hits


def sort_hits(
    hits: list[tuple[Quote, list[str]]],
) -> list[tuple[Quote, list[str]]]:
    """Display/export order: biggest absolute move first."""
    return sorted(hits, key=lambda x: -abs(x[0].change_pct))


def hit_row(q: Quote, reasons: list[str]) -> dict:
    return {
        "code": q.code,
        "name": q.name,
        "price": q.price,
        "change_pct": q.change_pct,
        "high": q.high,
        "low": q.low,
        "volume_lots": q.volume_lots,
        "amount_wan": q.amount_wan,
        "timestamp": q.timestamp,
        "reasons": list(reasons),
    }


def export_hits(hits: list[tuple[Quote, list[str]]], fmt: str) -> str:
    """Serialise screening hits to csv / json / md text.

    Hits are exported in display order (see :func:`sort_hits`).
    An empty hit list still produces a valid document (header-only CSV,
    ``[]`` JSON, header-only Markdown table).
    """
    fmt = fmt.lower()
    if fmt not in EXPORT_FORMATS:
        raise ValueError(f"unsupported export format: {fmt!r} "
                         f"(expected one of {EXPORT_FORMATS})")
    rows = [hit_row(q, reasons) for q, reasons in sort_hits(hits)]

    if fmt == "json":
        return json.dumps(rows, ensure_ascii=False, indent=2) + "\n"

    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=EXPORT_FIELDS)
        writer.writeheader()
        for row in rows:
            out = dict(row)
            out["reasons"] = "; ".join(row["reasons"])
            writer.writerow(out)
        return buf.getvalue()

    # Markdown table; escape pipes so names/reasons cannot break the table.
    def esc(text: object) -> str:
        return str(text).replace("|", "\\|")

    lines = [
        "| " + " | ".join(EXPORT_FIELDS) + " |",
        "| " + " | ".join("---" for _ in EXPORT_FIELDS) + " |",
    ]
    for row in rows:
        cells = []
        for field in EXPORT_FIELDS:
            value = row[field]
            if field == "reasons":
                value = "; ".join(row["reasons"])
            cells.append(esc(value))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def write_export(hits: list[tuple[Quote, list[str]]], fmt: str,
                 out: str | Path | None = None) -> Path:
    """Write exported hits to ``out`` (default: ``screen_hits.<fmt>``)."""
    path = Path(out) if out else Path(f"screen_hits.{fmt}")
    path.write_text(export_hits(hits, fmt), encoding="utf-8", newline="\n")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description="Watchlist screener example")
    ap.add_argument("--codes", help="comma-separated codes (default: built-in watchlist)")
    ap.add_argument("--min-move", type=float, default=3.0)
    ap.add_argument("--min-amount-wan", type=float, default=5000.0)
    ap.add_argument("--export", choices=EXPORT_FORMATS,
                    help="also export hits in this format")
    ap.add_argument("--out", help="export file path (default: screen_hits.<format>)")
    args = ap.parse_args()

    codes = args.codes.split(",") if args.codes else DEFAULT_WATCHLIST
    try:
        quotes = get_quotes([c.strip() for c in codes if c.strip()])
    except Exception as exc:
        print(f"error: {exc}")
        return 1
    hits = screen(quotes, min_move=args.min_move,
                  min_amount_wan=args.min_amount_wan)

    print(f"scanned {len(quotes)} symbols, {len(hits)} hits")
    for q, reasons in sort_hits(hits):
        print(f"{q.code} {q.name:<8} {q.price:>9.2f} {q.change_pct:+6.2f}%  "
              + "; ".join(reasons))

    if args.export:
        path = write_export(hits, args.export, args.out)
        print(f"exported {len(hits)} hits to {path} ({args.export})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
