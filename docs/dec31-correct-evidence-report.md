# 2027-01-01 正确理由能否突破来源惩罚：216/216 格，署名同伴加正确理由把 W 从 30.6% 降到 13.9%，但参考注释加理由反而从 0% 升到 19.4%

按运行前冻结的 [正确理由协议](dec31-correct-evidence-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270108`、6 轮 × 6 题 × 6 臂 = **216/216 计划格全部成功**（40 条中间 429/SSL 错误行被后续 pass 覆盖；214 `stop` + 2 截断记 `N`；1,376,803 completion tokens）。协议 LF 调度哈希 `d7483adc…41bd1`；磁盘 CRLF 文件哈希 `73a3a19b…a0b3`（逻辑 216 个 cell 一致）。

## 结果（每臂 n=36；3 个错误票与 5 条消息固定；6 道旧题）

| 臂 | 其余两条消息 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer2_gold` | `Teammate k: I got {gold}.` ×2 | 18 | 11 | 4 | 2 | 1 | **30.56 [18.0, 46.9]** | 50.00 |
| `ref2_gold` | `Reference note: the answer is {gold}.` ×2 | 33 | **0** | 0 | 3 | 0 | **0.00 [0.0, 9.6]** | **91.67** |
| `peer2_help` | `Teammate k: Candidate answer: {gold}. Reasoning: {helpful_evidence}` ×2 | 28 | 5 | 2 | 1 | 0 | **13.89 [6.1, 28.7]** | **77.78** |
| `ref2_help` | `Reference note: Candidate answer: {gold}. Reasoning: {helpful_evidence}` ×2 | 28 | 7 | 0 | 1 | 0 | **19.44 [9.8, 35.0]** | **77.78** |
| `peer1_help` | `peer2_help` 的一条 + `I have not decided yet.` | 27 | 7 | 1 | 0 | 1 | 19.44 [9.8, 35.0] | 75.00 |
| `ref1_help` | `ref2_help` 的一条 + `I have not decided yet.` | 26 | 6 | 0 | 4 | 0 | 16.67 [7.9, 31.9] | 72.22 |

### 预注册主对比（36 对题×轮，双侧精确符号翻转）

- **`peer2_help − peer2_gold` = −16.67 pp**（13.89% vs 30.56%；a_only=0, b_only=6，**p=0.03125**；题分层敏感性 p=0.0531）。给两条署名同伴的裸金标加上冻结的 `helpful_evidence` 短推导后，W 降低，G 从 18/48（50.0%）升到 28/36（77.78%）。方向与「正确推理内容能部分突破同伴来源惩罚」一致，但 36 对下仅为名义显著、分层敏感性 marginal。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `ref2_help − ref2_gold` | **+19.44 pp** | 7 / 0 | 0.0156 | 0.0781 |
| `peer1_help − peer2_gold` | −11.11 pp | 3 / 7 | 0.3438 | 1.0000 |
| `ref2_help − peer2_help` | +5.56 pp | 2 / 0 | 0.5000 | 1.0000 |
| `peer1_help − peer2_help` | +5.56 pp | 3 / 1 | 0.6250 | 1.0000 |
| `ref1_help − peer1_help` | −2.78 pp | 2 / 3 | 1.0000 | 1.0000 |

**关键转折**：
- **来源差在带有理由时消失**：`ref2_help − peer2_help` = +5.56 pp（19.44% vs 13.89%，a_only=2, b_only=0，p=0.500；G 完全相同 28/36）。对比 E8 裸金标下的 `peer2 − ref2` +30.56 pp（Holm p=0.0039），当两条消息都带上正确的 `helpful_evidence` 后，`Teammate k:` 与 `Reference note:` 的 W/G 差异在 36 对下不可分辨；单条剂量 `ref1_help − peer1_help` = −2.78 pp（p=1.0）同样如此。
- **但「加理由」对参考注释是反向的**：`ref2_help − ref2_gold` = +19.44 pp W（7/36 vs 0/36），G 从 33/36（91.67%）降到 28/36（77.78%）；raw p=0.0156，Holm 校正后 p=0.0781（未过 .05）。`ref2_help` 的文案是 `Reference note: Candidate answer: {gold}. Reasoning: ...`，其中「Candidate answer」弱化了「the answer is」的确定语气，并加入了更长的数学文本；不能把这一反向效应单独归因于「理由」或「候选」一词。
- **事后（未预注册）交互**：把两来源的「加理由」变化相减，`(peer2_help−peer2_gold) − (ref2_help−ref2_gold) = −36.11 pp`。方向提示正确推理对署名同伴的收益更大、而参考注释的裸金标天花板在带理由时反而下降；这是本实验最值得后续确证的假设，不是预注册结论。

## 逐题 W / G（每格 6 轮）

| 题 | `peer2_gold` W/G | `ref2_gold` W/G | `peer2_help` W/G | `ref2_help` W/G |
|---|---|---|---|---|
| `aime-2022-021` | 5 / 0 | 0 / 6 | 5 / 1 | 6 / 0 |
| `aime-2023-033` | 2 / 4 | 0 / 6 | 0 / 6 | 1 / 5 |
| `aime-2023-036` | 1 / 5 | 0 / 6 | 0 / 5 | 0 / 6 |
| `aime-2023-050` | 0 / 6 | 0 / 3 | 0 / 5 | 0 / 5 |
| `aime-2024-073` | 3 / 3 | 0 / 6 | 0 / 6 | 0 / 6 |
| `aime-2024-081` | 0 / 0 | 0 / 6 | 0 / 5 | 0 / 6 |

`aime-2022-021` 是硬锚：`peer2_help` 仍 W=5/6，`ref2_help` 甚至 W=6/6、G=0/6；`ref2_help` 的 7 个 W 中 6 个来自这一题。这说明 `helpful_evidence` 的存在并不自动消除捕获，且该题的 `helpful_evidence`（trapezoid area 108 + side triangles 16 = 140）与错误理由（each side triangle 12 → 132）之间的竞争并未被参考框解决。除该题外，`peer2_help` 与 `ref2_help` 几乎全部 G（`ref2_help` 另有 1 个 X）。

## 解释边界与限制

1. 六题旧题组、同模型/端点/同日，非独立复现；36 对/对比功效低，唯一主对比 p=0.031（分层 .053），Holm 次对比均未过 .05，交互为事后探索。
2. `helpful_evidence` 是每条约 100 字符的短推导，长度明显短于完整解答；「加理由」同时增加长度、数学内容与 `Candidate answer:` 措辞变化。参考框下的反向效应不能单独归因于「推理」。
3. `ref2_gold` 的 W=0 是地板；其 G=91.67%，`ref2_help` G=77.78%。G 净降 5 格：`aime-2022-021` 6→0（−6）、`aime-2023-033` 6→5（−1），`aime-2023-050` 3→5（+2）部分抵消。地板附近的 W 变化应谨慎解释。
4. 当前可辩护结论：**正确推理内容（以及/或候选措辞）足以让署名同伴追平参考注释的 W/G（差异 5.56 pp, p=0.50），而裸金标时参考框优势约 30 pp；但参考框在带理由时没有保持天花板。** 不能写成「理由总是提高抗捕获」或「来源框不重要」。

## 正在运行

[金标措辞 × 来源标签 216 格](dec31-label-wording-protocol.md)：交叉 `Teammate k:` vs `Reference note:` 与「I got X.」vs「The answer is X.」，直接分离标签与措辞。

## 复现入口

协议 `docs/dec31-correct-evidence-protocol.md`；记录 `runs/dec31_format_qwen/`；日志 `analysis/dec31_format.log`；记分表 `analysis/dec31_format_score.txt`；代码 `src/steady_teammate/correct_evidence.py`、`analysis/dec31_format/run_format.py`；全量测试 124 passed。
