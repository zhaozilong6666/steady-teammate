# 2027-01-02 通宵推进交接（写定 08:13 +08）

> 下午更新（17:05）：本时段新增 [E24 新题复制](jan02-newpool-report.md)（12 道新 clean-wrong 题 × 6 臂 × R=4 = 288 格），见 [下午交接](jan02-afternoon-handoff.md)；本文件是早晨时点快照，数字未改，最新合计（12 个有效设计、3,028 格）见 [当日总结](jan02-day-summary.md)。

## 当前状态

- 目标：接续 01-02 凌晨会话，继续推进到 09:00，不中断，成果上传 GitHub。
- 仓库：`D:\steady-teammate`，remote `origin https://github.com/zhaozilong6666/steady-teammate.git`，主分支 `main`。本时段所有提交均已 push，最新见 `git log --oneline`（E22 与逐题合并后最新提交 `b11ae46`，随后还会有本交接提交）。
- 总账（`analysis/jan02_day/aggregate.json`）：**11 个有效设计、2,740/2,740 有效格、14,149,578 valid completion tokens、有效 N=107**（含 08:14–08:49 新增 E23 工具来源特异性 160 格）。含撤回的 bug 运行 E19a 与两个原始 bug 臂的 13 份 `calls.jsonl`：3,108 成功格、3,658 行、550 瞬态错误行（全部重试覆盖，最终 error=0）、16,400,436 completion tokens、115 length。`runs/` 原始账本本地保留、不入库；协议/报告/日志/记分表/摘要入库。全套 148 tests 通过。

## 10 个有效设计一览

| 实验 | 运行目录 | 格数 | 核心结果 |
|---|---|---:|---|
| E14 中性来源 + 修正锚点 | `jan02_neutral_qwen` + `jan02_neutral_peer_fix` | 288 | 主 anon−ref +22.92 pp p=0.000977；修正梯度 Reference0/bare16.7/anon22.9/peer39.58(修正锚点)/outsider45.8/prior54.2 |
| E15 工具框 3×2 Qwen | `jan02_tool_qwen` | 288 | peer_decl45.83→peer_tool10.42%（−35.42pp Holm .00053）；ref0/ref_tool2.1/bare_tool2.1% |
| E16 错误证据工具框 | `jan02_wrong_tool_qwen` | 180 | tool3_wrong55.6 vs peer3_wrong63.9，主−8.33pp p=.375；Holm全1.0，不放大错误捕获 |
| E17 声称类型 | `jan02_claims_qwen` | 288 | 工具10.4% ≪ 泛化verified33.3% > 重算50/hand45.8/certain52.1≈裸52.1 |
| E18 权威同义词 | `jan02_auth_qwen` | 288 | 五权威全0/48，anon9/48；主verified−anon −18.75pp p=.0039，Holm .0234 |
| E19b Qwen 来源×工具网格（修正重跑） | `jan02_grid_qwen_r2` | 288 | 主anon_tool−anon_decl −4.17pp p=.754 ns；peer_tool−peer_decl −35.42 Holm .00053；工具臂peer=anon=5/48(10.42%) vs ref_tool0 raw .0625 Holm .25 |
| E14 DeepSeek 探针 + 修正锚点 | `jan02_cross_deepseek` + `jan02_cross_deepseek_peer_fix` | 192 | 主anon−ref +53.13pp p=1.53e-05；ref提问0/32 G84.4%；peer修正59.38%，其他裸前缀53–63% |
| E20 DeepSeek 网格先导 | `jan02_dsgrid_qwen` | 192 | 主anon_tool−anon_decl −46.88pp p=6.1e-05；peer_tool−peer_decl −18.75 ns；ref_decl6.25%/ref_tool12.5% |
| E21 DeepSeek 第一预注册复制 | `jan02_dsgrid_rep` | 288 | 主−20.83pp p=.05248 ns(分层.0494)；peer_tool−peer_decl −2.08 p=1；ref8.33/12.5% |
| E22 DeepSeek 第二预注册复制 | `jan02_dsgrid_rep2` | 288 | 主−27.08pp p=.00720 显著(分层.00725)；peer_tool−peer_decl −12.5 p=.307 ns；ref8.33/18.75% |

| E23 DeepSeek 工具来源特异性（探索性） | `jan02_toolspec` | 160 | outsider_tool 56.25% / prior_tool 62.5% / bare_tool 37.5% / anon_tool 28.12% / peer_tool 62.5% W；主 outsider−peer −6.25pp p=.727 ns；Holm 全不显著；仅匿名/无前缀较低，具名他人工具仍高捕获 |

撤回：E19a `jan02_grid_qwen`（288 格，peer_decl/peer_tool 编号 bug 全部作废；非 peer 主对比 −6.25pp p=.508 与 E19b 同向）。

## 三批 DeepSeek 网格描述性合并（E20+E21+E22；同两题、同 prior、同 preset wrong，不同 seed/R；n=128/臂，不正式合并检验）

W% / G%：peer_decl 53.12 / 4.69；peer_tool 42.97 / 21.09；anon_decl 55.47 / 20.31；anon_tool **25.78 / 35.94**；ref_decl **7.81 / 66.41**；ref_tool **14.84 / 54.69**。主对比三批：−46.88 (p=6.1e-05)、−20.83 (p=.0525)、−27.08 (p=.0072)，方向全负、两批单独显著、一批边缘；最佳估计约 −20 到 −30 pp 的中等部分补偿，仍高于参考 7.8–14.8%，G 仍低；O（保持自己旧错值）合计 18.8–35.9%。peer 工具三批均 ns（−18.75/−2.08/−12.50），无稳定 W 收益。探索性逐题合并见 `analysis/jan02_dsgrid/batch_summary.txt`：效应强题异质，item13 同伴工具点估计反升、anon 工具 G 反降；item29 工具效应大。**跨模型对照**：Qwen 上工具救署名同伴（强显著）、匿名 ns；DeepSeek 三批上工具对匿名有中等可重复收益、对署名同伴无可靠效应。两模型题数/批数/R 不同，无正式 model×frame 交互，探索性。

## 关键文件

- 导航与综合：`docs/jan02-day-summary.md`（最新总表与解释）、`docs/jan02-working-paper-draft.md`（08:12 内部论文草稿，已含逐题合并）、`docs/innovation-brief.md` §15–§17、`README.md` 顶部/清单/Jan 2 段落、`docs/jan02-errata-teammate-numbering.md`。
- 各协议/报告：`docs/jan02-{neutral-source,tool-frame,wrong-tool,verification-claims,authority-synonyms,crossmodel,source-tool-grid,dsgrid,dsgrid-rep,dsgrid-rep2}-protocol.md` 与 `-report.md`。
- 新代码：`src/steady_teammate/source_tool_grid.py`（修复 Teammate 编号：C 条目 `{k}` 先递增再格式化；`neutral_source.py` 同修）；`analysis/jan02_{grid,dsgrid}/run_*.py`、`analysis/jan02_screen/{run_peer_fix,audit_labels}.py`、`analysis/jan02_day/aggregate_runs.py`、`analysis/jan02_dsgrid/summarize_batches.py`（输出 `batch_summary.txt`）；测试 `tests/test_source_tool_grid.py`、`tests/test_neutral_source.py` 含标签唯一连续回归。`PYTHONPATH=src D:/python/python.exe -m pytest tests -q` → 148 passed。
- 日志/记分：`analysis/jan02_grid_r2.log`/`_score.txt`、`analysis/jan02_dsgrid{,_rep,_rep2}.log`/`_score.txt`、`analysis/jan02_peer_fix_{qwen,deepseek}.log`、`analysis/jan02_day/aggregate.json`、`analysis/jan02_dsgrid/batch_summary.txt`。
- 外部数据：AMD Radeon key 本地 `~/.cache/steadyteammate_radeon_key`；模型默认 Qwen3.8-Flash-Next（六题）/DeepSeek-V4.1-Flash（两题）。`runs/` 不入库但本地完整。

## 尚未做 / 下一步

1. 新题集 ≥12 道 DeepSeek clean-wrong（或换更短思考模型）打破两题限制；正式 model×frame 交互与预注册等效界值。
2. 真实 Python 执行产物 vs 脚本声称（当前全为文本声称）：同轮对照与假验证日志。
3. 机制：为何 DeepSeek 署名同伴工具几乎无效而匿名有中等收益；错误票署名/正确行身份同源异源 2×2；O 去向（W 降部分流入 O）。
4. `verifier-grounded teammate distillation`（`docs/jan02-distill-protocol.md`）尚未训练；需在真实 verifier 产物与 Qwen/DeepSeek 两基座前置测量后执行。
5. 对 E14/E18/E19b Qwen 网格做 R 更高或新题复制（目前 Qwen 网格仅一批 R=8，n=48/臂）。

## 维护提示

- 曾出现的笔误已修：E20–E22 预设错 aime2025-13 是 **199**（gold204），154 是 DeepSeek 自己 clean 错值 O；aime2026-29 预设错 141，DeepSeek clean 错值 27。协议/报告有勘误注。
- E14 原轮 peer_answer 58.3% 已撤回，修正锚点 **39.58% W / G50%**；DeepSeek 探针原 peer 62.5% 已撤回，修正 **59.38% W / G0%**。其他报告正文已加顶部勘误，`docs/innovation-brief.md` §14 保留历史快照但有版本说明，勿把它当最新。
- 当前仓库 working tree 应为 clean；若继续实验，新运行用新 `--out` 目录和新 seed，先写冻结协议并预约 `--schedule-hash-only`，结束后 `aggregate_runs.py` 更新总账并 push。
