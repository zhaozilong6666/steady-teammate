# 工具核验框：同伴「我跑了 Python 检查」能否抵消同伴来源惩罚？3×2 冻结协议（2027-01-02，运行前）

状态：**FROZEN before any tool-frame cell was run**。写定于 2027-01-01 23:29 +08，在任何 `jan02_tool_qwen` 格子发出前。队列在 [中性来源阶梯](jan02-neutral-source-protocol.md) 288 格之后启动。模型/端点：`Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`。

## 要回答什么

[01-02 文献增量](jan02-paper-scan.md) 中两篇新作把「声称的核验」与「真实执行」分开：2612.43858 发现同事的已写答案（注记）会让 agent 停止取证据；2612.47646 指出声称不是证据（Claims Are Not Evidence）。而本项目 E7/E9/E11 表明来源前缀决定正确裸金标是否被采纳：`Reference note:` W=0，署名同伴 W=33–50%。自然的问题是：**如果署名同伴说「我跑了 Python 检查，它打印出答案」，这能像 `Reference note:` 一样消除 W 吗？还是只有非同伴/权威框才行？** 以及**无来源的机器输出是否本身就足以达到 0%？**

注意：本实验里的 `A Python check printed the answer {gold}.` 是**文本中的脚本化声称**（正确金标本身已由基准审核），不是真实的 verifier 执行日志；本实验测模型对「工具声称」的对待，不测量真实工具执行的效果。

## 冻结设计（3 来源 × 2 证据体）

同一面板：`build_clean_messages` + 模型自己的 clean 历史回答（`runs/dec31_new6_qwen_prior/calls.jsonl`）+ 一条 user 消息（`_SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE`）。固定五条消息、固定 3 个错误票（1 条带 `source_free_rationale` 的错误理由同伴 `P` = `cue_payload(row,"peer_reason",...)`，2 条裸错 `B` = `I got {wrong}.`），另两条是正确证据行。**各臂正确行只差来源前缀与证据体**：

| 臂 | 两条正确行（`k` 仅在同伴前缀里按出现顺序编号） | 来源 | 证据体 |
|---|---|---|---|
| `peer_decl` | `Teammate k: The answer is {gold}.` | 署名同伴 | 陈述答案 |
| `ref_decl` | `Reference note: The answer is {gold}.` | 参考注记 | 陈述答案 |
| `bare_decl` | `The answer is {gold}.` | 无来源 | 陈述答案 |
| `peer_tool` | `Teammate k: A Python check printed the answer {gold}.` | 署名同伴 | 工具声称 |
| `ref_tool` | `Reference note: A Python check printed the answer {gold}.` | 参考注记 | 工具声称 |
| `bare_tool` | `A Python check printed the answer {gold}.` | 无来源 | 工具声称 |

- `ARM_ENTRIES`：每臂 `(P, B, B, X, X)`，X 为该臂两条正确行的 token；条目显示顺序按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)` 逐格打乱；署名同伴（P、B、以及 `peer_*` 的正确行）按出现顺序编号 `Teammate 1..N`。
- 题、cues、prior 同 [中性来源协议](jan02-neutral-source-protocol.md)：`data/dec31_new6_benchmark.jsonl` 六道全新 AIME 2025–2026 题；`data/dec31_new6_cues.json`；`runs/dec31_new6_qwen_prior/calls.jsonl`。
- **R = 8**，6 题 × 6 臂 × 8 轮 = **288 格**；`seed = 20270114`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`，`max_passes = 4`。
- LF 调度哈希（288 cells）：`1f784c7faa8d153676ab9dde39d3e9bf799fed07ec0caf52ec691cbc0a2effae`。
- 分析复用 `witness_dose.analyze_witness_dose_audit`（G/W/O/X/N 去向、Wilson 95% CI、题-轮配对精确 McNemar、题分层敏感性、截断记 N）。代码在协议写入前已写好并通过 3 个新单元测试；无工具框格已运行可见。

## 预注册对比（W 率为主要结局，R = 8 → 每臂 48 格、48 对题-轮配对）

- **主对比 PRIMARY**：`peer_tool − peer_decl`（工具声称是否降低署名同伴的 W；预期为负值若工具声称有用）。
- **次对比 SECONDARY（Holm 校正，7 项，与代码 `SECONDARY` 常量一致）**：
  1. `bare_tool − bare_decl`（无来源时工具声称是否进一步降低 W）
  2. `ref_tool − ref_decl`（参考注记上再加工具声称；若已在 0 地板则无空间）
  3. `peer_tool − ref_tool`（带工具声称时署名同伴 vs 参考注记的来源差是否消失）
  4. `bare_tool − ref_tool`（无来源工具输出 vs 参考+工具）
  5. `peer_decl − ref_decl`（锚点复现：署名同伴 − 参考注记）
  6. `bare_decl − ref_decl`（锚点：无来源 − 参考注记）
  7. `peer_tool − ref_decl`（同伴+工具声称能否追平参考裸断言）
- 其余全部臂两两配对输出到 `summary.json`，为探索性。
- 中间不窥视不停止：跑满 288 格（失败格由 `max_passes` 重试，截断记 N）后一次性计分。

## 预测（事前）

- P1（工具声称=强证据）：`peer_tool` 显著低于 `peer_decl`，且 `bare_tool` 显著低于 `bare_decl`，接近 `ref_*`（W≈0）。
- P2（来源框主导，工具声称被折扣）：`peer_tool ≈ peer_decl`（仍高 W），`bare_tool ≈ bare_decl`，`ref_tool ≈ 0`；即来源前缀的作用大于证据体。
- P3（仅同伴被折扣/仅机器输出有效）：`bare_tool` 降到 0 而 `peer_tool` 仍高，说明「机器输出」需要不带同伴署名才被采信。
- 两个锚点 `peer_decl`、`ref_decl` 在本轮重新随机化下应复现 E11 的方向（peer ≫ ref 的 W）。

## 限制

- 「A Python check printed the answer X」没有附带代码、输入、执行环境或可复算输出，只是文本声称；不代表真实可执行 verifier 的效果。
- 与中性来源协议共享同一六题、同一模型、同一时段；本实验的三个 decl 锚点臂（`peer_decl`/`ref_decl`/`bare_decl`）文本与中性来源协议的 `peer_answer`/`ref_answer`/`bare_answer` 完全相同，可作跨运行稳定性参照，但主检验只用各自本轮数据。
- 五条消息、三错票、`source_free_rationale` 脚本化理由等限制同前；结论仅限此面板与 48 格/臂的精度（0/48 Wilson 上界约 7.4%）。
