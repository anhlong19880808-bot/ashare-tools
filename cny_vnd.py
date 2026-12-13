#!/usr/bin/env python3
"""CNY <-> VND converter + offline Chinese-Vietnamese glossary.

中越汇率换算 + 离线中越常用词表（工地/商务）。

- Live rate from the free, no-key open.er-api.com endpoint
  (``https://open.er-api.com/v6/latest/CNY``); override with ``--rate``
  for offline use or to match a bank / money-changer quote.
  实时汇率走免费免 Key 接口；可用 --rate 手工指定（离线/对银行牌价）。
- Amount shorthand understood on input: ``2.5万`` / ``1亿`` (Chinese),
  ``500k`` / ``1.5tr`` / ``2tr5`` (Vietnamese: k=nghìn, tr=triệu).
  金额简写：中文 万/亿；越式 k=千、tr=百万（如 2tr5 = 2,500,000）。
- ``--word`` searches a small built-in zh<->vi glossary (construction /
  business terms). It is a lookup aid, not a translator.
  --word 查内置中越词表（工地/商务常用词），是查词助手，不是翻译器。

Usage / 用法
------------
    python3 cny_vnd.py 10000            # 10,000 CNY -> VND
    python3 cny_vnd.py --vnd 50000000   # 50,000,000 VND -> CNY
    python3 cny_vnd.py --rate 3900 2.5万
    python3 cny_vnd.py --word 焊接
    python3 cny_vnd.py --word hoa don   # diacritic-free search works

No third-party dependencies; Python 3.9+ standard library only.
Rates are indicative mid-market rates, not bank buy/sell prices.
汇率为中间价参考，不等于银行/换汇点买卖价。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import urllib.request

ENDPOINT = "https://open.er-api.com/v6/latest/CNY"
USER_AGENT = "Mozilla/5.0"

# (中文, Tiếng Việt) — construction / business staples, kept deliberately small.
GLOSSARY: list[tuple[str, str]] = [
    ("报价", "báo giá"), ("合同", "hợp đồng"), ("发票", "hóa đơn"),
    ("付款", "thanh toán"), ("定金", "tiền cọc"), ("尾款", "tiền còn lại"),
    ("交货", "giao hàng"), ("送货到工地", "giao hàng đến công trường"),
    ("工地", "công trường"), ("仓库", "kho"), ("收货", "nhận hàng"),
    ("数量", "số lượng"), ("规格", "quy cách"), ("材质", "chất liệu"),
    ("单价", "đơn giá"), ("总价", "tổng giá"), ("含税", "đã bao gồm thuế"),
    ("不含税", "chưa bao gồm thuế"), ("运费", "phí vận chuyển"),
    ("焊接", "hàn"), ("电焊机", "máy hàn điện"), ("焊条", "que hàn"),
    ("吊装", "cẩu lắp"), ("起重机", "cần cẩu"), ("脚手架", "giàn giáo"),
    ("螺栓", "bu lông"), ("钢板", "tấm thép"), ("钢管", "ống thép"),
    ("电除尘器", "thiết bị lọc bụi tĩnh điện"), ("转炉", "lò chuyển"),
    ("钢厂", "nhà máy thép"), ("安装", "lắp đặt"), ("调试", "chạy thử"),
    ("验收", "nghiệm thu"), ("进度", "tiến độ"), ("工期", "thời gian thi công"),
    ("工人", "công nhân"), ("工资", "tiền lương"), ("加班", "tăng ca"),
    ("安全帽", "mũ bảo hộ"), ("安全", "an toàn"), ("停工", "dừng thi công"),
    ("明天", "ngày mai"), ("今天", "hôm nay"), ("几点", "mấy giờ"),
    ("谢谢", "cảm ơn"), ("没问题", "không vấn đề gì"),
    ("太贵了", "đắt quá"), ("便宜一点", "rẻ hơn một chút"),
    ("有现货吗", "có hàng sẵn không"), ("什么时候到", "khi nào đến"),
]


def parse_amount(text: str) -> float:
    """Parse an amount with optional Chinese / Vietnamese shorthand.

    >>> parse_amount("2.5万"), parse_amount("500k"), parse_amount("2tr5")
    (25000.0, 500000.0, 2500000.0)
    """
    s = text.strip().lower().replace(",", "").replace(" ", "")
    s = s.replace("元", "").replace("人民币", "").replace("vnd", "").replace("đ", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)tr(\d)?", s)  # 2tr5 = 2.5 triệu
    if m:
        whole, frac = float(m.group(1)), m.group(2)
        return (whole + (int(frac) / 10 if frac else 0)) * 1_000_000
    for suffix, mult in (("亿", 1e8), ("万", 1e4), ("tr", 1e6), ("k", 1e3)):
        if s.endswith(suffix):
            return float(s[: -len(suffix)]) * mult
    return float(s)  # raises ValueError on garbage


def fetch_rate(timeout: float = 10.0) -> tuple[float, str]:
    """Return (VND per 1 CNY, last-update string) from the free endpoint."""
    req = urllib.request.Request(ENDPOINT, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("result") != "success" or "VND" not in data.get("rates", {}):
        raise ValueError(f"unexpected rate payload: result={data.get('result')!r}")
    return float(data["rates"]["VND"]), str(data.get("time_last_update_utc", ""))


def convert(amount: float, rate: float, *, from_vnd: bool = False) -> float:
    """Convert between CNY and VND at ``rate`` VND per CNY."""
    if rate <= 0:
        raise ValueError("rate must be positive")
    return amount / rate if from_vnd else amount * rate


def _fold(text: str) -> str:
    """Lowercase + strip Vietnamese diacritics for forgiving search."""
    text = text.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if unicodedata.category(c) != "Mn")


def lookup(word: str) -> list[tuple[str, str]]:
    """Substring search in both directions; Vietnamese side ignores tones."""
    q, q_fold = word.strip().lower(), _fold(word.strip())
    return [(zh, vi) for zh, vi in GLOSSARY
            if q in zh or q_fold in _fold(vi)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="CNY<->VND converter + zh-vi glossary")
    ap.add_argument("amount", nargs="?", help="amount, e.g. 10000 / 2.5万 / 500k / 2tr5")
    ap.add_argument("--vnd", action="store_true", help="input is VND, output CNY")
    ap.add_argument("--rate", type=float, help="VND per CNY (skip live fetch)")
    ap.add_argument("--word", help="look up a zh/vi term in the glossary")
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args(argv)

    if args.word:
        hits = lookup(args.word)
        if not hits:
            print(f"no glossary entry for {args.word!r}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps([{"zh": z, "vi": v} for z, v in hits],
                             ensure_ascii=False, indent=2))
        else:
            for zh, vi in hits:
                print(f"{zh}  —  {vi}")
        return 0

    if args.amount is None:
        ap.error("amount is required (or use --word)")
    try:
        amount = parse_amount(args.amount)
        rate, updated = (args.rate, "manual") if args.rate else fetch_rate()
        result = convert(amount, rate, from_vnd=args.vnd)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    src, dst = ("VND", "CNY") if args.vnd else ("CNY", "VND")
    if args.json:
        print(json.dumps({"amount": amount, "from": src, "result": result,
                          "to": dst, "rate_vnd_per_cny": rate,
                          "rate_updated": updated}, ensure_ascii=False, indent=2))
    else:
        print(f"{amount:,.2f} {src} = {result:,.2f} {dst}")
        print(f"rate: 1 CNY = {rate:,.2f} VND  ({updated})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
