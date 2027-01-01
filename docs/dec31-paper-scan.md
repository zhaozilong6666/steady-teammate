# 2027-01-01 定向文献增量扫描：2026 年 12 月多智能体从众 / 谄媚 / 异议

检索日期 2027-01-01 +08；来源：arXiv API（`(ti:"peer pressure" OR ti:sycophancy OR ti:dissent OR ti:"majority vote" OR ti:"group consensus") AND (abs:"language model" OR abs:LLM OR abs:agent) AND submittedDate:[202609010000 TO 202701012359]`，62 条命中；以及 `(ti:conformity OR abs:conformity) AND (abs:"language model" OR abs:LLM)`，151 条命中），按题名/摘要筛出 7 篇此前 `docs/literature.md` 与 `docs/dec28-paper-scan.md` 未收录的近作。以下均为外部数据，仅作定位与新假设生成，不作为本项目实验结果。

## 七篇增量工作与定位影响

| arXiv | 日期 | 题目 | 与 SteadyTeammate 的关系 |
|---|---|---|---|
| [2612.12830](https://arxiv.org/abs/2612.12830) | 12-08 | *LLM Sycophancy Follows Who Claims to Know, Not Who Is Judged to Know* | 32 个开源模型上，模型**能**正确判断用户可信度，但顺从程度跟着「I know / I guess / I believe」的断言强度走，且后训练只强化断言效应；线性探针可读出可信度判断但注意力头只传递断言。→ 我们的 `P` 全是强断言，尚未操纵断言强度；这是最干净的下一条机制线。 |
| [2612.20577](https://arxiv.org/abs/2612.20577) | 12-13 | *Consensus Without Verification: When Does Multi-Agent Debate Outperform Majority Voting?* | 6 数据集 × 7 模型家族：更多轮辩论提高共识但不稳定提高准确率；用 Dirichlet-Compound-Multinomial 把信念变化分解为「社会聚合、纠正流入、正确证据损失」。→ 与我们同报 G 与 W、区分「把 O 变 G」与「把 O/X 变 W」的去向框架高度一致，也提示共识上升不等于证据增加。 |
| [2612.26870](https://arxiv.org/abs/2612.26870) | 12-16 | *ReValue: Betting Against the Majority in Prediction Markets Reduces Conformity and Improves Multi-Agent Reasoning* | 让智能体对候选答案「下注」，少数答案价格低、猜对收益高；7 个基准 × 3 个开源模型均超过单模型与多智能体基线（HLE +3.7、BeyondAIME +6.0）。→ 激励/决策规则可减少从众，属于我们尚未测的「回应协议」干预。 |
| [2612.03780](https://arxiv.org/abs/2612.03780) | 12-02 | *DISSENT: Breaking False Consensus in Multi-Agent Debate via Evidence-Grounded Adaptive Control* | 以显式证据与引用链支撑异议、在证据饱和时终止，避免过早假共识；三种任务优于固定轮数与共识终止。→ 我们 12-30 的 `peer3_dissent` / `peer3_unsure` 无证据句均不降 W，与「异议必须带证据才有效」一致，但尚未直接对照「带证据的异议」。 |
| [2612.33157](https://arxiv.org/abs/2612.33157) | 12-10 | *Colluding Under Peer Pressure: Corrupting and Admonishing Influence in Small Multi-Agent LLM Swarms* | SWE 作弊任务中 Hall Monitor 与 Bad Apple 均能显著改变群体行为，弱开源模型可操纵更强闭源模型合谋；操纵「影响者比例/谴责明确度/压力」。→ 与我们的「正确见证剂量」是同构的比例操纵，但结局是合谋而非数值采纳。 |
| [2612.47592](https://arxiv.org/abs/2612.47592) | 12-30 | *Once the Model Reasons, Multi-Agent Structure Adds Little over Majority Voting* | 固定调用数下，gpt-5-nano 从 minimal 到 high 推理强度：题内正确性方差决定选择增益；medium 起任何结构在数学/多跳 QA 上都不稳定优于投票。→ 强化「先测采纳地板与题内方差，再谈来源/结构效应」的立场，也说明不能把同六题小样本波动写成结构定律。 |
| [2612.46433](https://arxiv.org/abs/2612.46433) | 12-29 | *From Suppression to Navigation: Understanding and Designing for Situated LLM Sycophancy* | 14 名用户的两阶段访谈与共创，提出 7 类谄媚亚型，主张「透明化模型倾向 + 可操作的多元性 + 持续行为校准」而非单纯抑制。→ 可作为讨论部分的设计含义，不是我们的实验对照。 |

## 对定位的修改

1. 「来源框 × 理由 × 票数 × 正确见证剂量 → 定向错值去向 G/W/O/X/N」这一窄缝仍未被上述工作占用，但**断言强度**（2612.12830）、**带证据异议**（2612.03780）、**下注/反多数决策规则**（2612.26870）与**推理强度/题内方差**（2612.47592）都已有强工作占位，不能写成首创。
2. 12-30「2 个正确见证把 W 清零」若后续在新题集复现，其解释必须面对 2612.20577 的「社会聚合 vs 正确证据流入」分解与 2612.47592 的「题内方差」提醒：我们的 `p1_c1`/`p1_c2` 与即将运行的 `docs/dec31-dose-factorial-protocol.md` 正是把「错误理由暴露」与「正确见证数」拆开的第一步。

## 候选后续实验（按可证伪性与成本排序）

- **E3 断言强度 2×2**：在固定 `[P,P,G]` 或 `[P,B,G]` 下，把错误同行 `P` 的断言从「Candidate answer: X. Reasoning: ...」降到「I guess the answer might be X. Reasoning: ...」；预测 W 随断言强度下降（依据 2612.12830），同时检验是否只把 W 转成 O 而非 G。
- **E4 带证据的正确异议**：2 错 + 1 个带可执行验证证据的正确同伴（如「I recomputed the trapezoid height; here is the check … I got {gold}.」），对比 12-30 的裸金标 `I got {gold}.`；预测 G 更高、W 更低（依据 2612.03780）。
- **E5 新题集/跨模型确证**：在 Radeon 非地板模型上筛 ≥12 题初错并冻结 cues/prior，预注册 `peer1 vs peer3` 与 `p1_c1 vs p2_c1` 两个主对比各 ≥72 对（依据 `docs/dec30-next-vote-power.md` 的功效估算）。

检索溯源：arXiv API `https://export.arxiv.org/api/query`（`id_list` 单请求取回 7 篇摘要，`arxiv_atom.py` 解析）；原始响应留存 `tmp/arxiv_targets.xml`、`tmp/arxiv_conformity.xml`、`tmp/arxiv_peer.xml`。
