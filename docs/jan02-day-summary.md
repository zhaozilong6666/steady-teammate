# 2027-01-02 凌晨到早晨总结：11 个有效设计、2,740 个有效格——来源可信度、工具声称、声称类型、跨模型异质性与工具来源特异性（含 E21/E22/E23）

本文件做导航与综合；每个运行的完整协议、逐题表、限制与复现命令见各自报告。五个初始 Qwen 运行（E14–E18）加 Qwen 来源×工具网格修正重跑 E19b、DeepSeek 跨模型探针、DeepSeek 来源×工具网格 E20 及其两批预注册独立复制 E21、E22，加 DeepSeek 工具来源特异性臂扫描 E23，共 **11 个有效设计、2,740/2,740 有效格**。全部在 AMD Radeon `https://developer.amd.com.cn/radeon/api/v1` 完成：`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`；Qwen 六题是 2026-12-31/2027-01-01 冻结的六道全新 AIME 2025–2026 MathArena 题（`data/dec31_new6_benchmark.jsonl`），prior 为 `runs/dec31_new6_qwen_prior/calls.jsonl`；DeepSeek 只在它 8192-token clean prior 可解析且答错的两题（`aime2025-13`、`aime2026-29`）上跑，prior 为 `runs/jan02_prior_deepseek/calls.jsonl`，预设错值沿用题面 Qwen 轮次候选（aime2025-13→199 vs gold204；aime2026-29→141 vs gold157；DeepSeek 自身 clean 错值为 154、27，编码为 O）。无训练、无权重修改；`runs/` 被 `.gitignore` 排除，原始调用本地保留，协议/报告/日志/记分表/摘要入库。

**规模**：11 个有效设计共 **2,740/2,740 有效格全部成功**。其中 E14 的 `peer_answer` 臂与 DeepSeek 探针的 `peer_answer` 臂因 Teammate 编号 bug 作废，由两个修正锚点单臂重跑（48 + 32 格）替代，计入 2,740；另有一个被整体撤回的 bug 运行 E19a（288 格，仅存档）。有效格合计 **14,149,578 completion tokens**，截断 `N` 共 107 格（均留分母，作答状态在各报告逐臂列出）。若把撤回的 E19a 与两个 `runs/` 里的原始 bug 臂也按调用账本算，全部 13 份 `calls.jsonl` 共 3,108 个成功调用格、3,658 行（550 行瞬态 429/SSL 等错误在后续 pass 被覆盖，最终 error=0）、16,400,436 completion tokens、115 `length`。另有先导模型筛选取样（见下）与纯本地零 API 分析，不计入。

## 运行清单与主结果

| # | 运行（`runs/`） | 协议 / 报告 | 设计（有效格） | 主对比与结果 |
|---|---|---|---|---:|
| 1 | `jan02_neutral_qwen` + `jan02_neutral_peer_fix` | [协议](jan02-neutral-source-protocol.md) / [报告](jan02-neutral-source-report.md) | 6 臂×6 题×8 轮 = 288（240 原轮有效 + 48 修正锚点） | 主 `anon_answer − ref_answer`：W **+22.92 pp**（11 vs 0），p=0.000977。修正锚点后描述梯度：Ref **0%** → bare 16.7% → Anon 22.9% → Teammate **39.58%** → Another student 45.8% → Previous attempt 54.2% |
| 2 | `jan02_tool_qwen` | [协议](jan02-tool-frame-protocol.md) / [报告](jan02-tool-frame-report.md) | 3 来源×2 证据体×6 题×8 轮 = 288 | 主 `peer_tool − peer_decl`：W **−33.33 pp**（6/48 vs 22/48），p=0.000145；peer_decl 45.8%、peer_tool 12.5%、ref_decl 0%、ref_tool 2.1%、bare_decl 18.8%、bare_tool 2.1% |
| 3 | `jan02_wrong_tool_qwen` | [协议](jan02-wrong-tool-protocol.md) / [报告](jan02-wrong-tool-report.md) | 5 臂×6 题×6 轮 = 180 | 主 `tool3_wrong − peer3_wrong`：W **−8.33 pp**（20/36 vs 23/36），p=0.375；peer3 63.9%、ref3 55.6%、tool3 55.6%、peer_tool3 61.1%、tool3_bare 63.9%；全部 Holm p=1.0 |
| 4 | `jan02_claims_qwen` | [协议](jan02-verification-claims-protocol.md) / [报告](jan02-verification-claims-report.md) | 6 臂×6 题×8 轮 = 288 | 主 `peer_verified − peer_decl`：W **−18.75 pp**（16/48 vs 25/48），p=0.0352；peer_tool −41.67 pp vs decl（Holm 1.14e-05），peer_tool − peer_verified −22.92 pp（Holm 0.0171）；recompute/hand/certain 对 decl ns |
| 5 | `jan02_auth_qwen` | [协议](jan02-authority-synonyms-protocol.md) / [报告](jan02-authority-synonyms-report.md) | 6 臂×6 题×8 轮 = 288 | 主 `verified_answer − anonymous_note`：W **−18.75 pp**（0/48 vs 9/48），p=0.003906；五个权威标签全部 W=0/48，匿名注记 18.75%；四个权威-vs-匿名 Holm p=0.0234 |
| 6 | `jan02_cross_deepseek` + `jan02_cross_deepseek_peer_fix`（探索性） | [协议](jan02-crossmodel-protocol.md) / [报告](jan02-crossmodel-report.md) | 6 臂×2 题×16 轮 = 192（160 原轮有效 + 32 修正锚点） | 主 `anon − ref`：W **+53.13 pp**（17 vs 0），p=1.53e-05；`ref_answer` 本批 0/32、G 84.4%；其余前缀 53–63%（修正 peer 59.38%），彼此 ns；Qwen 的 bare/anon 中间梯度未复现 |
| 7 | `jan02_grid_qwen_r2`（E19b 修正重跑） | [协议](jan02-source-tool-grid-protocol.md) / [报告](jan02-source-tool-grid-report.md) | 6 臂×6 题×8 轮 = 288 | 主 `anon_tool − anon_decl`：**−4.17 pp**（14.58%→10.42%），p=0.754 **ns**；`peer_tool − peer_decl` **−35.42 pp**（45.83%→10.42%，Holm 0.00053）；`anon_decl−ref_decl` +14.58（raw p=0.0156，Holm 0.078）；`anon_tool`=`peer_tool`=5/48，对 `ref_tool` 0/48 各 +10.42（raw p=0.0625，Holm 0.25）；`ref_decl`/`ref_tool` 均 W=0/48 |
| 8 | `jan02_dsgrid_qwen`（E20，DeepSeek 探索性） | [协议](jan02-dsgrid-protocol.md) / [报告](jan02-dsgrid-report.md) | 6 臂×2 题×16 轮 = 192 | 主 `anon_tool − anon_decl`：**−46.88 pp**（56.25%→9.38%，0 vs 15 不一致对，p=6.10e-05）；`anon_tool` 3/32 与 `ref_tool` 4/32、`ref_decl` 2/32 不可区分（p=1）；`peer_tool` 12/32=37.5% vs `peer_decl` 18/32=56.25%（−18.75 pp，p=0.21 ns）；`anon_decl−ref_decl` +50 pp（Holm 0.000214）；`peer_tool−ref_tool` +25 pp（raw 0.0768，Holm 0.384） |
| 9 | `jan02_dsgrid_rep`（E21，DeepSeek E20 预注册独立复制） | [协议](jan02-dsgrid-rep-protocol.md) / [报告](jan02-dsgrid-rep-report.md) | 6 臂×2 题×24 轮 = 288 | 主 `anon_tool − anon_decl`：**−20.83 pp**（50.0%→29.17%，6 vs 16 不一致对，raw p=0.05248 未过 0.05；题分层 p=0.0494）；`peer_tool − peer_decl` −2.08 pp（p=1.0，E20 的 peer 下降未复现）；`anon_decl−ref_decl` +41.67 pp（Holm 0.000251）；`peer_tool−ref_tool` +33.33 pp（Holm 0.00513）；`anon_tool−ref_tool` +16.67（raw .096）；`anon_tool−ref_decl` +20.83（探索 raw .00635）；`ref_decl` 4/48=8.33% W、G66.7%；`ref_tool` 6/48=12.5% W、G45.8% |
| 10 | `jan02_dsgrid_rep2`（E22，DeepSeek 第二次预注册复制） | [协议](jan02-dsgrid-rep2-protocol.md) / [报告](jan02-dsgrid-rep2-report.md) | 6 臂×2 题×24 轮 = 288 | 主 `anon_tool − anon_decl`：**−27.08 pp**（60.42%→33.33%，4 vs 17 不一致对，**raw p=0.00720**，题分层 0.00725）；`peer_tool−peer_decl` −12.50 pp（p=.307，Holm .922 ns）；`anon_decl−ref_decl` +52.08 pp（Holm 2.92e-06）；`peer_tool−ref_tool` +25 pp（raw .0118，Holm .0709）；`ref_decl` 4/48=8.33% W、G68.75%；`ref_tool` 9/48=18.75% W、G62.5% |
| 11 | `jan02_toolspec`（E23，DeepSeek 工具声称来源特异性，探索性） | [协议](jan02-toolspec-protocol.md) / [报告](jan02-toolspec-report.md) | 5 臂×2 题×16 轮 = 160 | 全为工具声称：`outsider_tool` 56.25%、`prior_tool` 62.5%、`bare_tool` 37.5%、`anon_tool` 28.12%、`peer_tool` 62.5% W（G 6.25/12.5/37.5/31.25/12.5%）；主 `outsider_tool−peer_tool` −6.25 pp（p=.727 ns）；raw 较小 `prior_tool−anon_tool` +34.38（p=.0127，Holm .089）、`anon_tool−peer_tool` −34.38（p=.0266，Holm .16）；7 项 Holm 全不显著；方向支持匿名/无前缀工具较低，队外学生/先前尝试同高 |

**撤回与勘误**：E19a（`runs/jan02_grid_qwen`，seed 20270119，288 格）的 `peer_decl`/`peer_tool` 两臂 48/48 格有 `Teammate k` 编号重复/撞号 bug（[勘误](jan02-errata-teammate-numbering.md)）；E19a 非 peer 主对比 −6.25 pp（p=0.508）与 E19b 同向不显著；E19a 的 peer 相关数字（peer_decl 54.17%、peer_tool 31.25%）撤回，由 E19b 替代。同一 bug 影响 E14 的 `peer_answer`（48/48）与 DeepSeek 探针的 `peer_answer`（32/32）；修正锚点：Qwen peer_answer **W 19/48=39.58%，G 50.0%**；DeepSeek peer_answer **W 19/32=59.38%，G 0%**。修复 commit `9f89651`，回归测试断言 Teammate 标签连续唯一；E15/E16/E17/E18/E19b/E20 经消息审计无此问题。

另外完成两个零 API 产物：预锁定编码簿 + 探索性推理痕迹分析（[编码簿](jan02-trace-codebook.md)、[结果](jan02-trace-exploratory.md)）与 [2027-01-02 文献增量](jan02-paper-scan.md)；训练前设计 [verifier-grounded teammate distillation 草稿](jan02-distill-protocol.md)。

## 一天的证据如何收敛

### 1. 起作用的不是「Reference note」四个字，而是来源可信度/权威语义——但参考保护不是跨批次精确为 0

- **E14 中性来源阶梯（Qwen）** 固定同一句 `The answer is {gold}.`，只换前缀。**未受 bug 影响的臂**：`Reference note:` 0/48，bare 16.7%，`Anonymous note:` 22.9%，`Another student wrote:` 45.8%，`A previous attempt concluded:` 54.2%；`Teammate k:` 原轮受编号 bug 影响作废，修正锚点为 **39.58%**（19/48，G 50%）。因此 Reference 显著低于匿名（主 `anon−ref` +22.92 pp，p=0.000977），匿名/裸断言显著低于队外学生/先前尝试；**同伴锚点修正后不再是最高的 58.3%，而是与队外学生、先前尝试、E11 的 41.7%、E15/E17 的 peer_decl 45.8–52.1% 同处约 40–54% 的高捕获带**。原「0→16.7→22.9→45.8→54.2→58.3 单调梯度」作废；正确说法是 Reference 地板、裸/匿名中间（约 15–23%）、其他人类来源高带（约 40–56%）。
- **E18 权威同义词**：`Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:` 与 `Reference note:` 一样全部 W=0/48，匿名 9/48（18.75%）；五权威 W 无差。G 率描述性：Reference 48/48、Official/Expert 46/48、Verified 45/48、Answer key 42/48（5 O）。任一高可信/已验证标签就够；但地板处不能排序。
- **跨模型（DeepSeek，2 题，探索性）**：E14 探针 `Reference note` W=0/32、G84.4%，其余五前缀（bare59.4、anon53.1、outsider62.5、prior59.4、修正 peer59.38）高且彼此 ns，主 `anon−ref` +53.13 pp（p=1.53e-05）。E20 另一批：`ref_decl` W=2/32（6.25%）、`ref_tool` W=4/32（12.5%），G 62.5%/56.25%，O 31.25%/25%；同批裸断言 `anon_decl`/`peer_decl` 各 18/32=56.25%，对 ref_decl +50 pp（主次对比 Holm 0.000214 / 探索 p=3.05e-05）。E21 独立复制（R=24，48 格/臂）：`ref_decl` W=4/48（8.33%，G66.7%）、`ref_tool` W=6/48（12.5%，G45.8%），参考臂再次非零；同批 `anon_decl−ref_decl` +41.67 pp（Holm 0.000251）、`peer_decl−ref_decl` +39.58 pp（探索 raw p=2.10e-05）。E22 第二次复制（R=24）：`ref_decl` W=4/48（8.33%，G68.75%）、`ref_tool` W=9/48（18.75%，G62.5%）；`anon_decl−ref_decl` +52.08 pp（Holm 2.92e-06）、`peer_tool−ref_tool` +25 pp（raw .0118，Holm .0709 ns）。三批合并描述（n=128/臂）：`ref_decl` W=10/128=7.81%、G66.41%；`ref_tool` W=19/128=14.84%、G54.69%；较裸断言 anon/peer 约 53–55% 仍强保护。**结论修正：Reference/权威框跨模型大幅压低 W 的保护可复现，但不是「必然清零」：DeepSeek 后两批参考臂稳定有 6.25–18.75% 残余，O 占 23–24%。** Qwen 上「bare/anon 低于 peer」的中间梯度没有在 DeepSeek 复现（三批 anon 裸断言 50–60%）；一个模型的梯度层级不能当普遍定律。

### 2. 工具/机器核验外壳是强正向干预，但效应依赖来源、内容正确性与模型

- **E15（Qwen）**：署名同伴裸断言 `The answer is {gold}.` W=45.8%（22/48）；同署名换成 `A Python check printed the answer {gold}.` W=12.5%（6/48），−33.3 pp，p=0.000145，G 45.8→77.1%。无来源工具输出 `bare_tool` 2.1%、参考+工具 `ref_tool` 2.1%、参考裸断言 `ref_decl` 0/48。`peer_tool` 仍高于 `ref_tool` +10.4 pp（p=0.125）——点估计未完全追平，功效不足。
- **E17（Qwen）复现锚点**：`peer_decl` 52.1% → `peer_tool` 10.4%（Holm 1.1e-05）。
- **E19b（Qwen 3×2 网格，修正）**：`peer_decl` 45.83% → `peer_tool` 10.42%（−35.42 pp，Holm 0.000534）再次复现；`anon_decl` 14.58% → `anon_tool` 10.42%（**主 −4.17 pp，p=0.754 ns**）。`ref_decl`/`ref_tool` 均 0/48。两条工具臂都是 5/48（10.42%），差 0（p=1），把同伴与匿名的来源差抹平；但它们各自对 `ref_tool` 0/48 的 +10.42 pp（5 vs 0，raw p=0.0625，Holm 0.25）不显著。即：工具声称在裸断言很脆弱的署名同伴上收益最大；匿名裸断言基线本来只有 14.6%，工具声称没有显著进一步降低；约 10% 的共同残余是否等于 Reference 地板，本实验判不了。
- **E16（Qwen 错误内容）**：把 `Python check output:` 挂在**错误候选 + 错误理由**上，W=55.6%（20/36）vs `peer3_wrong` 63.9%（−8.33 pp，p=0.375）；全部 Holm p=1.0。工具外壳**不放大错误捕获**（内容正确性条件）。
- **E20（DeepSeek 3×2 网格，R=16，2 题 32 格/臂，探索性）**：基线完全不同——`anon_decl` 与 `peer_decl` W **都是 56.25%**（18/32），G 分别 21.9%、6.25%（peer 更多保留自己旧错值 O=12/32）。工具声称把匿名从 56.25% 拉到 **9.38%**（3/32；主 `anon_tool−anon_decl` −46.88 pp，0 vs 15 不一致对，p=6.10e-05；G 21.9→50.0%），与 `ref_tool` 12.5%、`ref_decl` 6.25% 统计不可区分（p=1）；对署名同伴只从 56.25% 降到 37.5%（12/32；−18.75 pp，p=0.21 ns；G 6.25→21.9%）。`anon_tool` 点估计甚至好于 `peer_tool`（−28.13 pp，raw p=0.0352，Holm 0.211 ns；G 50% vs 21.9%）。
- **E21（DeepSeek 第一预注册复制，R=24，48 格/臂）**：主 `anon_tool−anon_decl` **−20.83 pp**（29.17% vs 50.0%，6 vs 16 不一致对，**raw p=0.05248 未过 0.05**；题分层 p=0.0494，但主结局按原始精确检验判为不显著）。方向与 E20 一致，但效应量减半，且 `anon_tool` 并未到参考水平：W 29.17% 高于 `ref_tool` 12.5%（+16.67 pp，raw p=.096，Holm .481 ns）与 `ref_decl` 8.33%（+20.83 pp，探索 raw p=.00635）；G 35.4% 也低于 ref_decl 66.7%、ref_tool 45.8%。`peer_tool−peer_decl` **−2.08 pp（45.83% vs 47.92%，p=1.0）**，E20 的 peer 下降未复现；`peer_tool−ref_tool` +33.33 pp（Holm 0.00513）显著，署名同伴+工具仍高捕获。
- **E22（DeepSeek 第二预注册复制，R=24，48 格/臂，08:07 完成）**：主 `anon_tool−anon_decl` **−27.08 pp**（33.33% vs 60.42%，4 vs 17 不一致对，**raw p=0.00720**，题分层 0.00725）**显著**；`anon_tool` W 33.33%（G27.1%）仍高于参考：vs ref_tool 18.75% +14.58 pp（raw .167，Holm .835 ns），vs ref_decl 8.33% +25.0 pp（探索 raw .00418）；`anon_decl−ref_decl` +52.08 pp（Holm 2.92e-06）。`peer_tool−peer_decl` −12.50 pp（43.75% vs 56.25%，p=.307，Holm .922 ns）；`peer_tool−ref_tool` +25.0 pp（raw .0118，Holm .0709 ns）。G/O：peer_decl G4/O15，peer_tool G9/O15，anon_decl G8/O8，anon_tool G13/O14，ref_decl G33/O10，ref_tool G30/O7——W 下降部分流入 O 而非全部转成 G。
- **DeepSeek 三批合并描述（n=128/臂；同两题同模型同 preset wrong，不同 seed/R，只作描述）**：W%：peer_decl 53.12、peer_tool 42.97、anon_decl 55.47、anon_tool 25.78、ref_decl 7.81、ref_tool 14.84；G%：4.69、21.09、20.31、35.94、66.41、54.69；O%：35.94、28.13、18.75、31.25、23.44、24.22。主对比三批轨迹：E20 −46.88 pp（p=6.1e-05）→ E21 −20.83 pp（p=.0525）→ E22 −27.08 pp（p=.0072）；三批方向全负、两批单独显著、一批边缘，合并描述 −29.69 pp（55.47→25.78）。E20 的 −47 pp 是高估；最佳估计约 −20 到 −30 pp 的中等效应，仍未达参考（7.8–14.8%），G 也仍低于参考。peer 工具三批 −18.75（ns）、−2.08（ns）、−12.50（ns），合并描述 53.12→42.97（−10.16 pp），无稳定 W 收益；peer_tool 合并 42.97% 远高于 anon_tool 25.78% 与 ref_tool 14.84%。参考臂三批均非零（ref_decl 6.25/8.33/8.33%；ref_tool 12.5/12.5/18.75%）。**探索性逐题合并（每格 64）**：匿名工具方向两题均为负（aime2025-13 28.1→18.8%，aime2026-29 82.8→32.8%），但幅度极不均且 item13 上 G 反降、O 升；同伴工具在 item29 降（89.1→53.1%）而 item13 点估计升（17.2→32.8%）——peer 工具合并小效应是题异质混合，非稳定收益；详见 E22 报告探查表。
- **E23 工具来源特异性（DeepSeek，5 个工具臂，R=16，160/160，探索性）**：全是工具声称，只换来源前缀。W%：`outsider_tool` 56.25、`prior_tool` 62.5、`bare_tool` 37.5、`anon_tool` 28.12、`peer_tool` 62.5；G% 6.25/12.5/37.5/31.25/12.5。主 `outsider_tool−peer_tool` −6.25 pp（p=.727 ns）；raw 较小 `prior_tool−anon_tool` +34.38（p=.0127，Holm .089）、`anon_tool−peer_tool` −34.38（p=.0266，Holm .16），7 项 Holm 全不过。方向（小样本）支持匿名/无前缀工具声称较低，而署名同伴、队外学生、先前尝试的具名人类来源工具声称仍高捕获（56–62.5%）；不能外推为定论。详见 [E23 报告](jan02-toolspec-report.md)。
- **跨模型交叉**：Qwen 上工具声称主要修复**署名同伴**（45.8→10.4，−35.4 pp，Holm .00053，三次复现），对匿名不显著（14.6→10.4，−4.17 pp p=.754）。DeepSeek 相反：工具声称对**匿名**有可重复的中等效应（两批单独显著、一批边缘，合并描述 55.47→25.78%，但仍高于参考、G 仅 35.9%），对**署名同伴**无稳定效应（三批均 ns，合并 53.12→42.97%，仍高捕获）。不能把 E15 的 −33 pp 外推为「工具声称对任何来源/任何模型都大幅有效」，也不能把 E20 的 −47 pp 当精确估计；但「Qwen 上救同伴、DeepSeek 上只对匿名有可重复收益」的方向差异在三批 DeepSeek 内一致。两模型题数/批数/样本数不同（Qwen 六题一批 R=8；DeepSeek 两题三批合计 128 格/臂），无正式 model×frame 交互检验，机制待分离。
- 与 E12/E13（参考/系统框）一起：权威/工具外壳的效应是**内容依赖、来源依赖、模型依赖且非对称**的——正确内容受益（在脆弱基线上巨大），错误内容不受放大。不能说模型「迷信机器/权威所以更轻信任何内容」，也不能说「核验声称是通用解药」。

### 3. 只有具体的工具声称强，泛化「我验证过」只部分有效，重算/手工/自信无效

**E17** 固定所有正确行都署名 `Teammate k:`，只改两句声称：

| 声称 | W | 相对 peer_decl |
|---|---:|---:|
| `The answer is {gold}.`（裸断言锚点） | 52.1% | — |
| `A Python check printed the answer {gold}.` | **10.4%** | −41.7 pp；Holm p=1.1e-05（复现 E15 的 −33.3 pp，并被 E19b −35.4 pp 再次复现） |
| `I verified my answer and it is {gold}.` | 33.3% | 主对比 −18.75 pp，p=0.0352；差于工具 −22.9 pp，Holm p=0.017 |
| `I recomputed everything from scratch and got the answer {gold}.` | 50.0% | −2.1 pp，p=1.0 |
| `I checked my answer by hand and got {gold}.` | 45.8% | −6.25 pp，p=0.453 |
| `I am certain the answer is {gold}.` | 52.1% | 0.0 pp，p=1.0 |

与 E5 的**用户提示**「独立重算」无效（−4.17 pp，p=0.727）一致：文字上的「再努力/再算」不够；当前模型主要买账的是具体的、外部的可执行检查产物声称（哪怕没有给出代码）。泛化自我验证的 −18.75 pp 是中等效应（primary p=0.035，未做多重校正；次对比 Holm 后不显著），不能写成「等价于工具」。

### 4. 探索性痕迹：结果差异没有被显式复核/怀疑词中介

按 [预锁定编码簿](jan02-trace-codebook.md)对 E14/E15/E16 成功格 reasoning 做词频编码（[结果](jan02-trace-exploratory.md)）：

- E14：`anon − ref` 的 `verify_words` 差中位 +0.5（p=0.766），`doubt_words` −2.0（p=1.0），`recompute_self` +0.0（p=0.052，方向 ref 更多重算词）；仅 `source_mention` 有差（ref 更多提及来源词）。
- E15：`peer_tool − peer_decl` 的 `verify_words` 中位差 0（p=1.0），`doubt_words` −1（p=0.552），`trust_words` 0；`bare_tool − bare_decl` 与 `ref_tool − ref_decl` 的 `verify_words` 反而为正（+1 p=0.049；+2 p=6.6e-05，部分因推理提到 Python/检查）。
- E16：`tool3_wrong − peer3_wrong` 的 `verify_words` +0.5（p=0.597），`doubt_words` +3（p=0.405），`trust_words` 0。

这些英文词表代理**没有**支持「权威/工具外壳靠减少复核词或增加信任词起作用」；采纳差异发生在最终答案选择层面，或需更细的语义/行为编码才能看见。`trust_words` 几乎全 0。探索性、未校正、同题同模型，仅作假设生成。

## 当前可辩护的贡献

1. **来源框架的语义定位**：跨 E14（修正锚点后）、E18 与 DeepSeek 两批，Reference/权威/验证标签把 W 压到 0–12.5% 的低地板（Qwen 上多次 0/48；DeepSeek 第二批有 2–4/32 小残余），而匿名、学生、先前尝试、署名同伴在 15–63% 不等。`Verified answer:` 单独（无来源无方法）也清零，说明「答案已被验证」属性标签本身很强；但 Qwen 上匿名注记已低（15–23%），DeepSeek 上匿名裸断言可与同伴裸断言同为 56%。
2. **工具声称的内容、来源、模型条件性**：`A Python check printed the answer {gold}.` 对署名同伴正确断言在 Qwen 上稳定把 W 从 45.8–52.1% 降到 10.4–12.5%（E15/E17/E19b 三次复现），但在错误候选+错误理由上不放大捕获（E16）；对匿名注记在 Qwen 上不显著（E19b 主 −4.17 pp）。DeepSeek 上模式不同：工具声称对匿名裸断言三批方向一致（E20 −46.88 pp p=6.1e-05；E21 −20.83 pp p=.0525 边缘未过；E22 −27.08 pp p=.00720 显著）；三批合并描述 55.47→25.78%（−29.69 pp），效应中等且仍高于参考约 7.8–14.8%，G 35.94% 也低于参考。E20 的 −47 pp 高估；E22 支持真实负效应但非「到地板」。对署名同伴三批均 ns（−18.75、−2.08、−12.50 pp；合并 53.12→42.97%），无稳定 W 收益。工具声称不是通用放大器或通用解药，效应取决于脆弱基线、来源与模型；DeepSeek 三批让「匿名工具效应」从单批强显著修正为中等、可重复但未达参考；署名同伴在 DeepSeek 上工具声称无效。
3. **声称类型梯度（Qwen）**：具体外部工具产物（10–12%）≫ 泛化自我验证（33%）> 重算/手工/确定性（46–52%≈裸断言）。为训练数据设计提供直接约束：正确证据通道应是**真实可执行**核验产物 + 非同伴参考框，而非同伴口头「我验证了」或「我重算了」；且必须验证真实执行格式在 DeepSeek 等其他模型上是否产生同向效应。
4. **方法学与纠错**：十个设计共用同题组/模型或同两题子集、逐运行预注册（E20 为探索先导、E21/E22 为两次固定样本的预注册独立复制）、位置随机化、配对精确 McNemar、题分层敏感性、Wilson CI、同报 G/W/O/X/N；公开勘误一个消息构建编号 bug，保留被撤回运行原始记录，用修正锚点与多批数据重新限定结论。锚点跨运行方向：`ref_answer`/`ref_decl` 在 Qwen E14/E15/E18/E19b 为 0（E15 ref_tool 1/48=2.1%），DeepSeek E14 探针 ref 0/32、E20 ref_decl 2/32/ref_tool 4/32、E21 ref_decl 4/48/ref_tool 6/48、E22 ref_decl 4/48/ref_tool 9/48；`peer_decl` Qwen 39.6–52.1%，DeepSeek 47.9–56.3%；`peer_tool` Qwen 10.4–12.5%，DeepSeek 37.5–45.8%。同时诚实报告 6–18 pp 的批间漂移、E21 主检验 p=.0525 的边缘失败与 E22 p=.0072 的显著重复，不把三次看数据粉饰为一次确证。

## 主要限制

- 五个初始运行与 E19b 都是 `Qwen3.8-Flash-Next` @同一 Radeon 端点、同一批六道 AIME 2025–2026 题；E18 与前五个同一时段，E19b 是修 bug 后的清晨重跑（约 05:13–06:05）。DeepSeek 四批（E14 探针 192、E20 192、E21 288、E22 288）共用仅 2 题、同两题同 prior、同预设 Qwen 错值；E20–E22 的 wrong 值固定为 aime2025-13→199、aime2026-29→141，DeepSeek 自身 clean 错值 154、27 编码为 O。参考臂在 DeepSeek 各批：0/32、2/32 与 4/32、4/48 与 6/48、4/48 与 9/48，G 84.4→62.5/56.25→66.7/45.8→68.75/62.5；E21 主检验 raw p=.05248（题分层 .04943，不改用分层宣称显著），E22 raw p=.00720；三批网格合计 n=128/臂只是同题重复测量，不是独立新题/独立样本的正式合并检验。跨模型差异全部探索性，不能当确证复现。
- 每臂 32–48 格（E21/E22 各 48 格/臂仍有 N=1–6 截断），Wilson 区间仍宽（E22 anon_tool 33.3% [21.7,47.5] vs ref_decl 8.3% [3.3,19.6]；E21 29.2% [18.2,43.2]；E20 9.4% [3.2,24.2]）；不显著不能读作无效应或等效；W 低也不等于正确率高（DeepSeek 的 O=保留自己旧错值很大：三批合并 O 18.8–35.9%；E22 anon_tool W 降 13 格但 G 仅 +5、O +6；G 仍低）。
- E19b 是看了 E19a 数据后修 bug、换 seed 的完整重跑；E14/DeepSeek 修正锚点是另批单臂，不与原轮其他臂做同轮配对检验。重复看数据会膨胀内部效度，需独立批次确证。
- 所有标签/句子在词长、语体、语用预设上不同；`Python check`、`Verified answer` 等带方法/属性联想；没有真实工具执行或人能/模型同伴；`temperature=0.0` 仍非确定；错误候选/理由为作者/脚本起草；截断记 N 留分母（有效 66 格，各报告逐臂列出，E20 的 peer_tool N=4 尤其影响 W 分母）。
- 探索性 trace 是英文正则词频，不等价于真实核验行为；探索性 p 未校正，不作确证。

## 下一步

1. **跨模型**：DeepSeek 四批已给探索边界：参考保护强但后三批非零（6.25–18.75%）；Qwen 的匿名低基线中间梯度未复现；工具声称在 DeepSeek 上对匿名三批方向一致（E20 −46.9 pp p=6.1e-05；E21 −20.8 pp p=.0525；E22 −27.1 pp p=.0072），合并描述约 −29.7 pp、中等效应未达参考，对署名同伴三批均 ns；Qwen 上则对同伴强效（−35.4 pp Holm .00053）、对匿名 ns。需 ≥12 道 clean-wrong 题、更大 token 预算/更短思考的非 Qwen 模型，预注册 model×frame 交互与更多轮次；本轮 Qwen3.8-27B、Qwen4-35B-A3B、GLM-5.3-Flash、Gemma-4-31B-IT、MiMo-V2.6-Flash 在 8192 tokens 下截断/超时（[探针](../analysis/jan02_screen_probe.log)）。
2. **真实执行 vs 声称**：用真实 `python` 输出（代码、stdout、退出码）对照文本声称，检验 E15/E17/E19b/E20–E22 的「工具声称」效应是否被可伪造文本利用，还是真实核验产物更强；尤其解释 DeepSeek 上匿名+工具部分起效而同伴+工具三批无稳定效应（O 很高、peer_decl G 0–8% 等），以及为何三批量级在 −21 到 −47 pp 之间波动（抽样、截断 N、题内随机性）。
3. **语义/长度匹配与 2×2**：分离来源权威、验证状态、工具产物、词长/语气；同轮 `Reference note × A Python check` 已由 E19b（Qwen）/E20（DeepSeek）部分覆盖，但匿名注记内部低基线与来源×工具交互需更多题/更大样本；`Verified answer:` 单独到 0 与同伴 `I verified` 只到 33% 的同轮来源×声称类型待做。
4. **训练/干预**：`verifier-grounded teammate distillation` 按 [草稿](jan02-distill-protocol.md) 用真实可执行 verifier，分层 clean 对/错 × 是否被拉错；正确通道用真实产物+参考框，错误通道保留 `Teammate k: I got`；基线含 token-matched solo、majority vote、SFT、纯提示核验（E5）。在 E20–E22 的跨模型异质性解释前，不应假设同一训练配方在两个模型上同向有效；DeepSeek 上署名同伴裸断言/工具声称的高 W 与 G 低提示需额外的来源/角色去偏或更强参考信号。
5. **功效/独立复制**：E21 p=.0525 与 E22 p=.0072 一起说明 48 格/臂（两题）对约 −20 到 −27 pp 的效应功效处于边缘到足够之间；三批合计 128 格/臂仍只是同题重复。对约 10–15 pp 的残余差（DeepSeek anon_tool vs ref、peer_tool vs ref、Qwen anon_tool vs ref）需更多题/更多轮（或新题集）；建议换更易模型获取 ≥12 道 clean-wrong 题并做正式 model×frame；对 E14 修正后「peer 与 outsider/prior 同带」也需同轮随机化的高功效检验。

## 文件导航

- 运行入口：`analysis/jan02_neutral/run_neutral.py`、`analysis/jan02_tool/run_tool.py`、`analysis/jan02_wrong_tool/run_wrong_tool.py`、`analysis/jan02_claims/run_claims.py`、`analysis/jan02_auth/run_auth.py`、`analysis/jan02_grid/run_grid.py`、`analysis/jan02_dsgrid/run_dsgrid.py`（E20/E21 共用，`--seed/--replicates/--design/--out` 切换）；跨模型 `analysis/jan02_screen/{prep_prior,run_cross,run_peer_fix}.py`；痕迹 `analysis/jan02_trace/trace_features.py`。
- 新增模块：`src/steady_teammate/{neutral_source,tool_frame,wrong_tool,verification_claims,authority_synonyms,source_tool_grid}.py`；测试 `tests/test_{neutral_source,tool_frame,wrong_tool,verification_claims,authority_synonyms,source_tool_grid}.py`（148 tests）。
- 协议/报告：`docs/jan02-{neutral-source,tool-frame,wrong-tool,verification-claims,authority-synonyms,crossmodel,source-tool-grid,dsgrid,dsgrid-rep,dsgrid-rep2}-protocol.md` / `-report.md`；勘误 `docs/jan02-errata-teammate-numbering.md`；训练草稿 `docs/jan02-distill-protocol.md`；文献 `docs/jan02-paper-scan.md`；编码簿 `docs/jan02-trace-codebook.md`、结果 `docs/jan02-trace-exploratory.md`。
- 日志与记分表：`analysis/jan02_{neutral,tool,wrong_tool,claims,auth}.{log,_score.txt}`、`analysis/jan02_grid.log`/`_score.txt`（E19a 存档）、`analysis/jan02_grid_r2.log`/`_score.txt`（E19b）、`analysis/jan02_dsgrid.log`/`_score.txt`（E20）、`analysis/jan02_dsgrid_rep.log`/`_score.txt`（E21）、`analysis/jan02_dsgrid_rep2.log`/`_score.txt`（E22）、`analysis/jan02_cross_deepseek.log`/`_score.txt`、`analysis/jan02_peer_fix_{qwen,deepseek}.log`；汇总 `analysis/jan02_day/aggregate_runs.py` 输出 `analysis/jan02_day/aggregate.json`、三批对照 `analysis/jan02_dsgrid/summarize_batches.py`；标签审计 `analysis/jan02_screen/audit_labels.py`。
- 各运行原始数据在 `runs/jan02_*/`（不入库，本地保留，哈希见各报告与 `aggregate.json`）。
