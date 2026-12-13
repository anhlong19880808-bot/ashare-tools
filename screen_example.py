#!/usr/bin/env python3
"""Example watchlist screener built on ashare_quote.

Screens a watchlist for simple, explainable conditions:
- strong movers: |change| >= threshold
- near intraday high/low (within x% of the day's high/low)
- volume spike proxy: amount (万元) above a floor

This is a screening *example*, not investment advice. Rules are intentionally
transparent so you can adapt them to your own discipline (position sizing,
stop-loss / take-profit bands, cash reserve, etc.).

Usage
-----
    python3 screen_example.py
    python3 screen_example.py --codes 603186,300502,002409 --min-move 3
"""
from __future__ import annotations

import argparse

from ashare_quote import Quote, get_quotes

DEFAULT_WATCHLIST = [
    "603186", "605376", "002409", "002463", "300502",
    "688018", "603986", "002378", "000657", "603160",
    "002185", "002902", "000021", "601208",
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


def main() -> int:
    ap = argparse.ArgumentParser(description="Watchlist screener example")
    ap.add_argument("--codes", help="comma-separated codes (default: built-in watchlist)")
    ap.add_argument("--min-move", type=float, default=3.0)
    ap.add_argument("--min-amount-wan", type=float, default=5000.0)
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
    for q, reasons in sorted(hits, key=lambda x: -abs(x[0].change_pct)):
        print(f"{q.code} {q.name:<8} {q.price:>9.2f} {q.change_pct:+6.2f}%  "
              + "; ".join(reasons))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
