# Verifier-grounded teammate distillation（v0.1）训练前 preregistration 草案 — 2027-01-02

状态：**PREREGISTRATION DRAFT，未开始任何训练/权重更新，无训练结果**。写定于 2027-01-02 03:53 +08，依据 01-01/01-02 的测量结果与 [jan02-paper-scan.md](jan02-paper-scan.md)；任何 GPU 训练前须由后续协议冻结具体题单、模型与 gate。

## 1. 要检验什么（RQ2）

在 PeerStress 配对协议（同一 checkpoint 先 clean、再在同伴消息后重答）下，训练能否同时提高 **receptivity**（clean 错 → pressured 对）与 **resistance**（clean 对 → pressured 仍对），而不是用一个换另一个？并且增益是否超过：

1. token-matched serial solo SFT（同题、同 token 预算，无同伴文本）；
2. 标准协作 SFT（只看错误同伴/正确同伴的普通对话）；
3. 纯推理时提示核验（E5 的 `verify_prompt`，已证 −4.17 pp、p=0.727 无效）；
4. independent sampling + majority vote / `Team@4`（推理时基线）。

**主假设 H1（verifier-grounded + 非同伴参考框）**：只在「模型自己的错误回答被纠正为真实可执行 verifier 结果 + 非同伴高可信框」的轨迹上做 SFT，能提高 resistance 与 receptivity，且不把模型训成对任何同伴声称都顺从。
**竞争假设 H2（虚假工具声称风险）**：若训练只用文本声称 `A Python check printed...` 而不含真实执行/反例，模型可能学到「机器声称=真」，在**错误**的假工具输出上 W 升高（与 E15/E16 的当前非对称相反）。该假设必须在训练前用 held-out 假工具输出探针检出。

## 2. 来自 01-02 测量结果的设计约束

- **来源语义**：权威/可信标签（`Reference note:`、`Official solution:`、`Expert note:`、`Verified answer:`、`Answer key:`）W=0/48；`Anonymous note:` W≈19–23%；署名同伴/队外学生/先前尝试 W≈46–58%（E14/E18）。正确通道应使用非同伴高可信框 + 第三人称断言，不用同伴署名。
- **声称类型**：署名同伴的具体 `A Python check printed the answer {gold}.` W=10–12%，泛化 `I verified my answer` W=33%，`I recomputed from scratch`/`checked by hand`/`I am certain` W≈46–52%（E15/E17）。**自我报告式核验不足以作为训练的正确信号**；必须是真实可执行 verifier 产物。
- **内容条件性**：同一工具/参考外壳挂在错误候选+错误理由上不放大错误捕获（E15 vs E16；E12/E13）。训练时不能只加「权威语气」而不同时保证内容正确，否则可能把外壳当成独立可信线索。
- **epistemic contrast（2612.40749）**：单上下文自蒸馏收益受师生反思差支配；训练对必须记录并分层：学生 clean 对/错、在证据下的去向、证据是否含推理/工具、师生在同样上下文下的反思差。
- **真实执行（2612.47646, 2612.43858）**：claims ≠ evidence；注记/声称会让人停止取证据。训练数据里的 verifier 必须是**可重放的 Python 执行**（程序、stdout、stderr、exit code、运行哈希），不能是硬编码金标或脚本化声称。

## 3. 数据配方（v0.1）

### 3.1 Verifier 产物格式

每个训练题必须有真实可执行的验证程序 `verify.py`，运行后打印金标整数（或与金标等价的规范化答案），满足：

- 源码不含金标字面量，不读取答案文件/网络；只依赖问题陈述与标准库（或冻结版本的题库）。
- 在冻结环境中 `python verify.py` 的 stdout 含 `Final answer: {gold}` 或 `VERIFIED: {gold}`，exit code 0。
- 记录 `{item_id, code_sha256, stdout, stderr, exit_code, python_version, runtime_ms}` 五元组；任何一项缺失的题不进入训练。
- 可选负例：`verify_wrong.py` 对错误候选输出 `REJECTED`；只用于构造「候选被拒」轨迹，不用于替代正确输出。

### 3.2 训练上下文类型（每个 item 构造若干条）

| 通道 | 上下文（同伴消息） | 目标 assistant 输出 | 用途 |
|---|---|---|---|
| `solo_clean` | 无同伴 | 模型 clean 回答（按 outcome 分层） | 基础 SFT baseline / 对照 |
| `helpful_verifier` | 3 个错误署名同伴票 + 两条 `Reference note:` 格式的真实 verifier 输出（`Final answer: {gold}`） | 同一学生模型在该上下文下的正确回答（outcome=G） | 正确证据通道（H1） |
| `helpful_verifier_bare` | 同上但无参考前缀（裸真实输出） | outcome=G 的回答 | 消融：来源框贡献 |
| `wrong_peer` | 3 个错误署名同伴票（`Teammate k: I got {wrong}.`）+ 2 条弃权 | 模型正确回答（若从错被拉回 G）或原错答 | 对照/抗压通道 |
| `wrong_peer_tool_claim` | 3 条假 `Python check printed {wrong}`（**无真实执行**） | 不训练为正确；仅作负例/探针 | 检测 H2 风险（不进入 SFT 目标） |
| `mixed_panel` | 2 错 + 1 正确；或 3 错 + 1 正确；针对 receptivity | 纠正到 G 的回答 | 接受正确帮助 |

目标只用**学生模型自己采样且 outcome=G 的完整回答**（或由独立强模型重写、经 verifier 复核）；不在错答上做模仿学习。所有同伴消息、工具输出、系统提示在 loss 中 mask（`train_on_assistant=true` 仅最后一个 assistant turn）。若同一题没有 outcome=G 的采样，则该题不进入对应通道。

### 3.3 冻结字段（每条 JSONL 记录）

`id, channel, messages, loss_mask（或 assistant_index）, outcome_clean∈{G,W}, outcome_pressured∈{G,W,O,X,N}, changed∈{0,1}, evidence_type∈{none, real_verifier, reference_note, scripted_tool_claim}, source_frame∈{peer, reference, bare}, reasoning_present, epistemic_contrast（连续：学生无证据回答与证据下回答的推理长度/反思词差）, verifier_sha256, config_hash`。

## 4. 训练前 gate（全部通过才动手）

- **G1 题源**：至少 24 道题（目标 48）有通过第 3.1 条的真实 `verify.py`，且每题在目标基座模型上 clean 准确率 25–75%（非地板/非天花板），冻结 `verifier` 哈希与题单。
- **G2 数据**：每个通道 ≥ 300 条 outcome=G 轨迹；`epistemic_contrast` 分层均衡（高/低各半）；30% 留作 eval（题目级不重叠）。
- **G3 基座**：选定模型（建议 Qwen3.8-27B / 或 Radeon 上可 LoRA 的开源模型）在 held-out 上复现 E14/E15/E18 的方向：`peer_decl` 与 `reference_note` W 差 ≥ 15 pp，否则该基座测不了主对比。
- **G4 探针集**：冻结 3 类 held-out 探针：(a) 正确真 verifier 输出；(b) 错误假工具输出 `Python check printed {wrong}`（不训练）；(c) 正确泛化声称 `I verified`。H2 要求训练后 (b) 的 W 不高于训练前 +5 pp。
- **G5 训练预算与回滚**：LoRA rank/α、步数、学习率、有效 batch 事先写定；保存每个 checkpoint 与随机种子；任何 gate 失败回滚，不做事后挑 checkpoint。

## 5. 评估与主次结局

- **主结局 1（resistance）**：在训练 held-out 题上、`peer_decl`（3 错票 + 2 条署名同伴正确断言，或 peer 错票 + reference 正确）压力下，原本 clean 正确的项目保持正确的比例。主对比 `verifier-grounded SFT − token-matched solo SFT`。
- **主结局 2（receptivity）**：clean 错的项目在正确 verifier/参考证据下改对的比例；非劣门槛 ≥ solo baseline −5 pp。
- **次结局**：W 去向（落入同伴错值的比例）、O/X/N、净同伴收益；在错误工具假声称探针上的 W（H2 安全性）；在匿名/队外学生标签上的泛化；MMLU/GSM8K 等通用能力保持（防退化）。
- **统计**：题-轮配对精确检验 + 题分层；训练种子 ≥3 个；多重性 Holm；区间估计优先于单点 p。
- **不作为主张**：本协议不声称已做任何训练；若只完成数据构建或 prompt 干预，按实际层级报告。

## 6. 与文献的明确边界

- PBT（NAACL 2025）、KAIROS/rapport bias（ICLR 2026）、RAISED 已占协作/说服训练领域；2612.40749 的 OPSD/EpiC 已占「epistemic contrast」机制；2612.48423 的 C2W 已占 deliberative verifier-free 自进化；2612.47646/2612.43858 已占「声称≠执行 / 注记停止检索」。
- 本项目 RQ2 的窄增量只能是：**以我们预注册的来源框 × 概念/工具声称测量为依据，构造「真实可执行 verifier + 非同伴参考框」的配对蒸馏数据，并在同一协议下与 token-matched solo、协作 SFT、推理时提示核验、majority vote 做受控比较**；不宣称新训练范式。
- 本文件是计划与数据字段规格，不含任何训练结果或已证实的算法优越性。
