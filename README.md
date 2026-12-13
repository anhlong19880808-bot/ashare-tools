# ashare-tools

A-share (China) market screening and analysis tools — small, dependency-free
Python utilities built on Tencent's public quote endpoint.

A股行情与选股小工具集 —— 基于腾讯公开行情接口的零依赖 Python 工具。

## Features / 功能

- **Correct exchange prefixes / 交易所前缀自动映射**
  Codes starting with `6` → `sh` (Shanghai, including `605xxx`);
  codes starting with `0` or `3` → `sz` (Shenzhen).
  `6` 开头 → `sh`（上交所，含 `605` 开头）；`0`/`3` 开头 → `sz`（深交所）。
- **Browser User-Agent** — the endpoint returns an empty body without one.
  接口必须带浏览器 UA，否则返回空。
- **GBK decoding + batch queries** in a single request.
  GBK 解码，单次请求批量查询。
- **Transparent screening example** — strong movers, near intraday high/low,
  active turnover. Rules are plain and easy to adapt.
  透明可改的选股筛选示例：强势异动、接近日内高/低点、成交活跃。

## Usage / 用法

```bash
# Quotes / 查行情
python3 ashare_quote.py 603186 300502 002409
python3 ashare_quote.py --json 603186

# Watchlist screening / 自选池筛选
python3 screen_example.py
python3 screen_example.py --codes 603186,300502,002409 --min-move 3

# Tests (offline) / 离线测试
python3 -m unittest test_ashare_quote -v
```

Example output / 输出示例：

```text
603186 华正新材      50.00  +4.17%  H 51.00 L 47.50  vol 100,000 lots  20261214093000
```

## Files / 文件

| File | Description |
| --- | --- |
| `ashare_quote.py` | Quote fetching + parsing library & CLI / 行情抓取解析与命令行 |
| `screen_example.py` | Watchlist screener example / 自选池筛选示例 |
| `test_ashare_quote.py` | Offline unit tests / 离线单元测试 |

## Requirements / 环境

Python 3.9+, standard library only. No API key required.
Python 3.9+，仅标准库，无需 API Key。

## Disclaimer / 免责声明

For research and education only; not investment advice. Market data comes
from a public endpoint and may be delayed or unavailable outside trading
hours. 仅供研究学习，不构成投资建议；行情来自公开接口，非交易时段可能无数据或为上一交易日数据。

## License / 许可

MIT — see [LICENSE](LICENSE).
