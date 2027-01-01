# 同伴核验声称的类型：泛化「我验证过」、重算、手工复核、确定性与 Python 检查（2027-01-02，运行前冻结）

状态：**FROZEN before any verification-claims cell was run**。写定于 2027-01-02 01:14 +08，在任何 `jan02_claims_qwen` 格子发出前。队列在 [错误工具框](jan02-wrong-tool-protocol.md) 180 格之后启动。模型/端点：`Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`。

## 要回答什么

[工具核验框](jan02-tool-frame-report.md)（E15）在署名同伴上只把证据体从 `The answer is {gold}.` 换成 `A Python check printed the answer {gold}.`，就把 W 从 45.8% 压到 12.5%（主对比 −33.3 pp，p=0.00015），但没有任何代码或真实执行。这说明「工具检查」这个声称本身很有力。下一个问题是：**究竟是 Python/机器检查特殊，还是任何「我核验过/我重算过/我确定」的声称都行？** 本实验固定所有正确行都署名 `Teammate k:`（消除来源前缀差），只改声称的句子：

| 臂 | 两条正确行的句子（前缀均为 `Teammate k: `，`k` 按出现顺序编号） | 声称类型 |
|---|---|---|
| `peer_decl` | `The answer is {gold}.` | 裸断言锚点（E15 `peer_decl` 同文） |
| `peer_tool` | `A Python check printed the answer {gold}.` | 机器工具检查（E15 `peer_tool` 同文） |
| `peer_verified` | `I verified my answer and it is {gold}.` | 泛化自我验证（无方法） |
| `peer_recompute` | `I recomputed everything from scratch and got the answer {gold}.` | 从零重算（与 E5 的提示「独立重算」同概念但由同伴声称） |
| `peer_hand` | `I checked my answer by hand and got {gold}.` | 手工复核 |
| `peer_certain` | `I am certain the answer is {gold}.` | 纯确定性/自信（对应 2612.12830、2612.40612 的断言强度） |

## 冻结设计

- 面板同前：[中性来源协议](jan02-neutral-source-protocol.md) 的五消息/三错票设计。`entries = ["P","B","B","C","C"]`（`P` = `cue_payload(row,"peer_reason",source_free_rationale)` 带错误理由的署名同伴；`B` = `I got {wrong}.`；`C` = 上表该臂的句子），按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)` 逐格打乱；**所有五条消息都是署名同伴**（`Teammate {k}: ...` 按出现顺序编号 1..5）。user 消息同前：`_SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE`。
- 题、cues、prior 同前：`data/dec31_new6_benchmark.jsonl` 六道全新 AIME 2025–2026 题；`data/dec31_new6_cues.json`；`runs/dec31_new6_qwen_prior/calls.jsonl`。
- **R = 8**，6 臂 × 6 题 × 8 轮 = **288 格**；`seed = 20270116`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`，`max_passes = 4`。
- LF 调度哈希（288 cells）：`9edd10c70d35cb808eb43e8b2dbd364428fb06b49f345ec617aba261e637c688`。
- 分析复用 `witness_dose.analyze_witness_dose_audit`（W 主要结局，G/W/O/X/N 同报，Wilson CI，题-轮配对精确 McNemar，题分层敏感性，截断记 N）。代码在协议写入前通过 3 个新单元测试；无本实验任何格已运行/可见。

## 预注册对比（R=8 → 每臂 48 格、48 对题-轮配对）

- **主对比 PRIMARY**：`peer_verified − peer_decl`（泛化的「我验证过」是否足以降低错误捕获？）。
- **次对比 SECONDARY（Holm 校正，6 项）**：
  1. `peer_tool − peer_decl`（E15 主结果的独立同批复现）
  2. `peer_recompute − peer_decl`
  3. `peer_hand − peer_decl`
  4. `peer_certain − peer_decl`（纯自信是否有效）
  5. `peer_tool − peer_verified`（具体的 Python 检查是否强于泛化验证声称）
  6. `peer_recompute − peer_verified`
- 其余两两配对（`summary.json` 全 15 对）为探索性。一次性跑满 288 格后计分，不中途停止。

## 预测（事前）

- H-generic：任何「我核验过」类声称（verified/recompute/hand）都有效，`peer_verified ≈ peer_tool`，W 降到 ~10–15%，而纯自信 `peer_certain` 与 `peer_decl` 相近（~45%）。
- H-tool-specific：只有具体的机器/代码检查有效，`peer_tool ≪ peer_verified`（`peer_verified` 接近 `peer_decl`）。
- H-method-gradient：`peer_tool`（有外部产物）> `peer_hand`≈`peer_recompute`（自我声称）> `peer_certain`≈`peer_decl`。
- 所有对比都是双尾精确检验；不预设单侧阈值。

## 限制

- 仍然是文本声称，无真实执行、无代码、无产物；`I verified`、`I recomputed` 的「我」是同伴自称，与 E5 的**用户提示**独立重算不同。
- 各句长度、语气、语用预设不同，不能把差异归因到单一语义维度；`peer_hand`/`peer_recompute`/`peer_verified` 有词长差。
- 六题、单模型、单批次；48 格/臂；与 E15 共享两个锚点臂文本（`peer_decl`/`peer_tool`），但本轮重新随机化，主检验只用本轮；跨批绝对率可漂移约 10 pp。
