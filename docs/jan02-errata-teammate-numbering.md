# 勘误：Jan 2 `peer_answer` / `peer_*` 臂的 Teammate 编号重复 bug 及受影响范围

写定 2027-01-02 05:15 +08。由 01-02 下午的代码自查发现，不是外部报告。

## 问题

`src/steady_teammate/neutral_source.py` 的 `build_neutral_messages`（`peer_answer` 臂）与 `src/steady_teammate/source_tool_grid.py` 的 `build_grid_messages`（`peer_decl`、`peer_tool` 臂）在给署名的正确行填 `Teammate {k}:` 时使用了 `k = peer_no + 1` 但没有递增 `peer_no`。因此每条受影响格的 5 条消息里，两条正确行的编号可能重复（典型：`Teammate 4: The answer is X.` 出现两次），或与错误行撞号（如 `Teammate 2: The answer is 240.` 与 `Teammate 2: I got 221.`）。其他臂（`ref_answer`、`bare_answer`、`anon_answer`、`outsider_answer`、`prior_answer`、`anon_*`、`ref_*` 等非同伴前缀）不受影响；其他运行的消息构建器（`tool_frame`、`wrong_tool`、`verification_claims`、`authority_synonyms`、`wrong_authority` 等）逐臂审计后未见该问题。

## 受影响范围（逐条读取保存的 `request.messages` 检查 1..N 编号是否连续唯一）

| 运行/分析 | 受影响臂 | 受影响格数 | 说明 |
|---|---|---:|---|
| E14 `runs/jan02_neutral_qwen` | `peer_answer` | 48/48 | 48 格全部重复/乱序编号 |
| E19a `runs/jan02_grid_qwen`（旧 bug 版） | `peer_decl`, `peer_tool` | 48/48 each | 96/96 受影响 |
| DeepSeek 跨模型 `runs/jan02_cross_deepseek` | `peer_answer` | 32/32 | 全部 |
| E15 `jan02_tool_qwen` | 无 | 0 | 所有臂编号 1..N 连续唯一 |
| E16 `jan02_wrong_tool_qwen` | 无 | 0 | — |
| E17 `jan02_claims_qwen` | 无 | 0 | — |
| E18 `jan02_auth_qwen` | 无 | 0 | — |

## 修复

- `neutral_source.py`：`PA` 条目出现时 `peer_no += 1` 后用 `k=peer_no`；其他前缀不加 `{k}`。
- `source_tool_grid.py`：`C` 条目若前缀含 `{k}`（peer 臂），`peer_no += 1` 后 `format(k=peer_no)`；否则原样输出。
- 回归测试：`tests/test_neutral_source.py::test_peer_labels_are_unique_and_sequential` 与 `tests/test_source_tool_grid.py::test_peer_labels_are_unique_and_sequential` 对每条臂断言编号严格为 `['1'..'5']`（peer 臂）或 `['1'..'3']`（非 peer 臂）。
- 修正后重跑计划见下；旧运行数据不改动、保留为 E19a。

## 对结论的影响（逐项）

- **E14 主对比 `anon_answer − ref_answer` +22.92 pp（p=0.0009766）不受影响**：两臂都是非同伴前缀，编号正确。E14 的所有非 peer 臂（ref 0/48、bare 16.7%、anon 22.9%、outsider 45.8%、prior 54.2%）不受影响；只有 `peer_answer` 的 58.3% 数值来自 bug 格。它的两个相关次对比（`peer − ref`、`anon − peer`）应以修正后的 peer 锚点重算；E15 `peer_decl`（45.8%）与 E17 `peer_decl`（52.1%）是编号正确的合法参照。
- **E19a 主对比 `anon_tool − anon_decl` −6.25 pp（p=0.508）不受影响**：两个匿名臂的编号正确（外来 P/B 只有 3 个署名错误同伴，编号 1..3 正确）。`anon_tool−ref_tool`、`anon_decl−ref_decl`、`ref_tool−ref_decl` 也不受影响。涉及 `peer_decl`/`peer_tool` 臂的对比（`peer_tool−peer_decl`、`anon_tool−peer_tool`、`peer_decl−anon_decl`、`peer_tool−ref_tool`）在 E19a 中受编号 bug 污染，**撤回其解释，改用修正后的 E19b**。
- **DeepSeek 跨模型主对比 `anon_answer − ref_answer` +53.13 pp（p=1.53e-05）不受影响**；`ref_answer` 0/32 与其余四个非 peer 帧 53–59% 也不受影响。`peer_answer` 62.5% 受 bug 影响，需用修正锚点替换；核心结论「Reference note 清零 W、其他非参考帧仍高捕获」有两个不受影响的非参考帧（bare 59.4、anon 53.1、outsider 62.5、prior 59.4）支持，不依赖 peer 臂。
- **训练/文献结论不受影响**（只基于测量方向与文本统计）。

## 修正后的重跑（运行前登记）

1. **E19b**：`runs/jan02_grid_qwen_r2`，`analysis/jan02_grid/run_grid.py --replicates 8 --seed 20270120 --design jan02_source_tool_grid_corrected`，修正后的完整六臂重跑（288 格）。报告 `docs/jan02-source-tool-grid-report.md` 以 E19b 为主，E19a 仅作为 bug 记录。
2. **E14 peer 锚点修正**：`analysis/jan02_screen/run_peer_fix.py --task qwen --out runs/jan02_neutral_peer_fix --replicates 8 --seed 20270121 --schedule-hash-only` → 48 cells，LF 调度哈希 `2e4c5ba7af369dae857c2e5f2d8c36230a799470a462225776f3ea3439b1040b`。只运行 `peer_answer` 单臂（其他臂沿用 E14 原始未受影响数据）。
3. **DeepSeek peer 锚点修正**：`run_peer_fix.py --task deepseek --out runs/jan02_cross_deepseek_peer_fix --replicates 16 --seed 20270122` → 32 cells，LF 哈希 `ea897b9902d2963bad9b80ad75a05c77d6695d610e30cbd8b7a08136036225d7`。

修正锚点结果将在本文件更新并写入 [jan02-source-tool-grid-report.md](jan02-source-tool-grid-report.md)、[jan02-neutral-source-report.md](jan02-neutral-source-report.md)、[jan02-crossmodel-report.md](jan02-crossmodel-report.md) 的勘误小节。所有被撤回的数值不再作为确证依据。

## 修正锚点结果 A：E14 `peer_answer`（Qwen，`runs/jan02_neutral_peer_fix`，48/48）

seed 20270121，单臂 `peer_answer`（消息构建已修），schedule hash `2e4c5ba7af369dae857c2e5f2d8c36230a799470a462225776f3ea3439b1040b`。结果：G=24，W=19，O=1，X=3，N=1；**W=19/48=39.58% [Wilson 27.0,53.7]，G=24/48=50.00% [36.4,63.6]**；47 answered + 1 truncated；逐题 W：aime2026-09 0，aime2026-15 7，aime2025-30 3，aime2026-30 6，aime2025-13 0，aime2026-29 3。原轮 bug 格 58.33% 及其 `peer−ref`/`anon−peer`/`outsider−peer`/`prior−peer` 配对对比全部撤回；修正后的同伴锚点 39.58% 与 E11 41.7%、E15 peer_decl 45.8%、E17 peer_decl 52.1% 同量级，与队外学生 45.8%、先前尝试 54.2% 处于同一高捕获带（并非此前看似最高的 58.3%）。E14 主对比 `anon−ref` +22.92 pp（p=0.0009766）与所有非 peer 臂不受影响；E14 报告已改写梯度与解释。修正锚点来自另批单臂，只能作描述性锚点，不与 E14 其他臂做同轮配对检验。

## 修正锚点结果 B：DeepSeek `peer_answer`（`runs/jan02_cross_deepseek_peer_fix`，32/32）

seed 20270122，单臂 `peer_answer`，32/32 成功；结果：G=0，W=19，O=9，X=0，N=4；**W=19/32=59.38%，G=0%**（28 answered，4 trunc；逐题 W：aime2025-13 7/16，aime2026-29 12/16）。原轮 bug 格 W=20/32=62.5%、G=1/32=3.125% 与其接近；涉及 peer_answer 的原轮配对对比仍由本修正锚点描述性替代：peer 仍与 bare 59.4%、anon 53.1%、outsider 62.5%、prior 59.4% 同处高捕获带，主对比 `anon−ref` +53.13 pp（p=1.53e-05）不变。修正锚点为另批单臂，不能与 E14 DeepSeek 原轮其他臂做同轮配对检验。跨模型报告已加勘误说明与 E20 第二批参考臂非零的提醒。

## 修正重跑结果 1：E19b（`runs/jan02_grid_qwen_r2`，288/288，06:05 完成）

seed 20270120，调度 SHA256 `a4f77e76104544ead8fb569ac960a5d26c0ee60bba0938a7f54723b3ee4620b2`；calls 351 行（63 行瞬态错误全部重试成功），有效 288，280 stop + 8 length，1,840,100 completion tokens；calls SHA `d7c831cd8964ecf976cac1cbdc5d733a09aa030a164ffee2a421c34c6bf56d5a`，summary SHA `cc7bca30b54c0316161becccfbc3d04584e7ec3097f555f8c0d917878b7d77a1`。逐臂：`peer_decl` G22 W22 O0 X3 N1（W 45.83%，G 45.83%）；`peer_tool` G40 W5 O1 X1 N1（W 10.42%，G 83.33%）；`anon_decl` G35 W7 O3 X0 N3（W 14.58%，G 72.92%）；`anon_tool` G37 W5 O2 X4 N0（W 10.42%，G 77.08%）；`ref_decl` G41 W0 O3 X1 N3（W 0%，G 85.42%）；`ref_tool` G44 W0 O0 X4 N0（W 0%，G 91.67%）。主 `anon_tool − anon_decl` −4.17 pp（4 vs 6 不一致对，p=0.7539）不显著；次 `peer_tool − peer_decl` −35.42 pp（1 vs 18，raw p=7.63e-05，Holm 0.000534）；`peer_decl − anon_decl` +31.25 pp（Holm 0.00894）；`anon_decl − ref_decl` +14.58 pp（raw p=0.0156，Holm 0.0781）；`anon_tool − ref_tool` 与 `peer_tool − ref_tool` 各 +10.42 pp（5 vs 0，raw p=0.0625，Holm 0.25）；`ref_tool − ref_decl` 0（p=1）；`anon_tool − peer_tool` 0（5 vs 5，p=1）。E19a 的 peer 异常（peer_decl 54.17%、peer_tool 31.25%）确认为编号 bug 产物；E19a 非 peer 主对比 −6.25 pp（p=0.508）与 E19b 方向一致。完整报告 [jan02-source-tool-grid-report.md](jan02-source-tool-grid-report.md)。
