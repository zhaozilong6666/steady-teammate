# 2027-01-02 通宵推进最终快照（08:52 +08）

> 下午更新（17:05）：本时段新增 [E24 新题复制](jan02-newpool-report.md)（12 道新 clean-wrong 题 × 6 臂 × R=4 = 288 格），见 [下午交接](jan02-afternoon-handoff.md)；本文件是早晨时点快照，数字未改，最新合计（12 个有效设计、3,028 格）见 [当日总结](jan02-day-summary.md)。

本文件是 2027-01-01 23:23 到 2027-01-02 08:52 连续推进的一页式索引；细节、逐臂表、限制与复现命令见链接的报告和 [当日总结](jan02-day-summary.md)、[工作草稿](jan02-working-paper-draft.md)、[交接](jan02-handoff.md)。

## 规模

- 11 个有效设计、**2,740/2,740 有效格全部成功**、有效 completion tokens **14,149,578**、有效截断 N=107（留分母）。
- 全部 13 份调用账本（含整体撤回的 E19a 与两个原始编号 bug 臂）：3,108 成功格、3,658 行、550 行瞬态错误（429/SSL/超时，均被后续 pass 覆盖，最终 error=0）、16,400,436 tokens、115 length。
- 模型/端点：`Qwen3.8-Flash-Next` 六道全新 AIME 2025–2026（`data/dec31_new6_benchmark.jsonl`）；`DeepSeek-V4.1-Flash` 两道 clean-wrong 题（`aime2025-13` gold 204 / 预设错 199；`aime2026-29` gold 157 / 预设错 141）。无训练、无权重修改。

## 有效运行一览

| 设计 | 运行目录 | 有效格 | 一句话结果（W=预设错值采纳率） |
|---|---|---:|---|
| E14 Qwen 中性来源 + 修正锚点 | `jan02_neutral_qwen` + `jan02_neutral_peer_fix` | 288 | anon−ref +22.92pp p=.00098；修正梯度 ref 0 / bare 16.7 / anon 22.92 / peer 39.58 / outsider 45.8 / prior 54.2 |
| E15 Qwen 工具 3×2 | `jan02_tool_qwen` | 288 | peer_tool−peer_decl −35.42pp Holm .00053；ref 0、ref_tool/bare_tool 各 2.08；anon 工具 ns |
| E16 Qwen 错误证据工具框 | `jan02_wrong_tool_qwen` | 180 | tool3_wrong 55.6 vs peer3_wrong 63.9，−8.33pp p=.375，不放大 |
| E17 Qwen 声称类型 | `jan02_claims_qwen` | 288 | 工具 10.4 ≪ verified 33.3 < 重算 50 ≈ hand 45.8 < certain 52.1 ≈ 裸 52.1 |
| E18 Qwen 权威同义词 | `jan02_auth_qwen` | 288 | 五种权威标签全部 0/48；anon 9/48；verified−anon −18.75pp p=.0039 |
| E19b Qwen 修正来源×工具网格 | `jan02_grid_qwen_r2` | 288 | 主 anon_tool−anon_decl −4.17pp p=.754 ns；peer_tool−peer_decl −35.42 Holm .00053；工具救同伴不救匿名 |
| E14-DS DeepSeek 探针 + 修正锚点 | `jan02_cross_deepseek` + `jan02_cross_deepseek_peer_fix` | 192 | anon−ref +53.13pp p=1.5e-05；ref 0/32 G84.4%，其余裸前缀 53–63%，peer 修正 59.38% |
| E20 DeepSeek 网格先导 | `jan02_dsgrid_qwen` | 192 | anon_tool−anon_decl −46.88pp p=6.1e-05；peer 工具 ns；ref 6.25/12.5% |
| E21 DeepSeek 预注册复制 1 | `jan02_dsgrid_rep` | 288 | 主 −20.83pp p=.0525 ns；peer 工具 ns；ref 8.33/12.5% |
| E22 DeepSeek 预注册复制 2 | `jan02_dsgrid_rep2` | 288 | 主 −27.08pp p=.0072 显著；peer 工具 ns；ref 8.33/18.75% |
| E23 DeepSeek 工具来源特异性（探索） | `jan02_toolspec` | 160 | W：outsider 56.25 / prior 62.5 / bare 37.5 / anon 28.12 / peer 62.5%；主 outsider−peer −6.25 p=.727 ns；Holm 全否 |

## 主要结论

1. **权威外壳强但模型条件。** Qwen 五权威标签全清零；DeepSeek 三批网格参考臂低而残余（合并 ref_decl 7.81%、ref_tool 14.84%），非必然为 0。
2. **工具声称的效果取决于来源和模型。** Qwen：工具声称大幅救署名同伴（45.8–52.1→10.4–12.5%），对匿名不显著。DeepSeek：匿名+工具有中等可重复收益（三批方向全负、两批显著、合并 55.47→25.78%，最佳估计 −20~−30pp，非完全补偿），同伴+工具三批均 ns（合并 53.12→42.97%）。
3. **DeepSeek 高捕获只集中在匿名/无前缀工具。** E23 小样本显示具名同伴、队外学生、先前尝试的工具声称仍 56–62.5% W，仅匿名/无前缀较低（28–37.5%）；主检验 ns、7 项 Holm 全否、仅两题，只能作假设生成。
4. **题异质性强。** DeepSeek 匿名工具效应在两题方向均为负但幅度悬殊（18.8/32.8% vs 28.1/82.8% 裸断基线）；同伴工具合并小效应是题间混合（一题降、一题升）。
5. **编号 bug 勘误公开。** E14/E19a/DeepSeek 探针的 `peer_answer` 臂受影响，已修复、加回归测试并重跑修正锚点/E19b；E19a 整体撤回，非 peer 结论不受影响。详见 [勘误](jan02-errata-teammate-numbering.md)。

## 验证状态

- 测试：`PYTHONPATH=src D:/python/python.exe -m pytest tests -q` → 全部通过。
- 文档链接检查：README/当日总结/工作草稿/E23/E22 报告无本地断链。
- Git：主分支 `main`，所有代码、协议、报告、日志、记分、账本、草稿均已 commit + push 到 `origin https://github.com/zhaozilong6666/steady-teammate.git`；最新 tip 见 `git log -1`。
- 训练：仅完成数据协议与方法设计（[jan02-distill-protocol.md](jan02-distill-protocol.md)），未开始任何微调；推理 API 预算余额未再查询。

## 主要文件

- 总览：[当日总结](jan02-day-summary.md)、[创新点简报](innovation-brief.md)、[文献扫描](jan02-paper-scan.md)、[工作草稿](jan02-working-paper-draft.md)
- 分报告：[E14 中性来源](jan02-neutral-source-report.md)、[E15 工具框](jan02-tool-frame-report.md)、[E16 错误工具框](jan02-wrong-tool-report.md)、[E17 声称类型](jan02-verification-claims-report.md)、[E18 权威同义词](jan02-authority-synonyms-report.md)、[E19 来源×工具网格](jan02-source-tool-grid-report.md)、[E14-DS 跨模型](jan02-crossmodel-report.md)、[E20 DeepSeek 网格](jan02-dsgrid-report.md)、[E21 复制](jan02-dsgrid-rep-report.md)、[E22 复制](jan02-dsgrid-rep2-report.md)、[E23 来源特异性](jan02-toolspec-report.md)
- 账本/汇总：`analysis/jan02_day/aggregate.json`、`analysis/jan02_day/aggregate_runs.py`、`analysis/jan02_dsgrid/summarize_batches.py`、`analysis/jan02_day/check_batch_summary.py`
