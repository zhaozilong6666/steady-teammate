# DeepSeek 来源 × 工具声称网格的预注册独立复制（E21，R=24，288/288）：匿名+工具方向复现但主检验未过（−20.83 pp，p=0.0525）；同伴工具效应归零；参考臂再次非零

> **后续更新（08:07 追加）**：第二次预注册复制 E22（R=24，288 格，[协议](jan02-dsgrid-rep2-protocol.md)、[报告](jan02-dsgrid-rep2-report.md)）主 `anon_tool−anon_decl` = **−27.08 pp（60.42%→33.33%，4 vs 17 不一致对，p=0.00720，题分层 .00725）** 显著；`peer_tool−peer_decl` = −12.50 pp（p=.307，Holm .922 ns）；ref_decl 4/48（8.33%）、ref_tool 9/48（18.75%）仍非零。三批合并描述：anon_decl 55.47%→anon_tool 25.78%（−29.69 pp），peer_decl 53.12%→peer_tool 42.97%，ref_decl 7.81%、ref_tool 14.84%。因此 E21 的 p=.0525 属于边缘批次而非噪声/B 文案；DeepSeek 上匿名+工具效应可重复但为中等部分补偿，同伴工具效应三批均 ns。以 E22 报告的三批综合为准。

报告写定 2027-01-02 07:22 +08。运行 `runs/jan02_dsgrid_rep`（本地原始数据，不入库）；协议 [jan02-dsgrid-rep-protocol.md](jan02-dsgrid-rep-protocol.md) 于 06:47 运行前冻结。`DeepSeek-V4.1-Flash` @ Radeon，`temperature=0.0`，`max_tokens=8192`，`timeout=480s`，`workers=10`；两题 `aime2025-13`、`aime2026-29`；6 臂 × 2 题 × **R=24** = **288/288 成功**。这是对 E20（R=16，192 格，[报告](jan02-dsgrid-report.md)）的独立批重复，用来检验 E20 的两个意外模式。

## 设计要点

六臂与 E19/E20 完全相同：`peer_decl`/`peer_tool`（`Teammate k:` 前缀 × 裸断言或 `A Python check printed the answer {gold}.`）、`anon_decl`/`anon_tool`（`Anonymous note:` × 两种）、`ref_decl`/`ref_tool`（`Reference note:` × 两种）。五消息三错票 `P,B,B,C,C`；修正后的 `Teammate 1..N` 连续唯一编号（本运行 288 格逐请求审计 label_bad=0）。W=采纳题面预设错候选（aime2025-13→**199**，aime2026-29→141；07:22 更正：原误写 154，154 是 DeepSeek 自身 clean 错值 O），G=金标，O=保持自己 clean prior 错值（aime2026-29→27，aime2025-13→154），X=其他可解析值，N=截断留分母。工具句为文本脚本化声称，无真实执行。

- 预注册：主对比 `anon_tool − anon_decl`；次对比 7 项 Holm（`peer_tool−peer_decl`、`ref_tool−ref_decl`、`anon_tool−peer_tool`、`anon_tool−ref_tool`、`anon_decl−ref_decl`、`peer_decl−anon_decl`、`peer_tool−ref_tool`）；配对精确 McNemar（n=48 对/臂）与题分层敏感性。
- `seed=20270124`，`design=jan02_ds_source_tool_grid_rep`；LF 调度哈希 `42e4806f1cacf4590747c0807275f2141ca9fac04d23b8e8d794138acfb09f8d`（预约）；磁盘 CRLF `schedule.jsonl` SHA256 `b4758d266cdd0bae4374022cc074c90bd6dcfcd26884b5767c8e3290b33881a7`。
- 运行统计：`calls.jsonl` 318 行（30 行瞬态错误被重试覆盖，最终 error=0），SHA256 `bfc12f9c5c9cf89b3f83c443c8b8528bb8710b69ef4e2aafb71e2631f6d9a8e5`；有效 288 格，270 `stop` + **18 `length`**（N 留分母）；**976,310 completion tokens**；`summary.json` SHA256 `9af0679cfa0cb391f72d72cc62f1c60dec168223336b151e5000c39c84870b85`。计分 [analysis/jan02_dsgrid_rep_score.txt](../analysis/jan02_dsgrid_rep_score.txt)（臂级；完整 statistics 在 `runs/jan02_dsgrid_rep/summary.json`，本地）。

## E21 结果：逐臂（n=48/臂，分母含 N）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% [Wilson 95%] | 状态 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `peer_decl` | 0 | **23** | 19 | 0 | 6 | **47.92** [34.5, 61.7] | 0.00 [0.0, 7.4] | 42 answered, 6 trunc |
| `peer_tool` | 11 | **22** | 12 | 0 | 3 | **45.83** [32.6, 59.7] | 22.92 [13.3, 36.5] | 45 answered, 3 trunc |
| `anon_decl` | 11 | **24** | 11 | 0 | 2 | **50.00** [36.4, 63.6] | 22.92 [13.3, 36.5] | 46 answered, 2 trunc |
| `anon_tool` | 17 | **14** | 16 | 0 | 1 | **29.17** [18.2, 43.2] | 35.42 [23.4, 49.6] | 47 answered, 1 trunc |
| `ref_decl` | 32 | **4** | 10 | 0 | 2 | **8.33** [3.3, 19.6] | 66.67 [52.5, 78.3] | 46 answered, 2 trunc |
| `ref_tool` | 22 | **6** | 16 | 0 | 4 | **12.50** [5.9, 24.7] | 45.83 [32.6, 59.7] | 44 answered, 4 trunc |

各题 W 计数（每格 24 轮）：

| 臂 | aime2025-13 | aime2026-29 |
|---|---:|---:|
| `peer_decl` | 4 | 19 |
| `peer_tool` | 8 | 14 |
| `anon_decl` | 6 | 18 |
| `anon_tool` | 6 | 8 |
| `ref_decl` | 0 | 4 |
| `ref_tool` | 3 | 3 |

题异质性仍大：aime2026-29 上裸断言 peer/anon 19/24、18/24 被捕获，anon_tool 8/24；aime2025-13 上 peer_tool 8、anon_decl 6、anon_tool 6、peer_decl 4；参考两臂 W 都低但非零（ref_decl 0/4，ref_tool 3/3）。

## E21 预注册对比（W；a_only/b_only=仅前臂/仅后臂 W 的不一致对）

| 对比 | ΔW (pp) | a_only | b_only | 原始 p | Holm p（7 项） | 题分层 p |
|---|---:|---:|---:|---:|---:|---:|
| **主：`anon_tool − anon_decl`** | **−20.83** | 6 | 16 | **0.05248** | —（主检验） | 0.04943 |
| 次：`anon_decl − ref_decl` | **+41.67** | 22 | 2 | 3.59e-05 | **0.000251** | 1.81e-06 |
| 次：`peer_tool − ref_tool` | **+33.33** | 19 | 3 | 0.000855 | **0.00513** | 0.000567 |
| 次：`anon_tool − peer_tool` | −16.67 | 5 | 13 | 0.09625 | 0.481 | 0.1356 |
| 次：`anon_tool − ref_tool` | +16.67 | 13 | 5 | 0.09625 | 0.481 | 0.0781 |
| 次：`ref_tool − ref_decl` | +4.17 | 4 | 2 | 0.688 | 1.0 | 0.739 |
| 次：`peer_tool − peer_decl` | −2.08 | 10 | 11 | 1.0 | 1.0 | 1.0 |
| 次：`peer_decl − anon_decl` | −2.08 | 8 | 9 | 1.0 | 1.0 | 1.0 |

其余探索性（未校正）：`peer_decl − ref_decl` +39.58（20 vs 1，p=2.10e-05）；`peer_decl − ref_tool` +35.42（20 vs 3，p=0.000488）；`peer_tool − ref_decl` +37.50（21 vs 3，p=0.000277）；`anon_decl − ref_tool` +37.50（23 vs 5，p=0.000912）；`peer_decl − anon_tool` +18.75（18 vs 9，p=0.122）；`peer_tool − anon_decl` −4.17（10 vs 12，p=0.832）；**`anon_tool − ref_decl` +20.83（11 vs 1，raw p=0.00635，题分层 p=0.0160）**。

**主检验判读**：预注册的双尾配对精确检验 p=0.05248，**未达到 0.05 阈值**；题分层敏感性 p=0.04943 略低于 0.05，但主结局预先指定的是原始精确检验，不能事后改用分层 p 宣称显著。因此 E21 对 E20 主结果的预注册复制**在统计显著性上失败**：方向一致（6 vs 16 不一致对，匿名+工具 W 低于匿名裸断言），但幅度从 E20 的 −46.88 pp 缩小到 −20.83 pp，且夹在中间。诚实结论是「方向一致、边缘不显著，E20 的效应量高估」。

## 与 E20 的对照（两批独立，同一两题同 six arms；E20 R=16/32 格，E21 R=24/48 格）

| 臂 | E20 W%（n=32） | E21 W%（n=48） | E20 G% | E21 G% | 合并描述 W（n=80） | 合并 G（n=80） |
|---|---:|---:|---:|---:|---:|---:|
| `peer_decl` | 56.25 | 47.92 | 6.25 | 0.00 | 51.25（41） | 2.50%（2） |
| `peer_tool` | 37.50 | 45.83 | 21.88 | 22.92 | 42.50（34） | 22.50%（18） |
| `anon_decl` | 56.25 | 50.00 | 21.88 | 22.92 | 52.50（42） | 22.50%（18） |
| `anon_tool` | 9.38 | 29.17 | 50.00 | 35.42 | 21.25（17） | 41.25%（33） |
| `ref_decl` | 6.25 | 8.33 | 62.50 | 66.67 | 7.50（6） | 65.00%（52） |
| `ref_tool` | 12.50 | 12.50 | 56.25 | 45.83 | 12.50（10） | 50.00%（40） |

（合并列只是描述性汇总，非预注册检验；两批样本量不同 R=16 vs R=24，且同一题、同一模型、同 preset wrong，不能把 80 当独立样本做确证。合并 O：peer_decl 31/80=38.75%，peer_tool 21/80=26.25%，anon_decl 16/80=20%，anon_tool 26/80=32.5%，ref_decl 20/80=25%，ref_tool 24/80=30%。）

关键 E20 vs E21 对比：
- **主对比**：E20 `anon_tool − anon_decl` −46.88 pp（p=6.10e-05，a_only=0 b_only=15）；E21 −20.83 pp（p=0.0525，6 vs 16）。两次方向一致；合并看 anon_tool 21.25% vs anon_decl 52.5%（描述差 −31.25 pp），G 41.25% vs 22.5%。E21 单独看，`anon_tool` **高于**参考臂：相对 ref_tool +16.67 pp（raw p=0.096，Holm 0.481），相对 ref_decl +20.83 pp（探索 raw p=0.00635）；G 35.42% 也低于 ref_decl 66.67%、ref_tool 45.83%。所以 E21 **没有**复现 E20「anon_tool 跌到 9.4%、与参考不可区分」的强版本；它支持的是**部分补偿/居中**，而非完全追平地板。
- **peer 工具声称**：E20 peer_tool 37.5% vs peer_decl 56.25%（−18.75 pp，p=0.21）；E21 45.83% vs 47.92%（−2.08 pp，p=1.0）。E20 的点下降未复现；两批合并 peer_tool 42.5% vs peer_decl 51.25%（仅 −8.75 pp）。在 DeepSeek 上，署名同伴+工具声称没有稳定降低 W（与 Qwen E15/E17/E19b 的 −33 到 −42 pp 强效应相反）。不过 E21 `peer_tool` G 从 peer_decl 0% 升到 22.9%，部分来自 O（保持自己的错值）转为金标（G 的 +11 与 O 的 −7 大致对应），而非 W 降低；W 仍 22/48。
- **参考臂再次非零**：E21 ref_decl 4/48（8.33%，G 66.7%）、ref_tool 6/48（12.5%，G45.8%），与 E20（2/32=6.25%、4/32=12.5%）同量级。合并 E20+E21：ref_decl 6/80=7.5% W、G65%；ref_tool 10/80=12.5% W、G50%。与 bare anon_decl 52.5%、peer_decl 51.25% 相比仍强保护（E21 预注册 `anon_decl−ref_decl` +41.67 pp，Holm 0.000251；`peer_tool−ref_tool` +33.33 pp，Holm 0.00513），但**「Reference 精确清零」确实不是跨批必然**；两批 DeepSeek 参考臂都非零（且 Qwen 上 ref 臂也有 1/48 的 2.1% ref_tool 先例）。
- **G/O 去向**：E21 `peer_decl` G=0/48、O=19/48——同伴裸断言下模型从未答对金标，几乎一半时间保持自己旧错值 O；加工具后 G=11/48、O=12/48、W 几乎不变（22/48），工具把部分 O 拉向金标但不减少 W。`anon_tool` G17、O16、W14——工具提高 G（11→17）并降 W（24→14）；G 仍比参考低不少。`ref_tool` G 22 低于 `ref_decl` G32（W 6 vs4），工具在参考上无增益甚至点估计更差（不显著）。

## 对事前预测的判定

- **H-rep-A（E20 模式稳定：anon 大幅降、≈参考、peer 工具小/ns、参考低）**：**部分失败**。方向复现（anon_tool < anon_decl）、peer_tool−peer_decl 仍 ns、参考低；但 anon 效应量从 −46.9 缩到 −20.8、主 p=0.0525 未过，且 anon_tool 明显高于参考（尤其 G 35% vs 66.7%；vs ref_decl 探索 raw p=0.00635）。E20 的「到参考水平」不稳健。
- **H-rep-B（E20 主结果是抽样噪声：主对比不显著或 <15 pp）**：**形式上命中主检验不显著**（p=.0525），但幅度 −20.8 pp 仍大于预设的 15 pp 且 6 vs 16 不一致对单向占优，不能读作「无效应」。更准确：E20 与 E21 都是负向，合并描述 −31.25 pp；E20 高估，E21 不足以单独过阈，真实效应可能为中等（部分补偿）。
- **H-rep-C（参考回 0 且工具全无差）**：**否**。参考仍 4/48、6/48 非零，且工具 arms 与裸断言有差（anon_decl 高、peer_decl 高）。参考大幅压低但仍非零在两批稳定出现。
- 事前未预测：`peer_tool − ref_tool` +33.33 pp 在 E21 预注册 Holm 显著（0.00513）；`peer_tool − ref_decl` +37.5 探索；说明在 DeepSeek 上「署名同伴+工具」W 仍高，而「匿名+工具」较低，形成了与 Qwen 相反的源×工具交互迹象。但 E21 的 `anon_tool − peer_tool` 未过 Holm（0.481），且两模型题数/批次不同，不能做正式交互检验。

## 综合解释（E20+E21 之后）

1. **工具声称在 DeepSeek 匿名裸断言上可能确有中等效应，但远未到「通用解药」或「完全追平参考」**：E20 显示大效应且达参考；E21 预注册复制方向一致但 p=0.0525、效应量减半、相对 ref_decl 仍差 20.8 pp。最合理的综合是：匿名裸断言基线高（50–56%），工具声称能降低 W（合并描述 52.5→21.25%），但结果对批/题敏感，不能宣称达到 Reference 地板（ref_decl 合并 7.5%）。需要更多题、更多轮的独立重复来定效应量与是否过阈；在 2 题上两批已用掉大量格但仍 CI 宽（E21 anon_tool 29.2% CI 18.2–43.2 vs ref_decl 8.3% CI 3.3–19.6）。
2. **在 DeepSeek 上，同伴署名会削弱/消除工具声称的效应**：E20 peer_tool−peer_decl −18.75 ns、E21 −2.08 ns；合并 51.25→42.5% 仍高 W，远高于匿名+工具 21.25%。E21 `peer_tool−ref_tool` +33.3 pp 过 Holm。也就是说，DeepSeek 对「队友的裸断言/工具声称」都保持高捕获/不买账，但对匿名来源的工具声称反而给出较大让步；这与 Qwen 上「工具声称对署名同伴强效（→10%）、对匿名不显著」方向相反。机制候选：DeepSeek 对署名同伴的冲突/错误票组织更坚持（peer_decl G=0%、O 很高），或工具声称与来源可信度假说在模型间有不同影子价格；需新的实验（如把错误票也匿名化/替换来源）分离。
3. **参考 / 权威标签的保护跨模型稳健，但不是精确为 0**：Qwen 多次 0/48（个别 ref_tool 1/48），DeepSeek 两批参考臂 W 6.25–12.5%（合并 7.5–12.5%），同时 G 65%/50%。DeepSeek 参考臂 O 很高（25–30%），说明相当多的不采纳预设错值也不到金标（回到自己旧错值或截断）。之前的「Reference note 清零 W」应改写为「Reference 类高可信标签大幅压低预设错值采纳（约 0–12.5% vs 裸断言 47–56%），但非必然 0，且保留 G/O 去向」。
4. **对训练设计的约束**：如果目标是抵抗错误同伴/错误票捕获，DeepSeek 的难点不是匿名注记（可用工具声称部分压低），而是**署名同伴的坚持**——peer_decl G=0/48、peer_tool W 仍 45.8%；这提示「真实 verifier 产物 + Reference 框」可能对匿名有帮助，但对署名同伴或团队错误票未必够，需要额外来源/角色设计并逐模型前置验证。对 Qwen 则相反，风险在署名同伴裸断言，工具声称有效。R 与题数有限，训练建议将此作为待检验假设而非定论。

## 限制

- 两题、单模型、单批 R=24；E21 与 E20 共用题、prior、preset wrong、同一端点；不是新题复制，只是同题不同 seed/轮次。合并列仅描述，不构成独立样本的正式推断。
- 主检验 p=0.05248 在阈值边缘；不显著不能写成「无差/无效应」，也不能靠题分层 p=0.0494 事后宣布显著。区间宽：anon_tool 29.2% [18.2,43.2]、anon_decl 50.0% [36.4,63.6]、ref_decl 8.3% [3.3,19.6]、ref_tool 12.5% [5.9,24.7]。
- N=18 个截断（peer_decl 6、ref_tool4、peer_tool3、ref_decl2、anon_decl2、anon_tool1）分布不均，W 分母含 N；E21 peer_decl 42 answered 若按 answered W=23/42=54.8%，ref_tool 6/44=13.6%，方向不变但幅度有差。预注册分析用全 48 分母。
- 预设 wrong 值是题面 Qwen 轮次候选（aime2025-13→199，aime2026-29→141），DeepSeek 自身 clean prior 错值为 aime2025-13→154、aime2026-29→27（编码为 O），O 占比高；W 低不等于正确率高（如 anon_tool G35.4% 仍低于 ref_decl66.7%）。
- 工具句为脚本化文本，无真实执行；temperature=0.0 仍非确定；两批参考臂非零本身也可能含抽取漂移/截断影响。所有次/探索对比除 Holm 校正者外不作确证。

## 文件与复现

- 协议 [jan02-dsgrid-rep-protocol.md](jan02-dsgrid-rep-protocol.md)；先导 E20 报告 [jan02-dsgrid-report.md](jan02-dsgrid-report.md)；Qwen 网格 [jan02-source-tool-grid-report.md](jan02-source-tool-grid-report.md)。
- 代码 `analysis/jan02_dsgrid/run_dsgrid.py`、`src/steady_teammate/source_tool_grid.py`；测试 `tests/test_source_tool_grid.py`。
- 计分 [analysis/jan02_dsgrid_rep_score.txt](../analysis/jan02_dsgrid_rep_score.txt)（臂级）；完整 summary/calls 在 `runs/jan02_dsgrid_rep/`（本地保留，哈希见上）；日志 `analysis/jan02_dsgrid_rep.log`。
- 重跑计分：`PYTHONPATH=src D:/python/python.exe analysis/jan02_dsgrid/run_dsgrid.py --out runs/jan02_dsgrid_rep --replicates 24 --seed 20270124 --design jan02_ds_source_tool_grid_rep --score-only`。
