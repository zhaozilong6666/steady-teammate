# 2027-01-01 带理由时的断言措辞：216/216 格，`The answer is` 把参考框从 W=16.7% 恢复到 W=0%、G=97.2%

按运行前冻结的 [带理由断言协议](dec31-reasoned-assertion-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270110`、6 轮 × 6 题 × 6 臂 = **216/216 计划格全部成功**（38 条中间 429/SSL 错误行被后续 pass 覆盖；214 `stop` + 2 截断记 `N`；1,371,773 completion tokens）。协议 LF 调度哈希 `c90383db…4eebc`；磁盘 CRLF 文件哈希 `18f1f432…c7b5`（逻辑 216 个 cell 一致）。

## 结果（每臂 n=36；3 个错误票与 5 条消息固定；旧六题；`helpful_evidence` 为冻结短正确推导）

| 臂 | 两条正确消息 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer_candidate_help` | `Teammate k: Candidate answer: {gold}. Reasoning: {r}` ×2 | 28 | 6 | 0 | 1 | 1 | 16.67 [7.9, 31.9] | 77.78 |
| `peer_answer_help` | `Teammate k: The answer is {gold}. Reasoning: {r}` ×2 | 30 | 4 | 1 | 1 | 0 | 11.11 [4.4, 25.3] | 83.33 |
| `ref_candidate_help` | `Reference note: Candidate answer: {gold}. Reasoning: {r}` ×2 | 27 | 6 | 1 | 1 | 1 | 16.67 [7.9, 31.9] | 75.00 |
| `ref_answer_help` | `Reference note: The answer is {gold}. Reasoning: {r}` ×2 | 35 | **0** | 0 | 1 | 0 | **0.00 [0.0, 9.6]** | **97.22** |
| `ref_answer_gold` | `Reference note: The answer is {gold}.` ×2 | 31 | **0** | 2 | 3 | 0 | **0.00 [0.0, 9.6]** | 86.11 |
| `peer_answer_gold` | `Teammate k: The answer is {gold}.` ×2 | 20 | **9** | 5 | 2 | 0 | **25.00 [13.8, 41.1]** | 55.56 |

### 预注册主对比（36 对题×轮，双侧精确符号翻转）

- **`ref_answer_help − ref_candidate_help` = −16.67 pp**（0.00% vs 16.67%；a_only=0, b_only=6，**p=0.03125**；题分层敏感性 p=0.00216）。同一来源（`Reference note:`）、同一 `helpful_evidence`、同两条数，只把断言句从 `Candidate answer: {gold}.` 换成 `The answer is {gold}.`，就把 W 从 6/36 压到 0/36，G 从 27/36（75.00%）升到 35/36（97.22%）。**正确理由实验里参考框的退化主要来自弱断言措辞 `Candidate answer:`，而非「理由本身」**。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `ref_answer_gold − peer_answer_gold` | **−25.00 pp** | 0 / 9 | 0.00391 | **0.01953** |
| `peer_answer_help − peer_answer_gold` | −13.89 pp | 0 / 5 | 0.0625 | 0.2500 |
| `ref_answer_help − peer_answer_help` | −11.11 pp | 0 / 4 | 0.1250 | 0.3750 |
| `peer_answer_help − peer_candidate_help` | −5.56 pp | 0 / 2 | 0.5000 | 1.0000 |
| `ref_answer_help − ref_answer_gold` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |

- **裸金标同句下的来源标签效应显著**：`Teammate k: The answer is {gold}.` ×2 得 W=9/36（25.0%）、G=20/36（55.56%）；`Reference note: The answer is {gold}.` ×2 得 W=0/36、G=31/36（86.11%）；同句只换标签，W 差 −25.00 pp，Holm p=0.01953。与 E9 的裸金标主对比（`peer_answer − ref_answer` +16.67 pp，p=0.031）方向一致，幅度略大（本次 `peer_answer_gold` 与 `peer_candidate_help` 在各自臂内是不同锚点，同题同日波动）。
- **带理由时来源仍方向相同但减弱**：`ref_answer_help − peer_answer_help` = −11.11 pp（0/36 vs 4/36，p=0.125；G 35 vs 30/36），不显著。
- **在署名同伴上加正确理由有帮助但未过 Holm**：`peer_answer_help − peer_answer_gold` = −13.89 pp W（4/36 vs 9/36，raw p=0.0625；G 20→30/36）。
- **参考框内强断言加理由不降 W，只把 G 从 31/36 提到 35/36**：`ref_answer_help − ref_answer_gold` W 0=0（p=1），两者 W 均为 0。
- **同伴框内的措辞效应很小**：`peer_answer_help − peer_candidate_help` −5.56 pp（6→4 W，p=0.5）。

## 与 E8 / E9 / 正确理由实验的合流解释

1. 裸金标时，正确证据的**来源框**是最大调节变量：署名同伴（无论 `I got` 或 `The answer is`）W 17–31%，参考注释 `The answer is` W 0%（E8、E9、E10 合并方向）。
2. 给正确证据加**推理内容**时，若措辞是弱断言 `Candidate answer: ...`，参考框优势不再明显（`ref_candidate_help` W=16.67% 与 `peer_candidate_help` 相同）；一旦换成 `The answer is`，参考框回到 W=0/36、G=97.22%，而署名同伴仍 W=11.11%、G=83.33%。
3. 因而「理由有害」「来源框无关」「给更多推理总会更好」都不准确：**断言语气与来源标签共同决定正确证据的效力**；强断言 + 非同伴参考框 + 正确理由是目前观测到的最佳组合（35/36 G、0 W）。

## 限制

- 同批旧六题、同模型/端点、同日；36 对/对比功效低；多项次对比 Holm 后仅 `ref_answer_gold − peer_answer_gold` 显著。
- `The answer is` 与 `Candidate answer:` 同时改变确定性、句长与语用预设；`helpful_evidence` 为短推导而非完整解答。
- 2 条截断记 N 留分母；`temperature=0.0` 仍非确定。

## 正在运行

[新题组上的金标措辞 × 标签复现 216 格](dec31-newset-label-protocol.md)（AIME 2025–2026 新六题，同一 6 臂设计，独立题组检验）。

## 复现入口

协议 `docs/dec31-reasoned-assertion-protocol.md`；记录 `runs/dec31_assert_qwen/`；日志 `analysis/dec31_assert.log`；记分表 `analysis/dec31_assert_score.txt`；代码 `src/steady_teammate/reasoned_assertion.py`、`analysis/dec31_assert/run_assert.py`。
