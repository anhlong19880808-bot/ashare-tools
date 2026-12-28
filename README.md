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
- **Screener export / 筛选结果导出** (`screen_example.py --export`) —
  export hits as CSV, JSON or a Markdown table, in display order
  (largest absolute move first); empty results still export a valid
  header-only / `[]` document.
  把命中结果导出为 CSV、JSON 或 Markdown 表格，顺序与屏幕显示一致；
  零命中也导出合法的空文档，方便复盘留档。
- **CNY↔VND converter + zh–vi glossary / 人民币↔越南盾换算 + 中越词表**
  (`cny_vnd.py`) — free no-key rate endpoint with `--rate` override,
  Chinese/Vietnamese amount shorthand (`2.5万`, `500k`, `2tr5`), and an
  offline construction/business glossary with tone-free Vietnamese search.
  免费免 Key 汇率接口（可手工指定汇率），支持中越金额简写，
  离线工地/商务词表，越南语可不带声调搜索。
- **Batch document utilities / 文档批处理** (`doc_batch.py`) — CSV file
  inventory, GBK→UTF-8 conversion with LF normalisation, headed text
  merging, order-preserving line dedupe, and safe batch rename
  (dry-run by default, never overwrites).
  文件清单 CSV、GBK→UTF-8 转码统一换行、文本合并、按行去重、
  安全批量重命名（默认预演、绝不覆盖）。

## Usage / 用法

```bash
# Quotes / 查行情
python3 ashare_quote.py 603186 300502 002409
python3 ashare_quote.py --json 603186

# Watchlist screening / 自选池筛选
python3 screen_example.py
python3 screen_example.py --codes 603186,300502,002409 --min-move 3
python3 screen_example.py --export csv --out hits.csv
python3 screen_example.py --export json
python3 screen_example.py --export md --out hits.md

# CNY-VND + glossary / 汇率换算与查词
python3 cny_vnd.py 2.5万
python3 cny_vnd.py --word hoa don

# Document batch / 文档批处理
python3 doc_batch.py inventory ./docs --out inventory.csv --recursive
python3 doc_batch.py convert ./docs_gbk ./docs_utf8
python3 doc_batch.py merge a.txt b.txt --out merged.md
python3 doc_batch.py dedupe list.txt --out list_clean.txt
python3 doc_batch.py rename ./docs --replace "report " "报告_" --prefix "工地_"
python3 doc_batch.py rename ./docs --replace "report " "报告_" --apply

# Tests (offline) / 离线测试
python3 -m unittest test_ashare_quote -v
python3 -m unittest test_screen_example -v
python3 -m unittest test_cny_vnd -v
python3 -m unittest test_doc_batch -v
```

Example output / 输出示例：

```text
603186 华正新材      50.00  +4.17%  H 51.00 L 47.50  vol 100,000 lots  20261214093000
```

## Files / 文件

| File | Description |
| --- | --- |
| `ashare_quote.py` | Quote fetching + parsing library & CLI / 行情抓取解析与命令行 |
| `screen_example.py` | Watchlist screener example + export / 自选池筛选示例与结果导出 |
| `test_ashare_quote.py` | Offline unit tests / 离线单元测试 |
| `test_screen_example.py` | Offline unit tests (export) / 离线单元测试（导出） |
| `cny_vnd.py` | CNY↔VND converter + zh–vi glossary / 汇率换算与中越词表 |
| `test_cny_vnd.py` | Offline unit tests / 离线单元测试 |
| `doc_batch.py` | Batch document utilities / 文档批处理 |
| `test_doc_batch.py` | Offline unit tests / 离线单元测试 |
| `CHANGELOG.md` | Changelog / 更新日志 |

## Requirements / 环境

Python 3.9+, standard library only. No API key required.
Python 3.9+，仅标准库，无需 API Key。

## Disclaimer / 免责声明

For research and education only; not investment advice. Market data comes
from a public endpoint and may be delayed or unavailable outside trading
hours. 仅供研究学习，不构成投资建议；行情来自公开接口，非交易时段可能无数据或为上一交易日数据。

## License / 许可

MIT — see [LICENSE](LICENSE).
