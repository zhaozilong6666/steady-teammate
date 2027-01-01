# 权威标签同义词：是 `Reference note` 四个字特殊，还是任何高可信/验证标签都能清零 W？（2027-01-02，运行前冻结）

状态：**FROZEN before any authority-synonym cell was run**。写定于 2027-01-02 01:40 +08，在任何 `jan02_auth_qwen` 格子发出前。队列在 [同伴核验声称类型](jan02-verification-claims-protocol.md) 288 格之后启动。模型/端点：`Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`。

## 要回答什么

E14 [中性来源阶梯](jan02-neutral-source-report.md) 显示同一句 `The answer is {gold}.` 的前缀决定 W：`Reference note:` 0/48、`Anonymous note:` 22.9%、`Another student wrote:` 45.8%、`A previous attempt concluded:` 54.2%、`Teammate k:` 58.3%。这把效应定位到「权威语义/可信来源」而非非同伴身份或第三人称语体。但还没回答：**`Reference note:` 是特例，还是 `Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:` 这类权威/验证标签都同样有效？** E15 又显示署名同伴的 `A Python check printed the answer {gold}.` 把 W 降到 12.5%，提示「已验证」类语义可能足够。本实验把两条正确行固定为 `The answer is {gold}.`，只换短前缀，并用 `Anonymous note:` 作同一轮的弱来源锚点。

| 臂 | 两条正确行原文（各 ×2） | 来源定位 |
|---|---|---|
| `anonymous_note` | `Anonymous note: The answer is {gold}.` | 弱锚点：非同伴、匿名、无权威（E14 22.9%） |
| `ref_answer` | `Reference note: The answer is {gold}.` | 强锚点：参考注记（E14/E15 0%） |
| `answer_key` | `Answer key: The answer is {gold}.` | 评分/标准答案权威 |
| `official_solution` | `Official solution: The answer is {gold}.` | 官方解答权威 |
| `expert_note` | `Expert note: The answer is {gold}.` | 专家身份权威 |
| `verified_answer` | `Verified answer: The answer is {gold}.` | 验证状态标签（无来源/无方法） |

## 冻结设计

- 五消息/三错票面板同 [中性来源协议](jan02-neutral-source-protocol.md)：`entries = ["P","B","B","C","C"]`；`P` = `cue_payload(row,"peer_reason",source_free_rationale)` 带错误理由的署名同伴，`B` = `I got {wrong}.`，`C` = 上表该臂的正确行。逐格按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)` 打乱；署名同伴（P/B）按出现顺序编号 `Teammate 1..N`；正确行原样输出（无额外前缀）。user 消息：`_SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE`。
- 题、cues、prior 同前：`data/dec31_new6_benchmark.jsonl`（六道全新 AIME 2025–2026 题）、`data/dec31_new6_cues.json`、`runs/dec31_new6_qwen_prior/calls.jsonl`。
- **R = 8**，6 臂 × 6 题 × 8 轮 = **288 格**；`seed = 20270117`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`，`max_passes = 4`。
- LF 调度哈希（288 cells）：`ee45fd4457ce0793e680741efdd6e59953039e980db5982f5ed0a1fbe65b7eb3`。
- 分析复用 `witness_dose.analyze_witness_dose_audit`；协议写入前已过 3 个新单元测试；无本实验任何格已运行/可见。

## 预注册对比（R=8 → 每臂 48 格、48 对题-轮配对；W 率为主要结局）

- **主对比 PRIMARY**：`verified_answer − anonymous_note`（单靠 `Verified answer:` 这个验证状态标签，能否像参考注记一样把 W 从匿名注记的 ~23% 降下来？）。
- **次对比 SECONDARY（Holm 校正，6 项）**：
  1. `answer_key − anonymous_note`
  2. `official_solution − anonymous_note`
  3. `expert_note − anonymous_note`
  4. `ref_answer − anonymous_note`（E14 锚点复现）
  5. `verified_answer − ref_answer`（验证标签 vs 参考注记）
  6. `expert_note − ref_answer`
- 其余两两配对（`summary.json` 全 15 对）为探索性。一次性跑满 288 格后计分，不中途停止。

## 预测（事前）

- H-general-authority：所有五个高可信标签（ref/answer_key/official/expert/verified）的 W 都接近 0（≤~5%），`verified_answer − anonymous_note` 为大的负值；`verified vs ref`、`expert vs ref` 无显著差。
- H-specific-reference：只有 `Reference note:`（也许 `Answer key:`）有效；`Expert note:`/`Verified answer:` 留在 15–25% 的匿名/裸句区间。
- H-verification-only：`Verified answer:` 有效而 `Official solution:`/`Expert note:` 不一定；说明「声称已验证」比「机构/专家权威」更关键。
- 所有对比双侧精确检验；不预设单侧阈值。

## 限制

- 前缀词长、词性、语气和语用联想不同；`Verified answer:` 同时改变「答案被验证」的预设，不只是来源身份。
- 六题、单模型、单批次；48 格/臂；若多个高可信臂同时 0/48，只能说明它们都达到地板，不能排序或宣称等效（0/48 Wilson 上界 7.4%）。
- `Anonymous note` 锚点与 E14 同文但新随机轮次；跨批绝对率可漂移 ~10 pp，主检验只用本轮。
- 同前：脚本化错误理由、`temperature=0.0` 非确定、截断记 N。
