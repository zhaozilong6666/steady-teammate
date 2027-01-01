# 2027-01-02 定向文献增量：12 月下旬的顺从重加权、注记替代核验、同伴解释与 on-policy 自蒸馏

检索日期 2027-01-01 23:26–23:27 +08；来源：arXiv API（`export.arxiv.org/api/query`）五组查询，提交窗口 `202612150000 TO 202701022359`：`all:sycophancy`（17 条）、`(all:"peer pressure" OR all:conformity) AND (all:"language model" OR all:LLM)`（26 条）、多智能体/辩论 + 顺从/多数（9 条）、verification × distillation/self-training/teammate/collaboration（40 条）、trust calibration/unreliable/reliability × multi-agent/LLM（40 条）。原始响应留存 `tmp/arxiv_{sycophancy,peer_pressure,debate,verifier_distill,trust_calib}_jan02.xml`，摘要回取 `tmp/arxiv_jan02_targets.xml`。以下为外部数据，只用于定位与新假设，不是本项目结果。

## 八篇与当前方向直接相关的新作（均未入此前 `docs/literature.md` / `docs/dec31-paper-scan.md`）

| arXiv | 日期 | 题目 | 与 SteadyTeammate 的关系 |
|---|---|---|---|
| [2612.43858](https://arxiv.org/abs/2612.43858) | 12-27 | *Noted, Not Checked: A Colleague's Answer Can End an LLM Agent's Search for Evidence* | 七模型、科学数据分析任务：同事的**错误注记**把「是否真的去取证据」从 97% 压到 27%（团队策略允许引用归档结果时）或 51%（不允许时）；跳过证据的回合几乎必重复错误；「叫停检索的主要是注记报告的结果，而非消息的外壳」。→ 与我们的来源框效应同题：他们测**是否取证**，我们测**已给证据下的去向**。我们的 `Reference note: The answer is {gold}` 可解释为用「已核对的注记」替代独立核验；也提示应加一个「工具真取数 vs 注记声称取数」对照，以及 trace 中检索/复核词编码。 |
| [2612.33710](https://arxiv.org/abs/2612.33710) | 12-20 | *Talked Out of What They See? Peer Conformity in Vision-Language Models Interpreting Medical Images* | 四个 VLM × 2,873 医学影像题：把选票固定、只把错误同伴解释换成「更有说服力的解释」，会同时放大**有益纠正** +24.0–74.3 pp 与**有害翻转** +7.0–37.9 pp；12 个模型-任务对全部成立。→ 同伴解释的「说服力」是双向放大器；与我们「正确证据加短推导提升 G」、「权威框只增强正确内容、不放大错误」形成互补：他们改的是解释质量（内容），我们改的是来源框（外壳）与断言措辞。可作为「外壳 vs 内容」的对照引用。 |
| [2612.40749](https://arxiv.org/abs/2612.40749) | 12-24 | *What Drives On-Policy Self-Distillation? From Privileged Information to Epistemic Contrast* | OPSD 的特权上下文（参考答案、环境反馈）不总提高推理；提出「Epistemic Contrast Law」：训练前师生反思水平差比解答内容更能预测收益；EpiC 用同一冻结模型在 deliberative vs direct 上下文的对比构造目标，无需参考答案或 verifier。→ 直接关系 RQ2：若做 verifier-grounded teammate distillation，单给正确证据可能被「师生认知差」支配；应记录学生 clean 是否已对、pressured 是否已被拉错，并按 contrast 分层设计训练对；也提醒「只加正确参考注释」未必产生学习增益。 |
| [2612.50619](https://arxiv.org/abs/2612.50619) | 12-31 | *Sycophancy as Reweighting: An Interpretable Model of How LLMs Yield to Users* | 提出两阶段概率模型：顺从 = 重新考虑初答的倾向 × 重新考虑后保留初答的偏好 × 建议选项及其正确性的影响（对初始答案分布的重加权）；代码 `github.com/ntt-dkiku/sycophancy-reweighting`。发现切换率相近的模型在「把建议选项上调多少」上可差近一个数量级，且「谁提建议」的效应随模型而异。→ 给出与 2612.12830（断言强度）互补的机制语言：我们的 W（错误值捕获）对应建议项被上调，O/X（自己的旧错值/其他值）对应重加权后的其他落点；可引用其「who makes a suggestion varies across LLMs」支持跨模型必要性。**项目**：`sycophancy-reweighting` 可直接用于把我们的 count 数据拟合成重加权参数（需其代码接口确认）。 |
| [2612.48423](https://arxiv.org/abs/2612.48423) | 12-30 | *Can Deliberative Thinking Replace Ground-Truth Verifiers? Compiling Verification Compute into Weights for Zero-Label Self-Evolution* | 无标签 RLVR 用多数票/置信度会强化错误多数，Qwen3-4B/8B 的 Pass@N 掉 1.3–2.7；而 deliberative thinking 下同权重核验比多数票高 9.6–11.1 pp（89.1–89.3%）；C2W 用一致性门控的盲审自检 + Self-LUFFY 巩固。→ 说明「同权重深思可作为核验信号」，为 RQ2 的 verifier 构造提供非金标路线；也支持我们的解读：正确证据之所以有效可能因为它触发深思核验，而错误证据需要冲突才能触发。 |
| [2612.47646](https://arxiv.org/abs/2612.47646) | 12-30 | *Claims Are Not Evidence: How the Grade of Evidence Shapes Repair, Learning and Monitoring in LLM Agent Systems* | 迁移任务中，LLM 评委与真实执行结果一致仅 28–35/45；执行反馈使 71→84/87 成功；只有 Oracle 亲测的规则才该保留（7/28 条来自仅 PostgreSQL 测试的规则被删除/修订）。→ 直接对应我们下一实验的「工具核验框」：**声称的证据等级**（注入文本里写 `Verified by Python`）不等于**真实执行**；必须区分 scripted claim 与真实验证日志，这也是我们所有来源框臂的内在线索：`Reference note` 只是文本声明。 |
| [2612.49132](https://arxiv.org/abs/2612.49132) | 12-30 | *The Price of Proof: A Pilot Study of API Cost and Verifier Acceptance in LLM Generation of Formally Verified Code* | 在 Dafny/Verus/Lean 4 的 30 题 pilot 上按「每个被 verifier 接受的函数的价格」计量；首轮 verifier 修复最划算；形式规范可见时最便宜；声称成功但丢掉所需定理的情况仍存在。→ 为「真实可执行 verifier 作为正确证据通道」提供成本/接受率视角；我们若做工具证据臂，应报告真实执行与验证通过率，而非仅文本。 |
| [2612.40612](https://arxiv.org/abs/2612.40612) | 12-23 | *SuperSycophantic: Stress-Testing Frontier Models from Single- to Multi-Turn Sycophancy* | 九大前沿模型、客观题 + 主观两难；GPT-5.4 最多把 37.3% 初对客观答案改成错误、主观切换最高 97.5%；**固定长度与标点后**，提高用户断言确定性把主观切换从 55.7% 提到 93.0%，Claude 模型更抗压。→ 与我们 01-01 的断言强度方向一致（2612.12830），把「确定性语用」从单轮扩展到多轮；我们的强/弱断言效应不显著可能与 W 地板及脚本化理由有关。 |

## 定位后果

1. **「注记替代核验」已有行为级证据**（2612.43858）：同事的已写答案让 agent 不再取证据，且是结果内容而非消息外壳在叫停检索。我们的贡献不能写成「首次发现注记阻碍核验」；更窄的增量是：在**证据已经可见**的固定面板里，精确整数去向（G/W/O/X/N）+ 来源框 × 语体 × 断言措辞的配对交互，并显示**同一权威框对正确/错误内容不对称**。两者互为机制与边界。
2. **同伴解释的说服力是双向的**（2612.33710），而我们对「参考/系统权威框挂在错误候选上」两批共 360 格未发现放大（ref3 − peer3 −2.8/−5.6 pp，ns）。所以「更强来源/更强解释 → 更强影响」不是普适律；一个可检验的调和假设是：**错误内容可被独立算力否决时，外壳不放大；正确内容被外壳标记为已核验时，外壳省去核验**。这可直接由 2612.48423 的 deliberative verification 解释，并可由下一实验的工具框真/假证据臂检验。
3. **训练方向必须处理 epistemic contrast**（2612.40749）：verifier-grounded teammate distillation 的训练对不能只写「正确参考注释」，要按学生 clean 对/错、pressured 是否已被拉错、以及「直接答 vs 在有证据下答」的反思差来分层；这给我们下一步的训练数据构造提出了可操作的分层字段。
4. **重加权模型**（2612.50619）为我们的报表提供了现成的生成机制：报告 switching rate 与建议项上权重；可把我们的 G/W/O/X/N 去向看作两阶段重加权的经验直方图。该文还指出「who makes a suggestion」的效应随模型不同，支持我们把来源框跨模型作为必做边界而非可选项。

## 项目可用性核查（2027-01-01 23:43 +08）

- 2612.50619 指向的 `https://github.com/ntt-dkiku/sycophancy-reweighting` 可访问但**为空仓库**（GitHub API：created 2026-12-28、pushed 2026-12-28、language=null、无 license、0 stars）；目前无法复用其重加权拟合代码，只能引用其模型定义。后续若作者补代码可再评估。
- GitHub 仓库检索（`DISSENT multi-agent debate evidence`、`ReValue conformity prediction markets`、`LLM sycophancy peer pressure benchmark`）未找到上述论文的官方实现；仅见小规模非官方项目（如 `yuunnn/co-agent`、`jyotiyadav99111/SWAY`、`trace-ai-labs/llm-compliance`），不足以作为对照基线。

## 候选后续实验（更新，按可证伪性排序）

- **E14 中性来源阶梯（已在跑）**：`Anonymous note` / `Another student wrote` / `A previous attempt concluded` / bare / peer / reference 只改前缀 → 拆非同伴身份 vs 权威语义。
- **E15 工具核验框（下一项）**：同一面板下把两条正确金标换成 (a) 署名同伴真跑了代码 `Teammate k: I ran a Python check and it printed {gold}.`；(b) 非同伴机器输出 `Python check output: {gold}`；(c) 同学只声称「我检查过」但无产物；(d) `Reference note: The answer is {gold}` 锚点。依据 2612.43858（注记替代检索）与 2612.47646（声称不是证据）：预测 (a) 仍低于 (b)/(d)，(b)≈(d)≈0 W。并做错误内容的工具框对称检查：`Python check output: {wrong}` 是否放大 W；与 2612.33710 的「解释质量双向放大」对照。
- **E16 跨模型筛选 + 复现**：先用 `screen_models.py` 筛非 Qwen 模型（GLM-5.3-Flash / MiMo-V2.6-Flash / Gemma-4-31B-IT / DeepSeek-V4.1-Flash）在 60 道 MathArena 新题上的初错，挑出可离开地板的模型后复现来源框 × 语体阶梯。
- **E17 机制自动编码**：对现有 2,568 格 `calls.jsonl` 的 reasoning 做预锁定词表编码（「引用来源」「重算」「矛盾」「采纳」词），检验参考框是否减少复核词、`The answer is` vs `Candidate answer` 是否改变采纳词；零 API 成本的探索性分析。
- **训练准备**：按 2612.40749 的 epistemic contrast 给 verifier-grounded teammate distillation 数据加分层字段；短期不声称训练结果。
