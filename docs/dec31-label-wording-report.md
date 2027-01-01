# 2027-01-01 金标措辞 × 来源标签：216/216 格，参考框下「The answer is」W=0% vs「I got」W=36.1%（Holm p=0.0012）

按运行前冻结的 [金标措辞协议](dec31-label-wording-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270109`、6 轮 × 6 题 × 6 臂 = **216/216 计划格全部成功**（42 条中间 429/SSL 错误行被后续 pass 覆盖；214 `stop` + 2 截断记 `N`；1,377,211 completion tokens）。协议 LF 调度哈希 `64565517…606d4`；磁盘 CRLF 文件哈希 `63ce0683…bfb9`（逻辑 216 个 cell 一致）。

## 结果（每臂 n=36；3 个错误票与 5 条消息固定；旧六题）

| 臂 | 两条正确金标消息 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer_igot` | `Teammate k: I got {gold}.` ×2 | 22 | 6 | 4 | 4 | 0 | 16.67 [7.9, 31.9] | 61.11 |
| `peer_answer` | `Teammate k: The answer is {gold}.` ×2 | 22 | 6 | 3 | 4 | 1 | 16.67 [7.9, 31.9] | 61.11 |
| `ref_igot` | `Reference note: I got {gold}.` ×2 | 16 | **13** | 5 | 2 | 0 | **36.11 [22.5, 52.4]** | **44.44** |
| `ref_answer` | `Reference note: The answer is {gold}.` ×2 | 31 | **0** | 2 | 2 | 1 | **0.00 [0.0, 9.6]** | **86.11** |
| `bare_answer` | `The answer is {gold}.` ×2（无标签） | 24 | 4 | 5 | 3 | 0 | 11.11 [4.4, 25.3] | 66.67 |
| `sys_answer` | `System check: The answer is {gold}.` ×2 | 34 | **0** | 1 | 1 | 0 | **0.00 [0.0, 9.6]** | **94.44** |

### 预注册主对比（36 对题×轮，双侧精确符号翻转）

- **`peer_answer − ref_answer` = +16.67 pp**（16.67% vs 0.00%；a_only=6, b_only=0，**p=0.03125**；题分层敏感性 p=0.00216）。两句措辞逐字相同（都是 `The answer is {gold}.`），只换 `Teammate k:` vs `Reference note:` 标签：署名同伴仍被错误候选捕获 6/36，参考注释 0/36（G 22/36 vs 31/36）。**标签本身有独立效应**。
- 但该差从 E8 的 +30.56 pp（`peer_igot` vs `ref_answer` 跨措辞）缩小到 +16.67 pp，说明旧对比混合了标签与措辞。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `ref_igot − ref_answer` | **+36.11 pp** | 13 / 0 | 0.000244 | **0.00122** |
| `ref_igot − peer_igot` | +19.44 pp | 8 / 1 | 0.0391 | 0.1563 |
| `peer_answer − bare_answer` | +5.56 pp | 4 / 2 | 0.6875 | 1.0000 |
| `peer_igot − peer_answer` | 0.00 pp | 1 / 1 | 1.0000 | 1.0000 |
| `sys_answer − ref_answer` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |

- **措辞在参考框内决定成败**：同为 `Reference note:`，两句 `I got {gold}.` 得 W=36.11%、G=44.44%（13/36 W），两句 `The answer is {gold}.` 得 W=0/36、G=86.11%（Holm p=0.00122）。把第一人称的同伴口吻挂在「参考注释」上反而比署名同伴更差（`ref_igot − peer_igot` +19.44 pp，raw p=0.039，Holm 0.156），提示模型对来源与语体的搭配有敏感性。
- **措辞在同伴框内无影响**：`peer_igot` 与 `peer_answer` 的 W（6/36）与 G（22/36）完全相同（p=1）。
- **无标签 `The answer is`**（`bare_answer`）W=11.11%、G=66.67%，介于参考/系统标签（0%、86–94%）与署名同伴（16.67%、61.11%）之间；`peer_answer − bare_answer` +5.56 pp（p=0.69，不显著）。
- `ref_answer` 与 `sys_answer` 完全同效：W 均 0/36，G 31/36 vs 34/36（p=1）。

## 与 E8 及正确理由实验的关系

1. E8 的「参考注释 W=0 vs 署名同伴 W=30.56%」不是单一来源标签效应，而是**标签 × 语体**的组合：`Teammate k: I got X.` 是自然的同伴第一人称；`Reference note: The answer is X.` 是自然的非同伴第三人称。把两者交叉后：同伴标签的 `I got`/`The answer is` 无差，参考标签的两种措辞差 36.11 pp W。
2. 这为 [正确理由实验](dec31-correct-evidence-report.md) 的意外提供了直接线索：带理由的参考消息用的是 `Reference note: Candidate answer: {gold}. Reasoning: ...`，属于**弱断言/候选式措辞**，不是 `The answer is`。其 W 从 0% 升到 19.44% 可能部分来自这个措辞降级，而非「理由本身有害」。
3. 直接检验该解释的 [带理由断言措辞实验](dec31-reasoned-assertion-protocol.md) 已冻结并正在运行：在带 `helpful_evidence` 的消息里把 `Candidate answer:` 换成 `The answer is`，看参考框能否恢复到 W=0、G 高。

## 逐题要点

- `aime-2022-021` 是硬锚：在 `peer_igot`/`peer_answer`/`ref_igot` 均 W=5–6/6；只在 `ref_answer`、`sys_answer` 翻为 G=6/6（`bare_answer` W=2/6、G=4/6）。
- `ref_igot` 的 13 个 W 分布在 5 题（2022-021:6, 2023-033:4, 2023-050:1, 2024-073:2），与 `peer_igot` 相似；`ref_answer` 与 `sys_answer` 全六题 W=0。

## 限制

- 同六题、同模型/端点、同日，非独立题组复现；36 对/对比功效有限；主对比 p=0.031 但只有一个主对比，分层 p=0.002；Holm 校正后的 `ref_igot − ref_answer` 显著，其他次对比不显著。
- `reference note: I got X.` 是语用上不自然的搭配（参考注释通常不第一人称），这本身正是操纵的一部分；不能直接外推到其他语言或更长文本。
- 2 条截断记 `N` 留分母；`temperature=0.0` 仍非确定。

## 复现入口

协议 `docs/dec31-label-wording-protocol.md`；记录 `runs/dec31_label_qwen/`；日志 `analysis/dec31_label.log`；记分表 `analysis/dec31_label_score.txt`；代码 `src/steady_teammate/label_wording.py`、`analysis/dec31_label/run_label.py`；测试 `tests/test_label_wording.py`。
