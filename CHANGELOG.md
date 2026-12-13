# Changelog / 更新日志

## 2026-12-14

- 新增 `cny_vnd.py`：人民币↔越南盾换算 + 离线中越常用词表（工地/商务）。
  汇率走免费免 Key 的 open.er-api.com 接口，可用 `--rate` 手工指定；
  金额支持中式简写（`2.5万`、`1亿`）与越式简写（`500k`、`2tr5`）；
  `--word` 查词，越南语一侧可不带声调搜索（如 `hoa don` → 发票）。
  Added `cny_vnd.py`: CNY↔VND converter (free no-key rate endpoint,
  `--rate` override, Chinese/Vietnamese amount shorthand) plus an
  offline zh–vi construction/business glossary with tone-free search.
- 新增 `test_cny_vnd.py` 离线单元测试（金额解析、换算、查词）。
  Added offline unit tests in `test_cny_vnd.py`.
- 第一期进度：① A股行情筛选 ✅ ② 中越翻译汇率 ✅（汇率+词表；
  整句翻译仍靠人工/AI，不在零依赖工具范围内）③ 文档批处理 ⏳ 下一轮。
  Phase 1: ① A-share screening ✅ ② CNY–VND + glossary ✅
  ③ document batch processing ⏳ next.

## 2026-12-13

- 仓库创建（MIT）。新增 `ashare_quote.py`（腾讯公开行情接口：
  交易所前缀映射、浏览器 UA、GBK 解码、批量查询）、
  `screen_example.py`（自选池筛选示例）、`test_ashare_quote.py`。
  Repository created (MIT) with the Tencent-quote helper, a watchlist
  screening example, and offline tests.
