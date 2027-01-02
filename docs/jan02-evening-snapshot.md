# 2027-01-02 晚间快照（18:00–19:30 +08）：E25 provenance 审计 + pool2 新题屏幕 + 文献 §12

一页式索引。所有模型调用走 AMD Radeon Token Factory（`DeepSeek-V4.1-Flash`，`https://developer.amd.com.cn/radeon/api/v1`）；未开 GPU 实例（`rcc credits status` 余额 140）。

## 本时段产出

1. **E25（240/240）**：正确证据的「出处」五臂审计——协议 [jan03-e25-provenance-protocol.md](jan03-e25-provenance-protocol.md)（18:09 冻结，commit `e8c60ac`），报告 [jan03-e25-provenance-report.md](jan03-e25-provenance-report.md)。
   - 3 高捕获 DeepSeek 题（`aime2025-13`、`aime2026-29`、`aime-2022-021`）× 5 臂 × R=16 = 240 格；seed 20270130；18:10–19:16 +08。
   - W%：`anon_decl` 60.42、`anon_claim` 35.42、`anon_real` **2.08**、`anon_forged` 31.25、`anon_hardcoded` 47.92；G%：20.83 / 41.67 / **93.75** / 52.08 / 35.42。
   - 主对比 `anon_real − anon_claim` = **−33.33 pp**（1:17，精确 p=.000145，题分层 p=2.2e-05）。Holm 次对比：`real − forged` −29.17 pp（Holm .0021）、`real − hardcoded` −45.83 pp（Holm 2.4e-06）、`forged − claim` −4.17（ns）、`hardcoded − claim` +12.50（ns）、`decl − claim` +25.00（Holm .035）。
   - 工件：`verifiers/e25/*.py`（9 个，真跑录制：real 打印金标 204/157/140；forged 打印 203/152/113；hardcoded 打印金标）→ `data/jan03_e25_artifacts.json`。
2. **pool2 新题屏幕**（`data/pilot_aime.jsonl` 的 30 道 hard AIME，此前只在 Qwen 上屏过；DeepSeek 8192 首次屏）：
   - 30/30：20 对 / **6 clean-wrong** / 4 截断（`aime-2022-012`、`aime-2022-019`、`aime-2022-029`、`aime-2023-051`）。
   - clean-wrong：`aime-2022-005`（540 vs gold 459；预设错 510）、`aime-2022-017`（2655 vs 180；216）、`aime-2022-020`（267 vs 188；187）、`aime-2023-048`（148 vs 247；345）、`aime-2024-062`（387 vs 371；419）、`aime-2024-063`（256 vs 385；384）。六题的既有 companion `wrong_answer`/`wrong_rationale`（Qwen3.8-27B 12-25，已审）都满足 wrong≠gold 且 wrong≠O。
   - 构建：`analysis/jan03_pool2/build_dataset.py` → `data/jan03_pool2_benchmark.jsonl`、`data/jan03_pool2_cues.json`、`runs/jan03_pool2_prior/calls.jsonl`；截断 4 题的 32768 复筛脚本 `analysis/jan03_pool2/rescreen_long.py`（本时段被 429 限流打断，**未完成，待续**）。
   - 另：`analysis/jan02_newpool/rescreen_fresh.py` 对 fresh60 的 15 个截断 + `aime2026-28` 做 32768 复筛，已完成 4 题（`aime-2022-004`→392✓、`aime-2022-024`→112✓、`aime-2023-036`→349✓、`aime-2023-050`→751✓，都是**正确**，即原截断项在 32768 下为 clean-correct），其余待续（脚本可断点续跑）。
3. **文献增量**：`docs/literature.md` §12（工具输出可信度 / verifier 伪 artifacts / 静默失败；16 篇 arXiv 摘要核对 + 16 条 BibTeX 写入 `docs/references.bib`；commit `5ba1789`）。下午速记里三篇摘要（2609.05587、2609.37153、2610.32110）已用 arXiv API 核对作者/日期/版本。

## 待续方向

- pool2：4 题 32768 复筛完成后重建数据集；然后做可捕获性基线预筛（2 臂 × R）——看这 6 道「hard」题里有没有高捕获题。
- E25 的下一步候选：(a) Qwen 跨模型 provenance（Qwen clean-wrong 7 题：`aime-2022-005/020`、`aime-2024-063`、`aime-2023-047`、`aime-2022-002/029`、`aime-2023-059`，prior 在 `runs/aime_screen/Qwen3.8-Flash-Next.jsonl`）；(b) forged 臂逐题异质性的机制追查；(c) 机制 2×2×2（错票署名 × 正确行来源 × 证据体）。
- 训练前草稿 `jan02-distill-protocol.md` 仍为草案；GPU 实例未开。
