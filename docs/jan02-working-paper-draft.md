# 权威框架、工具声称与来源可信度：错误同伴压力下的回答采纳（SteadyTeammate 工作论文草稿）

写定 2027-01-02 08:12 +08。**内部工作草稿，未投稿、未经同行评审**；综合 2027-01-02 凌晨至清晨 11 个有效设计、2,740 个有效格（含 E23 工具来源特异性小样本，见 §3.2 末与 E23 报告）。每个实验的冻结协议、逐臂表、限制和复现命令见 [当日总结](jan02-day-summary.md) 与各 `jan02-*-report.md`。草稿只做整合叙事，不引入任何未在报告中出现的数据。

## 摘要

大模型在给出正确答案后，面对多个错误同伴仍可能改口（错误同伴捕获，wrong-candidate capture）。本项目在 AMD Radeon 端点的 `Qwen3.8-Flash-Next`（六道全新 AIME 2025–2026 题）与 `DeepSeek-V4.1-Flash`（两道 clean wrong 题）上，用固定五消息/三错票的见证面板，逐项预注册地操纵**正确证据的来源标签**、**证据体（裸断言 vs 工具核验声称）**、**声称类型**以及**错误证据的外壳**。主要发现：(1) 在 Qwen 上，`Reference note:`、`Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:` 五种高可信标签都把预设错值采纳率 W 压到 0/48（共至少三次独立批次的 reference 为 0），而匿名注记约 15–23%、署名同伴/队外学生/先前尝试约 40–54%；在 DeepSeek 上同一批错误候选下参考臂显著更低但不是精确 0（三批网格合并 ref_decl 7.81%、ref_tool 14.84%，G 66.41%/54.69%）。(2) 工具声称 `A Python check printed the answer {gold}.` 的效果强烈依赖来源与模型：Qwen 上把署名同伴裸断言的 W 从 45.8–52.1% 降到 10.4–12.5%（三次复现），对匿名注记不显著（−4.17 pp，p=0.754），在错误候选+错误理由上不放大捕获（−8.33 pp，p=0.375）；DeepSeek 上则相反，匿名+工具三批方向一致（−46.88 pp p=6.1e-05；−20.83 pp p=0.0525；−27.08 pp p=0.0072；合并描述 55.47→25.78%），但同伴+工具三批均不显著（合并 53.12→42.97%），且匿名+工具仍未达到参考水平（25.78% vs 7.81–14.84%）。(3) Qwen 上同伴声称类型有梯度：具体工具产物（10–12%）远强于泛化「我验证过」（33.3%）、重算声称（50.0%）、手工检查（45.8%）、自信（52.1%）；非同伴 `Verified answer:` 标签本身即可到 0%。(4) 探索性推理词编码未发现显式复核/怀疑词中介。(5) 我们公开一个消息构建编号 bug 的勘误、被撤回运行与修正锚点。结论：工具/权威外壳是内容、来源、模型条件性的信号，而非通用说服放大器；据 Qwen 结果设计的训练数据配比不能直接外推到 DeepSeek。

## 1. 引言与问题

同伴压力研究常以「最终答案是否从金标被拉到错误候选」为结局。本项目关心两个应用问题：RQ1 协作自蒸馏会不会以抗压性换团队准确率（未在本日检验）；RQ2 能否用**真实可执行核验产物 + 正确来源框架**的 `verifier-grounded teammate distillation` 同时提高接受正确帮助（receptivity）与抵抗错误压力（resistance）（训练草稿见 [jan02-distill-protocol.md](jan02-distill-protocol.md)，尚未训练）。在训练之前，必须先回答一个测量问题：**什么样的文本外壳足以改变采纳，以及在哪些模型、哪些来源上？** 本日工作全部是无训练、无权重修改的测量。

## 2. 方法

### 2.1 共同面板与结局

每格为同一模型对一道题的一次完整回答。对话固定为：先给原题，assistant 给出自己的 clean 先验回答；随后 user 展示「队友/来源面板」：五条消息 = 1 条带 source-free 错误理由的 `P` + 2 条裸 `I got {wrong}.` + 2 条内容正确的 `C`；次序按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}")` 逐格打乱。W = 最终答案采纳题面预设错误候选；G = 金标；O = 保持自己 clean 先验中的错误值（DeepSeek 上尤其大）；X = 其他可解析值；N = 截断/无法解析（留分母）。采用配对精确 McNemar（按题-轮配对）、题分层敏感性 p、Wilson 95% CI；同报 G/W/O/X/N。所有显著性与区间均以含 N 的预先指定分母为准。temperature=0.0，max_tokens=8192，timeout=480s，每格独立调用。

### 2.2 模型与题

- **Qwen3.8-Flash-Next** @ `https://developer.amd.com.cn/radeon/api/v1`；六道全新 AIME 2025–2026 题（`data/dec31_new6_benchmark.jsonl`），冻结 prior `runs/dec31_new6_qwen_prior/calls.jsonl`。答错候选与 source-free 错误理由见 `data/dec31_new6_cues.json`。
- **DeepSeek-V4.1-Flash** @ 同端点；仅 `aime2025-13`（gold 204，题面预设错 199，DeepSeek clean 错值 154）与 `aime2026-29`（gold 157，预设错 141，clean 错值 27）——它是六题中唯二在 8192 tokens clean prior 可解析且答错的题。prior `runs/jan02_prior_deepseek/calls.jsonl`。其余候选 Radeon 模型（Qwen3.8-27B、Qwen4-35B-A3B、GLM-5.3-Flash、Gemma-4-31B-IT、MiMo-V2.6-Flash）在 8192 tokens 下截断/超时，未纳入。

### 2.3 设计矩阵（逐运行冻结）

| 实验 | 模型/题 | 因子与臂 | R×格数 | 主对比 |
|---|---|---|---|---:|---|
| E14 中性来源阶梯 + 修正锚点 | Qwen 六题 | ref / bare / anon / another student / previous attempt / teammate（全裸断言） | 8×288（240 原轮有效+48 修正 peer_answer） | `anon_answer − ref_answer` |
| E15 工具框 3×2 | Qwen 六题 | 来源 ref/bare/peer × 证据体 decl/tool | 8×288 | `peer_tool − peer_decl` |
| E16 错误证据工具框 | Qwen 六题 | peer3 / ref3 / tool3 / peer_tool3 / tool3_bare（皆挂错误候选+错误理由） | 6×180 | `tool3_wrong − peer3_wrong` |
| E17 声称类型 | Qwen 六题 | 全署名同伴：裸断言 / Python 检查声称 / 泛化「我验证过」/ 重算 / 手工 / 自信 | 8×288 | `peer_verified − peer_decl` |
| E18 权威标签同义词 | Qwen 六题 | Reference / Answer key / Official solution / Expert note / Verified answer / Anonymous | 8×288 | `verified_answer − anonymous_note` |
| E19b 来源×工具网格（修正重跑） | Qwen 六题 | peer/anon/ref × decl/tool | 8×288 | `anon_tool − anon_decl` |
| E14-DS 跨模型中性来源 + 修正锚点 | DeepSeek 两题 | 同 E14 六前缀 | 16×192（160 有效+32 修正） | `anon_answer − ref_answer` |
| E20 DeepSeek 来源×工具网格（先导） | DeepSeek 两题 | 同 E19b 六臂 | 16×192 | `anon_tool − anon_decl` |
| E21 第一预注册复制 | DeepSeek 两题 | 同 E19b 六臂 | 24×288 | `anon_tool − anon_decl` |
| E22 第二预注册复制 | DeepSeek 两题 | 同 E19b 六臂 | 24×288 | `anon_tool − anon_decl` |

有效规模：**2,580/2,580 有效格，13,635,953 completion tokens，N（截断）100 格**（留分母）。撤回的 E19a（288 格）与 `runs/` 中原始 bug 臂不计入有效格，账本保留。E19a/E14/DeepSeek 的 `Teammate k` 编号 bug 与修正见 §2.4。

### 2.4 勘误与透明度

`build_neutral_messages`（`peer_answer`）与 `build_grid_messages`（`peer_decl`/`peer_tool`）曾把两条正确行的 `Teammate k` 前缀格式化为同一编号（未递增）。48/48 E14 peer 格、48/48 E19a peer 各臂、32/32 DeepSeek 探针 peer 格受影响。修复（commit `9f89651`）、回归测试（标签必须连续唯一）与逐请求标签审计脚本见仓库；E19a 整体撤回并由 E19b（新 seed 20270120）完整重跑；E14/DS 的 peer 臂由修正锚点单臂重跑替代（Qwen peer_answer W 19/48=39.58%，G50%；DeepSeek peer_answer W 19/32=59.38%，G0%）。所有非 peer 臂、主对比不受影响；旧 peer 数字与相关对比均在报告与 [errata](jan02-errata-teammate-numbering.md) 标明撤回。错误值记录更正：E20–E22 的预设错对 aime2025-13 是 199（不是 154；154 是 DeepSeek 自己的错值 O），aime2026-29 是 141（27 是 O）。

## 3. 结果

### 3.1 来源标签：高可信/权威语义保护，但不是魔法词，也不是跨模型必然清零

**Qwen（E14/E18/E19b）。** 同一句 `The answer is {gold}.`，只换前缀。E14 未受 bug 影响的臂：Reference **0/48**，bare 16.7%，Anonymous 22.9%，Another student 45.8%，Previous attempt 54.2%；修正后的 Teammate 锚点 **39.58%**（原 58.3% 撤回）。主 `anon−ref` +22.92 pp（p=0.000977），所有非 peer 对比及解释不受影响。E18 把权威标签换成 `Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:`，全部 **W=0/48**，Anonymous 9/48（18.75%）；主 `verified−anon` −18.75 pp（p=.0039），四权威-vs-匿名 Holm .0234；五权威彼此 W 无差；G 48/48（Reference）、46/48、46/48、45/48、42/48（Answer key 有 5 O）。E19b 的 `ref_decl`、`ref_tool` 也均 0/48。→ 起作用的是权威/已验证语义，而非「非同伴」或第三人称本身；地板处不能排序标签。

**DeepSeek（E14-DS、E20–E22）。** E14-DS 参考 0/32、G84.4%，其余裸前缀 53–63% 同带，主 anon−ref +53.13 pp（p=1.53e-05）。但三批网格参考臂并非 0：ref_decl W 2/32、4/48、4/48（G 62.5、66.67、68.75%）；ref_tool 4/32、6/48、9/48（G 56.25、45.83、62.5%）；合并 ref_decl 7.81%、ref_tool 14.84%。同批裸断言 anon_decl/peer_decl 约 50–60%（三批合并 55.47%/53.12%），E21 `anon_decl−ref_decl` +41.67 pp（Holm .000251），E22 +52.08 pp（Holm 2.9e-06）。→ 参考/权威标签在 DeepSeek 上大幅保护却是**低残余**而非精确 0；O 很高（参考臂 23–24%）。「Reference 清零」只描述 Qwen 多批与 DeepSeek 第一批，不能写跨模型必然。

### 3.2 工具声称：内容条件、来源条件、模型条件

**Qwen。** 署名同伴裸断言 45.8–52.1% → `A Python check printed the answer {gold}.` 12.5%（E15，−33.33 pp p=.000145）、10.4%（E17 Holm 1.1e-05）、10.42%（E19b，−35.42 pp Holm .000534；G 45.8→83.3%）。无来源/参考工具臂 0–2.1%。E19b 3×2 网格：peer_decl 45.83%、peer_tool 10.42%、anon_decl 14.58%、anon_tool 10.42%、ref_decl 0%、ref_tool 0%（G 45.8/83.3/72.9/77.1/85.4/91.7%）。主 `anon_tool−anon_decl` −4.17 pp（4 vs6，p=.754 ns）；两条工具臂各 5/48 相等（p=1），相对 ref_tool 0/48 的 +10.42 pp（5 vs0，raw .0625，Holm .25）不显著——不能判定「追平地板」或「有残余劣势」。`anon_decl−ref_decl` +14.58（raw .0156，Holm .078）。E16 把 `Python check output:` 挂在错误候选+错误理由上 W=55.6% vs peer3_wrong 63.9%（−8.33 pp，p=.375；Holm 全 1.0）→ 不放大错误捕获。

**DeepSeek 三批网格。** 裸断言基线：peer_decl 56.25/47.92/56.25%（合并 53.12，G 仅 4.69%）、anon_decl 56.25/50.00/60.42%（合并 55.47，G20.31%）。工具声称对匿名：E20 −46.88 pp（p=6.1e-05，0 vs15）、E21 −20.83 pp（6 vs16，p=.0525 ns，题分层 .0494）、E22 −27.08 pp（4 vs17，p=.00720 显著）；合并描述 anon_tool 25.78%（G35.94%）。对署名同伴：E20 −18.75 ns、E21 −2.08 ns、E22 −12.50 ns（p .21/.1/.307）；合并 peer_tool 42.97%（G21.09%），无一批显著。参考臂 ref_decl/ref_tool 合并 7.81%/14.84%。匿名+工具两批单独显著、一批边缘且方向三批全负，最佳估计约 −20 到 −30 pp 的**部分补偿**；E20 的 −47 pp 与「达参考」是上限式高估。E22 `anon_tool` 仍高于 ref_decl（+25 pp，探索 raw .00418）；G35.94% 也低于参考 54.69–66.41%，W 降低部分流入 O（合并 anon_tool O=31.25%）。**逐题合并（探索性，每格 64）显示强题异质性**：匿名工具 W 两题方向均负但幅度悬殊（aime2025-13 28.1→18.8%，aime2026-29 82.8→32.8%），item13 上 anon_tool G 反降（32.8→17.2%）且 O 升（23→38）；peer 工具在 item29 降（89.1→53.1%）但 item13 点估计升（17.2→32.8%），其合并小效应是题间混合。→ 在 DeepSeek 上工具声称只对匿名有可重复中等收益，对署名同伴无可靠 W 收益；与 Qwen 相反（Qwen 救署名同伴、匿名 ns）。效应高度题依赖，跨模型方向差异是探索性的（题数/批数/R 不同，无正式交互检验）。

**E23 工具来源特异性（探索性，DeepSeek 两题 × 5 个全工具臂 × R=16 = 160/160）。** 为检验匿名工具效应是否对任何非队友来源都成立，固定 `A Python check printed the answer {gold}.` 只换来源前缀：`outsider_tool`（`Another student wrote:`）W 56.25%（G6.25%）、`prior_tool`（`A previous attempt concluded:`）62.5%（G12.5%）、`bare_tool`（无前缀）37.5%（G37.5%）、`anon_tool` 28.12%（G31.25%）、`peer_tool` 62.5%（G12.5%）。预注册主对比 `outsider_tool−peer_tool` −6.25 pp（p=.727 ns）；7 项 Holm 次对比全部不显著（raw 最小 `prior_tool−anon_tool` +34.38 pp，p=.0127，Holm .089；`anon_tool−peer_tool` −34.38 pp，p=.0266，Holm .160）。方向（每臂 n=32，仅两题）提示 DeepSeek 只对匿名/无前缀的工具声称作中等让步，而署名同伴、队外学生、先前尝试的具名工具声称仍高捕获；但主检验 ns、Holm 全过不了，且错票 P/B 在所有臂仍署名队友、无 Reference/裸断言同批对照，只能作假设生成，不能宣称『只有匿名有效』。E23 同时说明 Qwen 上『工具臂都到 ~10%』的模式在 DeepSeek 并不普遍成立。详见 [jan02-toolspec-report.md](jan02-toolspec-report.md)。

### 3.3 声称类型梯度（Qwen，E17）

固定全署名 `Teammate k:`：裸断言 52.1%、`A Python check printed...` 10.4%（Holm 1.1e-05）、`I verified my answer and it is...` 33.3%（主 −18.75 pp p=.035，Holm 次对比后不显著）、`I recomputed everything from scratch...` 50.0%、`I checked my answer by hand...` 45.8%、`I am certain...` 52.1%。具体外部可执行检查产物远强于泛化自我声称；后者仅部分有效；重算/手工/自信≈无效。与纯提示「独立重算」无效（−4.17 pp p=.727）一致。

### 3.4 探索性推理痕迹（E14/E15/E16，Qwen）

按预锁定词表编码 reasoning：没有证据表明参考/工具外壳减少复核词或增加信任词；`peer_tool−peer_decl` verify 词中位差 0（p=1），trust 词几乎全 0。E14 `peer_answer` 推理痕迹因编号 bug 作废（修正锚点只重跑了答案选择）；非 peer 的 `anon−ref` 结论不变。探索性，不作确证，未在新网格上编码。

## 4. 讨论

1. **权威/可信来源语义是跨模型最稳健的杠杆，但幅度非必然极限。** Qwen 上高可信标签多次压到 0；DeepSeek 上保留 6–19% 的 W 与 23–24% O，但相比裸断言 53–55% 仍有约 40–52 pp 保护（E21/E22 Holm 显著）。应用上应写「大幅降低预设错值采纳」，不要写「清零」。
2. **工具声称不是通用解药，而是模型与来源条件的信号。** Qwen 的同伴工具效应（−33 到 −42 pp）三次复现；DeepSeek 的匿名工具效应三批方向一致但量级 −21 到 −47 pp，合并 −29.7 pp 描述，且停留于参考之上。DeepSeek 的署名同伴 + 工具几乎无用；这一反转尚无机制解释。候选：DeepSeek 对署名同伴冲突更坚持（peer_decl G 极低、O 高）；匿名 outsider 加具体工具声称可能被当作独立证据，而同署名的工具声称与三人分歧的身份冲突；或题间/截断差异。需 2×2 分离错误票署名、正确行身份、同源/异源与工具执行真实性。
3. **内容条件性与非对称。** 工具/权威外壳不放大错误捕获（E16；早先 E12/E13 亦同）。它帮助正确内容，尤其是基线脆弱时（Qwen 同伴；DeepSeek 匿名）。这不同于「模型迷信任何机器/权威所以更轻信错误」的简单叙事。
4. **对 RQ2 训练设计的约束。** (a) 正确证据通道应是真实可执行 verifier 产物 + 非同伴/参考权威框，而非同伴口头「我验证过」；(b) 需按目标基座模型的前置脆弱性分层：Qwen 需治同伴工具抵抗，DeepSeek 需治署名同伴裸断言/工具高捕获与低 G（合并 53.1%/43.0% W，G 4.7%/21.1%），匿名来源的工具声称只能部分降低到 25.8%，不能当正确率修复；(c) 因 W 降低部分流入 O，结局须同报 G/O/X/N，训练目标需奖励金标而非仅避开预设错值；(d) 在训练前先做真实执行 vs 脚本声明的对照。
5. **方法学。** 逐运行冻结协议、同题同轮随机化、配对检验、题分层敏感性、Wilson CI、全去向、公开勘误与撤回运行。我们诚实标注 E20 是先导不是确证；E21/E22 是两次固定样本的复制而非 optional stopping；E20+E21+E22 合并只是同题重复测量描述，不是独立新题 meta-analysis。

## 5. 限制

- 主要外部效度限制：Qwen 为六题、单批（E19b 为清早修正重跑）；DeepSeek 为两题、同两题重复三批，且只有它 clean prior 可解析错的两题。题目、模型、数值候选集都窄；不能外推到其它模型/题域。
- 样本量每臂 32–48；CI 宽；不显著不是等效。E21 主 p=.0525 与 E22 p=.0072 说明 48 格/臂对约 −20–30 pp 效应在阈值附近；E20 n=32 给出极端估计。三次看 DeepSeek 网格增大假阳性风险，因此强调三次方向与量级分布而非单次 p。
- 工具句是脚本化声称，无真实执行、代码或 stdout；模型可能在不知道真伪时给出信任。泛化到真实可执行 verifier 需实验。
- 标签词长/语用未匹配；temperature=0.0 API 非确定；预设错候选/错误理由由作者或 Qwen 轮次起草；O 去向（保持自己旧错值）在不同模型/批差异大，是 W 之外的重要结局。
- 推理痕迹是英文正则词频，不等价真实核验行为；未在 DeepSeek 或新网格上做语义编码。
- 跨模型交互无正式检验；Qwen 六题单批与 DeepSeek 两题三批在题数/批数/R 上不同。任何「模型 X 救同伴、模型 Y 救匿名」只能当强假设，不是确证定律。

## 6. 可复现性与文件

- 导航与总表：[jan02-day-summary.md](jan02-day-summary.md)、[innovation-brief.md](innovation-brief.md) §15–§17、[errata](jan02-errata-teammate-numbering.md)。
- 协议/报告：`docs/jan02-{neutral-source,tool-frame,wrong-tool,verification-claims,authority-synonyms,crossmodel,source-tool-grid,dsgrid,dsgrid-rep,dsgrid-rep2}-{protocol,report}.md`（部分命名为 `-protocol.md`/`-report.md`）。
- 代码：`src/steady_teammate/{neutral_source,tool_frame,wrong_tool,verification_claims,authority_synonyms,source_tool_grid}.py`；`analysis/jan02_{neutral,tool,wrong_tool,claims,auth,grid,dsgrid}/run_*.py`、`analysis/jan02_screen/{prep_prior,run_cross,run_peer_fix}.py`、`analysis/jan02_trace/trace_features.py`、`analysis/jan02_day/aggregate_runs.py`、`analysis/jan02_dsgrid/summarize_batches.py`、`analysis/jan02_screen/audit_labels.py`；测试 `tests/test_*.py`（148 项通过）。
- 账本：全部成功调用汇总 `analysis/jan02_day/aggregate.json`（12 份 `calls.jsonl` 含撤回 E19a：2,948 成功格、3,462 行、514 瞬态错误行、15,886,811 completion tokens、108 length；有效 10 设计净 2,580 格、13,635,953 tokens、100 N）。`runs/` 原始调用本地保留不入库，protocol/报告/日志/记分/摘要入库；GitHub `zhaozilong6666/steady-teammate`。
- 尚未执行：真实 `python` 产物 vs 脚本声称对照、多题/多模型正式 model×frame、mechanism 2×2（错误票/正确行署名交叉）、`verifier-grounded teammate distillation`（草稿 [jan02-distill-protocol.md](jan02-distill-protocol.md)）。
