#!/usr/bin/env python3
"""A-share real-time quote helper based on Tencent's public quote endpoint.

Features
--------
- Correct exchange prefix mapping: codes starting with 6 -> sh (Shanghai),
  codes starting with 0 or 3 -> sz (Shenzhen). Note 605xxx is Shanghai.
- Sends a browser User-Agent (the endpoint returns an empty body without one).
- Decodes GBK payloads and parses the ``v_<code>="..."`` response format.
- Batch queries in a single request.

Usage
-----
    python3 ashare_quote.py 603186 300502 002409
    python3 ashare_quote.py --json 603186

No third-party dependencies; Python 3.9+ standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from dataclasses import asdict, dataclass

ENDPOINT = "https://qt.gtimg.cn/q="
USER_AGENT = "Mozilla/5.0"


def market_prefix(code: str) -> str:
    """Return the Tencent market prefix for a 6-digit A-share code.

    6xxxxx -> sh (Shanghai, includes 605xxx), 0xxxxx/3xxxxx -> sz (Shenzhen).
    """
    code = code.strip()
    if not re.fullmatch(r"\d{6}", code):
        raise ValueError(f"invalid A-share code: {code!r} (expected 6 digits)")
    if code.startswith("6"):
        return "sh"
    if code.startswith(("0", "3")):
        return "sz"
    raise ValueError(f"unsupported code prefix: {code!r}")


@dataclass
class Quote:
    code: str
    name: str
    price: float
    prev_close: float
    open: float
    high: float
    low: float
    change_pct: float
    volume_lots: float  # 手
    amount_wan: float  # 万元
    timestamp: str


def fetch_raw(codes: list[str], timeout: float = 10.0) -> str:
    symbols = ",".join(market_prefix(c) + c for c in codes)
    req = urllib.request.Request(
        ENDPOINT + symbols, headers={"User-Agent": USER_AGENT}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("gbk", errors="replace")


def parse(raw: str) -> list[Quote]:
    quotes: list[Quote] = []
    for symbol, payload in re.findall(r'v_(\w+)="([^"]*)"', raw):
        if not payload or payload == "pv_none_match":
            continue
        f = payload.split("~")
        if len(f) < 38:
            continue
        quotes.append(
            Quote(
                code=f[2],
                name=f[1],
                price=float(f[3] or 0),
                prev_close=float(f[4] or 0),
                open=float(f[5] or 0),
                high=float(f[33] or 0),
                low=float(f[34] or 0),
                change_pct=float(f[32] or 0),
                volume_lots=float(f[6] or 0),
                amount_wan=float(f[37] or 0),
                timestamp=f[30],
            )
        )
    return quotes


def get_quotes(codes: list[str], timeout: float = 10.0) -> list[Quote]:
    return parse(fetch_raw(codes, timeout=timeout))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="A-share quotes via Tencent endpoint")
    ap.add_argument("codes", nargs="+", help="6-digit codes, e.g. 603186 300502")
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args(argv)

    try:
        quotes = get_quotes(args.codes)
    except Exception as exc:  # network / validation errors surfaced plainly
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not quotes:
        print("error: no quotes returned (check codes / market hours)",
              file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps([asdict(q) for q in quotes], ensure_ascii=False, indent=2))
    else:
        for q in quotes:
            print(
                f"{q.code} {q.name:<8} {q.price:>9.2f} "
                f"{q.change_pct:+6.2f}%  H {q.high:.2f} L {q.low:.2f}  "
                f"vol {q.volume_lots:,.0f} lots  {q.timestamp}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
