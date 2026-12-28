# Changelog / 更新日志

## 2026-12-28

- `screen_example.py` 新增筛选结果导出：`--export csv|json|md`
  配 `--out` 指定路径（默认 `screen_hits.<格式>`）。导出顺序与屏幕
  显示一致（按涨跌幅绝对值降序）；CSV 命中理由以 `; ` 拼接，JSON
  保留理由列表，Markdown 表格自动转义 `|`；零命中时仍输出合法的
  空文档（只有表头 / `[]`）。
  Added screener export to `screen_example.py`: `--export csv|json|md`
  with `--out` (default `screen_hits.<format>`), in display order
  (largest absolute move first). CSV joins reasons with `; `, JSON
  keeps them as a list, Markdown escapes `|`; empty hit lists still
  produce valid header-only / `[]` documents.
- 新增 `test_screen_example.py` 离线单元测试（8 项：筛选回归、
  导出排序、CSV 回读、JSON 结构、Markdown 转义、空结果、
  非法格式拒绝、写文件）。
  Added offline unit tests in `test_screen_example.py` (8 tests).
- 下一期候选余项：汇率离线缓存、文档批处理递归重命名。
  Remaining next-phase candidates: offline rate cache, recursive rename.

## 2026-12-21

- 新增 `doc_batch.py`：零依赖文档批处理——文件清单 CSV（inventory）、
  GBK→UTF-8 批量转码并统一换行（convert）、多文本合并带标题（merge）、
  按行去重保序（dedupe）、安全批量重命名（rename，默认预演、
  绝不覆盖已有文件，--apply 才执行）。
  Added `doc_batch.py`: zero-dependency batch document utilities —
  CSV file inventory, GBK→UTF-8 conversion with LF normalisation,
  headed text merging, order-preserving line dedupe, and safe batch
  rename (dry-run by default, never overwrites, `--apply` to execute).
- 新增 `test_doc_batch.py` 离线单元测试（7 项：清单、转码、合并、
  去重、重命名预演/执行/不覆盖）。
  Added offline unit tests in `test_doc_batch.py` (7 tests).
- README 补齐 `cny_vnd.py` 与 `doc_batch.py` 的功能、用法与文件表。
  README now documents `cny_vnd.py` and `doc_batch.py`.
- 第一期进度：① A股行情筛选 ✅ ② 中越翻译汇率 ✅ ③ 文档批处理 ✅
  —— 第一期三件套全部完成。下一期候选：筛选结果导出、汇率离线缓存、
  文档批处理递归重命名。
  Phase 1 complete: ① A-share screening ✅ ② CNY–VND + glossary ✅
  ③ document batch processing ✅. Next-phase candidates: screener
  export, offline rate cache, recursive rename.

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
