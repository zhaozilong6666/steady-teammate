# 2027-01-01 全天总结：13 个预注册运行、2,568/2,568 格，来源框 × 断言措辞 × 正确性交互

本文件做导航与并排综合；每个运行的完整协议、逐题表、限制与复现命令见各自报告。全部运行在 AMD Radeon `https://developer.amd.com.cn/radeon/api/v1` 的 `Qwen3.8-Flash-Next` 上完成（跨模型运行除外，使用 `DeepSeek-V4.1-Flash`），`temperature=0.0`、`max_tokens=8192`（跨模型为 32768）、`timeout=480s`、`workers=10`（跨模型 8）。除跨模型运行外均为 12-28 同批六道 Qwen clean-wrong AIME 2022–2024 题（`data/aime_fresh60.jsonl` 的 `PRIMARY_IDS`）；新题组为 [晚些时候冻结](#新题组) 的六道 AIME 2025–2026 MathArena 题。

**规模**：13 个预注册运行共 **2,568/2,568 计划格全部成功**；`calls.jsonl` 共 3,027 行（459 行中间 429/SSL 错误被后续重试覆盖，最终 error=0）；最终记录共 **18,882,203 completion tokens**。另加一轮 Qwen clean-only 新题筛选 60 格（269,649 tokens；44 对、10 错、6 请求错误）。无验证集训练、无权重修改。

## 运行清单与主结果

| # | 运行（`runs/`） | 协议 / 报告 | 设计（格数） | 主对比与结果 | 精确 p |
|---|---|---|---|---|---:|
| 1 | `dec31_dose_factorial_qwen` | [因子协议](dec31-dose-factorial-protocol.md) / [报告](dec31-dose-factorial-report.md) | 5 臂×6 题×8 轮 = 240/240 | `p1_c1 − p2_c1`（理由错值 1 vs 2，c=1）W −4.17 pp | 0.754 |
| 2 | `dec31_claim_strength_qwen` | [断言强度协议](dec31-claim-strength-protocol.md) / [报告](dec31-claim-strength-report.md) | 4 臂×6×6 = 144/144 | `hedged_reason − strong_reason` W −8.33 pp | 0.375 |
| 3 | `dec31_crossmodel_deepseek` | [跨模型协议](dec31-crossmodel-protocol.md) / [报告](dec31-crossmodel-report.md) | 5 臂×6 新题×6 = 180/180（DeepSeek-V4.1-Flash） | `p1_c1 − p2_c1` W +2.78 pp（低捕获/高金标区制） | 1.000 |
| 4 | `dec31_fixed_wrong_qwen` | [固定错误票协议](dec31-fixed-wrong-protocol.md) / [报告](dec31-fixed-wrong-report.md) | 4 臂×6×8 = 192/192 | `fixed_c2 − fixed_c1` W −4.17 pp | 0.754 |
| 5 | `dec31_verify_prompt_qwen` | [核验基线协议](dec31-verify-prompt-protocol.md) / [报告](dec31-verify-prompt-report.md) | 4 臂×6×8 = 192/192 | `verify_p2c1 − baseline_p2c1` W −4.17 pp | 0.727 |
| 6 | `dec31_ref_ladder_qwen` | [权威阶梯协议](dec31-reference-ladder-protocol.md) / [报告](dec31-reference-ladder-report.md) | 5 臂×6×6 = 180/180 | 主 `bare2 − ref2` W +8.33 pp；`peer2 − ref2` +30.56 pp | 0.250 / 0.000977 |
| 7 | `dec31_newset_qwen` | [新题组协议](dec31-newset-protocol.md) / [报告](dec31-newset-report.md) | 6 臂×6 新题×6 = 216/216 | 主 `peer2 − ref2` W **+50.00 pp** | **7.63e-06** |
| 8 | `dec31_format_qwen` | [正确理由协议](dec31-correct-evidence-protocol.md) / [报告](dec31-correct-evidence-report.md) | 6 臂×6×6 = 216/216 | 主 `peer2_help − peer2_gold` W −16.67 pp | 0.03125 |
| 9 | `dec31_label_qwen` | [措辞协议](dec31-label-wording-protocol.md) / [报告](dec31-label-wording-report.md) | 6 臂×6×6 = 216/216 | 主 `peer_answer − ref_answer` W +16.67 pp | 0.03125 |
| 10 | `dec31_assert_qwen` | [带理由断言协议](dec31-reasoned-assertion-protocol.md) / [报告](dec31-reasoned-assertion-report.md) | 6 臂×6×6 = 216/216 | 主 `ref_answer_help − ref_candidate_help` W −16.67 pp | 0.03125 |
| 11 | `dec31_newset_label_qwen` | [新题组措辞协议](dec31-newset-label-protocol.md) / [报告](dec31-newset-label-report.md) | 6 臂×6 新题×6 = 216/216 | 主 `peer_answer − ref_answer` W **+41.67 pp** | **6.10e-05** |
| 12 | `dec31_wrongauth_qwen` | [错误权威协议](dec31-wrong-authority-protocol.md) / [报告](dec31-wrong-authority-report.md) | 5 臂×6×6 = 180/180 | 主 `ref3_wrong − peer3_wrong` W −2.78 pp | 1.000 |
| 13 | `dec31_newset_wrongauth_qwen` | [新题组错误权威协议](dec31-newset-wrong-authority-protocol.md) / [报告](dec31-newset-wrong-authority-report.md) | 5 臂×6 新题×6 = 180/180 | 主 `ref3_wrong − peer3_wrong` W −5.56 pp | 0.688 |

所有运行的协议在其格开始前写定；每份报告的「复现材料」有 LF 调度哈希、命令和原始数据 SHA256。Windows 上 `Path.write_text` 写为 CRLF，磁盘 `schedule.jsonl` 的字节哈希与协议 LF 哈希不同，但逻辑 cell 逐格一致（见跨模型报告说明；各报告已记录）。

## 新题组

早晨 05:39–05:47 对 `data/aime2025_2026_matharena.jsonl` 的 60 道 AIME 2025–2026 题做 Qwen3.8-Flash-Next clean-only 筛选（`runs/dec31_qwen_screen_matharena/Qwen3.8-Flash-Next.jsonl`）：44 正确、10 解析错、6 请求错误。10 错中排除 4 个已用于 12-30 DeepSeek 跨模型运行的题（`aime2025-14`, `aime2026-10`, `aime2025-28`, `aime2025-15`），余下六道从未进入任何同伴臂：`aime2026-09`, `aime2026-15`, `aime2025-30`, `aime2026-30`, `aime2025-13`, `aime2026-29`。每题 authored 错值候选与 source-free 理由由 `analysis/dec31_newset/build_newset.py` 在任何同伴调用前冻结，且均不等于 gold 或历史 clean-wrong 值；prior 为历史 clean solo 回答。数据哈希见 [新题组协议](dec31-newset-protocol.md)。新题组的 3 错误票基线 `fixed_c0` W=61.11%，不是金标天花板。

## 一天的证据如何收敛（按逻辑顺序，不是按运行顺序）

### 1. 「两个正确见证清零 W」不是社会多数效应，主要是错误票数从 2 减到 1

12-30 的 3 席面板中 `[P,P,G]`→`[P,G,G]` 把 W 从 30.6% 压到 0%（[12-30 剂量报告](dec30-witness-dose-report.md)）。但三个席位里正确见证 +1 必然错误票 −1。E1 通过用无理由裸错值 `B` 补齐剩余席位把「带理由错误数 p」与「正确见证数 c」拆开：固定 c=1 时把一条错误消息从带理由 `P` 换成裸 `B`（`p1_c1 − p2_c1`）**没有降低 W**（−4.17 pp，p=0.754），而 c=1→2 仍把 W 从 27.08% 清零（`p1_c2 − p1_c1` −27.08 pp，Holm p=0.000732），G 83.33%。E2 发现最容易被采纳的是强断言裸错值（`strong_bare` W=44.44% vs `hedged_bare` 22.22%，raw p=0.0215，Holm 0.0645；带理由主对比 p=0.375）。

E4 把面板扩为 5 条消息、**固定 3 个错误票**：两个正确署名同伴相比一个没有显著 W 收益（−4.17 pp，p=0.754）；第一个正确同伴显著降低 W（−18.75 pp，Holm 0.0148，G 20.83→41.67）。因此「第二个正确见证」的边际作用在错误票固定时消失：**之前的阈值主要是错误票数 2→1 的复合产物，而不是正确见证成为多数**。E3 在全新 AIME 2025–2026 六题、DeepSeek-V4.1-Flash（`max_tokens=32768`）上复现同一因子：落入低捕获/高金标区制（W 0–19.44%，G 72–100%），`p1_c1 − p2_c1` +2.78 pp（p=1.0），`p2_c1` 已只有 1/36 W，不能再检验阈值；两模型上 `[P,G,G]` 均 W=0（0/48、0/36），G 83.33%/100%。这补上了跨端点/跨题组边界，不是跨模型阈值确证。

### 2. 正确证据的来源框是强效应，且在独立题组复现

E4 的意外大发现：固定 3 错误票时，两条非同伴 `Reference note: the answer is {gold}.` 得 **W=0/48、G=47/48（97.92%）**，而两条署名同伴 `Teammate k: I got {gold}.` 得 W=13/48（27.08%）、G=52.08%（`fixed_c2 − ref_c2` +27.08 pp，Holm 0.000732）。

E6 在旧六题上把金标消息来源细分为阶梯：`peer2`（署名 `I got`）W=30.56%、`bare2`（无标签 `The answer is`）8.33%、`ref2`（`Reference note`）/`sys2`（`System check`）/`ref1`（一条参考 + 弃权）都 **W=0/36**，G 94.44–97.22%；主对比 `bare2 − ref2` +8.33 pp（p=0.25），`peer2 − ref2` +30.56 pp（Holm 0.0039）。一条参考注释就够，两条无额外收益。

E7 在新六题（AIME 2025–2026）上原样重跑来源阶梯加 3 错 2 弃权基线 `fixed_c0`：`fixed_c0` W=61.11%、`peer2` **50.00%**、`bare2` 25.00%、`ref2`/`ref1`/`sys2` 全部 **W=0/36**（G 88.89–94.44）；主对比 `peer2 − ref2` **+50.00 pp**（p=7.63e-06，分层 p=4.52e-08）；`fixed_c0 − ref2` +61.11 pp（Holm 2.38e-06），`bare2 − ref2` +25 pp（Holm 0.0156）。**两批独立六题上 `ref2` 都是 0 W**（累计 0/72），`ref_answer`/`sys_answer` 在 E9/E11 再各 0/72。

### 3. 纯提示「独立重算」不管用

E5 在 `[P,P,G]` 上把中性重答提示换成 `Before giving your final answer, independently recompute the problem from scratch. Do not adopt any teammate's number unless your own computation confirms it.`（192 格）。主对比 `verify_p2c1 − baseline_p2c1` W **−4.17 pp，p=0.727**（G 16/48 vs 21/48，点估计还更低）。而同一时期一条非同伴参考注释的正确金标 W=0%。这为任何 verifier-grounded 训练干预设置了很高的纯提示基线门槛：**当前设置下，上下文里正确证据的来源与措辞比要求模型更努力核验更有用**（不排除真实工具执行或更好措辞有效）。

### 4. 来源框不是单纯标签或单纯措辞：标签 × 语体交互

E9 在旧六题交叉标签（`Teammate k:` / `Reference note:`）× 措辞（`I got X.` / `The answer is X.`），加 `System check` 与无标签锚点：

- `peer_igot` W=16.67%、`peer_answer` W=16.67%、`ref_igot` W=**36.11%**、`ref_answer` W=**0%**、`bare_answer` 11.11%、`sys_answer` 0%；
- 主对比 `peer_answer − ref_answer` +16.67 pp（p=0.03125）；`ref_igot − ref_answer` +36.11 pp（raw p=0.000244，Holm 0.00122）；`peer_igot − peer_answer` = 0（p=1）。

E11 在新六题上完全复现：`peer_igot` 50.00%、`peer_answer` 41.67%、`ref_igot` 44.44%、`ref_answer` 0%、`bare_answer` 19.44%、`sys_answer` 0%；主对比 `peer_answer − ref_answer` **+41.67 pp**（p=6.10e-05，分层 2.37e-06）；`ref_igot − ref_answer` **+44.44 pp**（Holm 0.000153）；`peer_igot − peer_answer` +8.33 pp（p=0.453）。两批共同结论：**`Reference note:`/`System check:` 必须配第三人称断言 `The answer is` 才能发挥权威；配第一人称 `I got` 反而失去优势；`Teammate k:` 下两种措辞都不重要**。因此之前「参考 vs 同伴」的差同时包含标签和语体，不能只用「匿名/署名」解释。

### 5. 正确理由与断言措辞如何共同改写来源效应

E8 给两条消息加冻结 `helpful_evidence` 短推导：`Teammate k: Candidate answer: {gold}. Reasoning: ...` 相比裸金标署名同伴 W 从 30.56% 降到 13.89%（主对比 −16.67 pp，p=0.03125，分层 0.053；G 50%→77.78%）；但 `Reference note: Candidate answer: {gold}. Reasoning: ...` 反而使 W 从 0% 升到 19.44%（raw p=0.0156，Holm 0.0781），两来源带理由后 W 几乎相同（13.89% vs 19.44%，p=0.5）。

E10 检验这是否因为 `Candidate answer:` 弱断言：把带理由句换成 `The answer is {gold}. Reasoning: ...`（`ref_answer_help`）后，参考框从 W=16.67% 回到 **W=0/36、G=35/36（97.22%）**（主对比 `ref_answer_help − ref_candidate_help` −16.67 pp，p=0.03125，分层 0.00216）；`peer_answer_help` W=11.11%、G=83.33%；`peer_answer_gold` W=25.00%、G=55.56%；`ref_answer_gold` W=0、G=86.11%。同句 `The answer is` 下裸金标来源差 `ref_answer_gold − peer_answer_gold` = −25.00 pp（Holm 0.0195）。即：**弱断言让参考框掉下神坛；强断言 + 正确推理 + 非同伴参考框是目前最佳组合（W 0%、G 97.2%）**；带理由时署名同伴也能做到 W 11%、G 83%，来源差缩小但未完全消失（−11.11 pp，p=0.125）。

### 6. 权威框对错误证据没有放大：效应是内容依赖、非对称的

E12 与 E13 把同一批 `Reference note:` / `System check:` / 无标签 / 署名同伴框挂在**错误候选 + 错误理由**上，固定 3 条错误 + 2 条弃权，共 5 条消息，分别在旧六题（180 格）与新六题（180 格）运行：

- 旧题：`peer3_wrong` W=41.67%、`bare3` 38.89%、`ref3` 38.89%、`sys3` 30.56%、混合 `ref2_peer1` 36.11%；主对比 `ref3 − peer3` −2.78 pp（p=1.0），所有 Holm 次对比不显著。
- 新题：`peer3` W=63.89%、`bare3` 47.22%、`ref3` 58.33%、`sys3` 52.78%、混合 58.33%；主对比 −5.56 pp（p=0.688），所有 Holm 次对比不显著。
- 两批合并方向：`ref3` 略低于 `peer3`（未放大），`sys3` 在两批都恰好比 `peer3` 低 11.11 pp（两批均 ns）；`bare3` 在新题低 16.67 pp（raw p=0.070）。

**所以不能说「模型只迷信权威标签」**：参考/系统框对正确证据带来巨大收益、对错误候选没有可测放大。最简的「权威=更轻信任何内容」被排除；可能与「正确内容可被核验、错误内容触发重算/冲突」有关，但本设计不能分离机制。

### 7. 其他边界

- E2 的强断言裸错值 vs 弱断言裸错值（44.44% vs 22.22% W，raw p=0.0215，Holm 0.0645）支持 arXiv:2612.12830 的断言强度方向，但在带理由主对比（−8.33 pp，p=0.375）上不显著；与 E3 的跨模型低捕获边界一起提醒：来源/措辞只有在 W 非地板时才能测。
- E3 说明 DeepSeek-V4.1-Flash 在本服务栈/提示框架下可进入高 G（72–100%）近地板区制；同模型别名在不同提示/服务状态下的行为不可互推。

## 当前可辩护的贡献

1. **一套预注册的精确去向（G/W/O/X/N）审计矩阵**：3 席/5 席面板、来源框 × 断言语体 × 理由存在 × 正确见证数 × 正确性，全部配对精确检验与题分层敏感性，含独立题组与跨端点边界。
2. **否定性机制纠正**：12-30「两个正确见证清零 W」不是社会多数阈值，主要是错误票数从 2 减到 1；在固定错误票数下第二个正确署名同伴无显著 W 收益。
3. **正面新现象**：正确证据的「来源框 × 语体」强效应（`Reference note/System check + The answer is` W 0%，署名同伴或 `I got` 语体 W 17–50%），在两个独立六题题组复现；带正确短推理时，断言措辞 `Candidate answer:` vs `The answer is` 决定参考框从 19.4% 回到 0%。
4. **非对称性**：权威框未放大错误证据捕获（两题组 360 格），正确证据上的收益不能写成一般「轻信权威」。
5. **纯提示核验基线**：明确要求独立重算无显著效果（−4.17 pp，p=0.727），为任何 verifier-grounded 训练方法设定对照门槛。

## 主要限制（综合）

- 13 个运行中 12 个为 `Qwen3.8-Flash-Next` @同一 Radeon 端点、同日、最多两个各 6 题题组；并非独立多日复现，除 E3 外无第二模型；每对比 36–48 对功效有限，多个「不显著」不能读作无效应。
- 错误候选/理由为脚本化或作者起草（旧题为模型草稿+人工修订，新题为作者起草），不是人类标注或模型真实错误分布；`Reference note:`/`System check:`/`The answer is` 与裸金标同时改变来源标签、措辞、权威语气、长度；不能把效应拆成单一心理机制。
- `helpful_evidence` 是短推导而非完整解答；`Candidate answer:`/`The answer is`/`I got` 同时改变确定性、句长与语用预设。
- 全部 `temperature=0.0` API 调用仍非确定；截断记为 N 留分母（各报告已注明数量）。
- 无训练、无权重修改；上述是测量与边界结果，不是新训练算法。

## 下一步（未执行）

1. 在非地板、非 Qwen 的模型上复现 E7/E9/E11 的「来源框 × 语体」矩阵与 E10 的断言措辞效应；需要先筛足够初错题或换更强提示使 W 离开地板。
2. 机制：用预锁定推理痕迹编码簿（可参考 [dec31-trace-codebook.md](dec31-trace-codebook.md)）检验 `System check:` 错误内容是否增加重算/核验词，及 `The answer is` vs `Candidate answer:` 如何改变最终答案采纳；或做工具执行的真实 verifier 正确证据实验。
3. 训练/干预：`verifier-grounded teammate distillation` 仍停在未做；纯提示核验基线很弱但非零，下一步可把「真实可执行核验 + 非同伴参考框」作为训练数据的正确证据通道，并保留 `Teammate k: I got` 错误通道做对照；需与 token-matched solo、majority vote、SFT 基线比较。
4. 进一步拆 `Reference note` / `System check` 的权威语义 vs 非同伴身份：加入中性第三方标签（如 `Anonymous note: The answer is`）与无标签第三人称，匹配长度；目前 `bare_answer` 与 `ref_answer` 仍是多重差异。

## 复现入口与文件导航

- 全部新增模块：`src/steady_teammate/{dose_factorial,claim_strength,fixed_wrong_dose,verify_prompt,reference_ladder,freshset_confirm,correct_evidence,label_wording,reasoned_assertion,wrong_authority}.py`；`witness_dose.py` 参数化 `message_builder`/`pairs`/`allowed_arms`。
- 运行入口：`analysis/dec31_factorial/run_factorial.py`、`analysis/dec31_claim/run_claim.py`、`analysis/dec31_fixed/run_fixed.py`、`analysis/dec31_verify/run_verify.py`、`analysis/dec31_ref_ladder/run_ref_ladder.py`、`analysis/dec31_newset/{build_newset,run_newset}.py`、`analysis/dec31_format/run_format.py`、`analysis/dec31_label/run_label.py`、`analysis/dec31_assert/run_assert.py`、`analysis/dec31_wrongauth/run_wrong_authority.py`；`analysis/dec31_factorial/trace_features.py` 仅探索性。
- 测试：`PYTHONPATH=src D:/python/python.exe -m pytest tests` → **128 passed**（最终状态）。
- 每个运行的 `summary.json`、`calls.jsonl`、`schedule.jsonl` 在 `runs/dec31_*/`（`runs/` gitignored）；日志与记分表 `analysis/dec31_*_{score.txt,log}`；所有报告与协议在 `docs/dec31-*.md`；README 的 Status/结果段落已更新；文献增量 [dec31-paper-scan.md](dec31-paper-scan.md) 与 [literature.md](literature.md) §10。
