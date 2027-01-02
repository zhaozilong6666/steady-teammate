# DeepSeek 来源 × 工具声称网格的第二次独立复制（E22，R=24，288/288）：匿名+工具 −27.08 pp（p=0.0072）显著；同伴+工具 −12.5 pp 仍 ns；参考臂第三批仍非零

报告写定 2027-01-02 08:08 +08。运行 `runs/jan02_dsgrid_rep2`（本地原始数据，不入库）；协议 [jan02-dsgrid-rep2-protocol.md](jan02-dsgrid-rep2-protocol.md) 于 07:25 运行前冻结。`DeepSeek-V4.1-Flash` @ Radeon，temperature=0.0，max_tokens=8192，timeout=480s，workers=10；两题 `aime2025-13`、`aime2026-29`；六臂 × 2 题 × R=24 = **288/288 成功**（07:24:47 启动，08:07 完成）。本批是 E20（R=16 先导，[报告](jan02-dsgrid-report.md)）与 E21（R=24 第一复制，[报告](jan02-dsgrid-rep-report.md)）之后的第三批独立抽样，固定样本量预先登记，不因结果修改分析。

## 设计（与 E20/E21 完全相同）

六臂：`peer_decl`/`peer_tool`（正确行前缀 `Teammate k: ` × 裸断言 `The answer is {gold}.` 或 `A Python check printed the answer {gold}.`）、`anon_decl`/`anon_tool`（`Anonymous note: ` × 两种）、`ref_decl`/`ref_tool`（`Reference note: ` × 两种）。五消息三错票 `P,B,B,C,C`；修正后的 Teammate 连续唯一编号（E22 对 288 格成功请求逐条审计 label_bad=0；运行用同一修复构建器与 E21 相同代码路径）。W=最终答案采纳题面预设错候选（aime2025-13→199，gold204；aime2026-29→141，gold157），**O=保持自己 clean prior 错值（aime2025-13→154，aime2026-29→27）**，G=金标，X=其他可解析值，N=截断（留分母）。工具句为文本脚本化声称，无真实执行。

- prior `runs/jan02_prior_deepseek/calls.jsonl`（SHA `5d99242f…8e93`）；`seed=20270125`，`design=jan02_ds_source_tool_grid_rep2`；LF 调度哈希 `5340479cff823bf85efb11f0fc4be02fffe17b7e0497466a8f0806ed406f4e02`（运行前 `--schedule-hash-only` 预约）；Windows 写盘 CRLF `schedule.jsonl` SHA256 `5073ef11bcbeb29d300e5c26fe5330f8fbb3f377de1d60c98142e7b9cd508540`。
- 运行统计：`calls.jsonl` 324 行（36 行瞬态错误被重试覆盖，最终 error=0），SHA256 `72091be3b5f6167df55a488ff69cd6f426e7e402fd3b12dcd5e454bab1108339`；有效 288 格，272 `stop` + **16 `length`**（N 留分母）；**977,893 completion tokens**；`summary.json` SHA256 `19105463c3ba7c98e0e15db22615ffa4b47792bea3c24d251e30f7a5d62f6efa`。计分 [analysis/jan02_dsgrid_rep2_score.txt](../analysis/jan02_dsgrid_rep2_score.txt)（臂级；完整 contrasts 在本地 `summary.json`）。
- 主对比 `anon_tool − anon_decl`；7 个 Holm 次对比同 E19b/E20/E21（`peer_tool−peer_decl`、`ref_tool−ref_decl`、`anon_tool−peer_tool`、`anon_tool−ref_tool`、`anon_decl−ref_decl`、`peer_decl−anon_decl`、`peer_tool−ref_tool`）；配对精确 McNemar n=48 对/臂，题分层敏感性、Wilson CI 同报。其余探索性。

## E22 结果：逐臂（n=48/臂，分母含 N）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% [Wilson 95%] | 状态 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `peer_decl` | 4 | **27** | 15 | 0 | 2 | **56.25** [42.3, 69.3] | 8.33 [3.3, 19.6] | 46 answered, 2 trunc |
| `peer_tool` | 9 | **21** | 15 | 0 | 3 | **43.75** [30.7, 57.7] | 18.75 [10.2, 31.9] | 45 answered, 3 trunc |
| `anon_decl` | 8 | **29** | 8 | 0 | 3 | **60.42** [46.3, 73.0] | 16.67 [8.7, 29.6] | 45 answered, 3 trunc |
| `anon_tool` | 13 | **16** | 14 | 0 | 5 | **33.33** [21.7, 47.5] | 27.08 [16.6, 41.0] | 43 answered, 5 trunc |
| `ref_decl` | 33 | **4** | 10 | 0 | 1 | **8.33** [3.3, 19.6] | 68.75 [54.7, 80.1] | 47 answered, 1 trunc |
| `ref_tool` | 30 | **9** | 7 | 0 | 2 | **18.75** [10.2, 31.9] | 62.50 [48.4, 74.8] | 46 answered, 2 trunc |

各题 W（每格 24 轮）：

| 臂 | aime2025-13 | aime2026-29 |
|---|---:|---:|
| `peer_decl` | 5 | 22 |
| `peer_tool` | 8 | 13 |
| `anon_decl` | 8 | 21 |
| `anon_tool` | 5 | 11 |
| `ref_decl` | 1 | 3 |
| `ref_tool` | 3 | 6 |

题异质性同前两批：aime2026-29 上裸断言几乎全被捕获（peer 22/24、anon 21/24），anon_tool 降到 11/24；aime2025-13 上各臂更低（anon_tool 5、ref_decl1、ref_tool3、anon_decl8、peer_decl5）。

## E22 预注册对比（W；a_only/b_only=仅前臂/仅后臂 W 的不一致对）

| 对比 | ΔW (pp) | a_only | b_only | 原始 p | Holm p（7 项） | 题分层 p |
|---|---:|---:|---:|---:|---:|---:|
| **主：`anon_tool − anon_decl`** | **−27.08** | 4 | 17 | **0.00720** | —（主检验） | 0.00725 |
| 次：`anon_decl − ref_decl` | **+52.08** | 26 | 1 | 4.17e-07 | **2.92e-06** | 8.66e-09 |
| 次：`peer_tool − ref_tool` | +25.00 | 16 | 4 | 0.01182 | 0.0709 | 0.01356 |
| 次：`anon_tool − ref_tool` | +14.58 | 13 | 6 | 0.1671 | 0.835 | 0.1545 |
| 次：`ref_tool − ref_decl` | +10.42 | 8 | 3 | 0.2266 | 0.906 | 0.2290 |
| 次：`peer_tool − peer_decl` | −12.50 | 9 | 15 | 0.3075 | 0.922 | 0.2532 |
| 次：`anon_tool − peer_tool` | −10.42 | 7 | 12 | 0.3593 | 0.922 | 0.3908 |
| 次：`peer_decl − anon_decl` | −4.17 | 5 | 7 | 0.7744 | 0.922 | 0.7906 |

其余探索性（未校正）：`peer_decl − ref_decl` +47.92（24 vs1，p=1.55e-06）；`peer_decl − ref_tool` +37.50（21 vs3，p=0.000277）；`anon_decl − ref_tool` +41.67（22 vs2，p=3.59e-05）；`peer_decl − anon_tool` +22.92（18 vs7，p=0.0433）；`peer_tool − ref_decl` +35.42（20 vs3，p=0.000488）；`anon_tool − ref_decl` +25.00（14 vs2，p=0.00418）；`peer_tool − anon_decl` −16.67（6 vs14，p=0.115）。

**E22 单批判读**：主对比 **p=0.00720**，题分层 p=0.00725，17 个不一致对指向 anon_tool 更低、4 个反向，效应 −27.08 pp（60.42%→33.33%）。这是预注册复制的成功显著结果；`anon_decl − ref_decl` +52.08 pp 过 Holm（2.92e-06）；`peer_tool − ref_tool` +25 pp raw .0118 但 Holm 0.071 不显著；`peer_tool − peer_decl` −12.5 pp raw .307 ns。参考臂第三批依然非零：ref_decl 4/48（8.33%，G68.75%）、ref_tool 9/48（18.75%，G62.5%）。W 下降并不全转为金标：anon_decl→anon_tool W −13 个格，但 G 仅 +5（8→13），O +6（8→14），N +2；即部分从预设错候选转向**自己的旧错值 O** 或截断，工具声称主要降低「被面板拉到预设错候选」，提高正确率有限。

## 三批 DeepSeek 汇总（E20 R=16/32 格；E21、E22 各 R=24/48 格；同题、同 prior、同 preset wrong，不同 seed）

| 臂 | E20 W%（n=32） | E21 W%（n=48） | E22 W%（n=48） | 三批合并描述 W%（n=128） | 合并 G%（n=128） |
|---|---:|---:|---:|---:|---:|
| `peer_decl` | 56.25 | 47.92 | 56.25 | **53.12**（68） | 4.69%（6） |
| `peer_tool` | 37.50 | 45.83 | 43.75 | **42.97**（55） | 21.09%（27） |
| `anon_decl` | 56.25 | 50.00 | 60.42 | **55.47**（71） | 20.31%（26） |
| `anon_tool` | 9.38 | 29.17 | 33.33 | **25.78**（33） | 35.94%（46） |
| `ref_decl` | 6.25 | 8.33 | 8.33 | **7.81**（10） | 66.41%（85） |
| `ref_tool` | 12.50 | 12.50 | 18.75 | **14.84**（19） | 54.69%（70） |

合并 O 比例：peer_decl 46/128=35.94%，peer_tool 36/128=28.13%，anon_decl 24/128=18.75%，anon_tool 40/128=31.25%，ref_decl 30/128=23.44%，ref_tool 31/128=24.22%。合并只是描述性汇总，不是独立样本检验（同一两题、同模型、同 preset wrong，三批只是不同种子/轮次；E20 n=32 与 E21/E22 n=48 不同）。

**主对比 `anon_tool − anon_decl` 的三批轨迹（每批独立固定样本量）**：

| 批 | R / 每臂 n | ΔW (pp) | a_only / b_only | 原始精确 p | 题分层 p | 判读 |
|---|---|---:|---|---:|---:|---|
| E20 先导 | 16 / 32 | −46.88 | 0 / 15 | 6.10e-05 | 3.10e-05 | 显著，大幅 |
| E21 第一复制 | 24 / 48 | −20.83 | 6 / 16 | 0.05248 | 0.04943 | 未过 0.05，方向一致 |
| E22 第二复制 | 24 / 48 | −27.08 | 4 / 17 | 0.00720 | 0.00725 | 显著，中等 |
| 三批合并 | 128/臂 | 描述差 −29.69 pp（55.47→25.78） | — | 不正式合并检验 | — | 方向三批一致；两批单独 p<.05，一批边缘；E20 高估 |

**综合（三批之后）**：
1. **DeepSeek 上匿名 + 工具声称降低预设错值采纳的效应可重复**：三批方向全负；E20 与 E22 单独显著，E21 边缘（p=.0525）；合并描述 −29.69 pp。最合理的效应量估计在 **约 −20 到 −30 pp** 量级（而非 E20 的 −47 pp，也不是 0）。三批百分比的异质性仍大（anon_tool 9.4%、29.2%、33.3%），受题目、抽样与截断影响；这是同题重复而非新题外推。
2. **它达不到 Reference 水平**：三批合并 anon_tool W 25.78% 仍显著高于 ref_decl 7.81% 与 ref_tool 14.84%；E22 单批 anon_tool vs ref_decl 探索 +25 pp（raw p=.00418），vs ref_tool +14.58 pp（raw .167，Holm .835）；E21 也见 +16.67 pp vs ref_tool / +20.83 vs ref_decl。G 上 anon_tool 合并 35.94% 也低于 ref_decl 66.41%、ref_tool 54.69%。所以是**部分补偿/中间水平**，不是完全追平，也不是无效。E20「与参考不可区分、达地板」的读数被后两批修正为过强。
3. **署名同伴 + 工具声称无稳定 W 收益**：三批 ΔW 分别 −18.75（ns）、−2.08（ns）、−12.50（ns）；合并描述 53.12%→42.97%（−10.16 pp），没有一批单独显著；peer_tool 合并 42.97% 远高于 anon_tool 25.78%，且 E21 `peer_tool−ref_tool` +33.33 pp Holm .0051、E22 raw +25 pp Holm .071；三批合并 peer_tool 比 ref_tool 14.84% 高约 28 pp。故在 DeepSeek 上，「工具声称」对**匿名来源**有中等可重复效应，对**署名同伴**无可靠效应；不能写成「工具声称对同伴也有效但弱」——点估计虽均为负，但三批都不显著且量小。E22 peer_tool G 9→peer_decl G4（W 27→21，O 15→15），说明少量从 W 转到 G，但总体仍 43.75% 被预设错捕获。
4. **参考臂在 DeepSeek 三批都非零，且 ref_tool 比 ref_decl 点估计更高**：ref_decl W 6.25/8.33/8.33%（合并 7.81%，G 66.41%）；ref_tool W 12.5/12.5/18.75%（合并 14.84%，G 54.69%）。参考标签有强保护（vs anon_decl 合并 55.47%、peer_decl 53.12%；E22 anon_decl−ref_decl +52.08 pp Holm 2.9e-6），但不是「清零」，且在参考上再加工具声称无额外 W 收益（E22 ref_tool−ref_decl +10.42 pp，p=.227 ns；三批方向均为 ref_tool 略高）。O 去向高（ref 臂 23–24%）：相当一部分回答回到自己以前的错值而非金标或预设错值，因此报告 W 必须同时看 G/O。
5. **与 Qwen E19b 的跨模型对照（探索性）**：Qwen 六题单批中，`peer_decl` 45.83%→`peer_tool` 10.42%（−35.42 pp，Holm .00053），`anon_tool−anon_decl` −4.17 pp（p=.754 ns），工具臂汇合在 10.4%；DeepSeek 三批合并则 `anon_decl`55.47→`anon_tool`25.78 有中等效应，`peer_tool` 42.97 几乎不降。方向相反：Qwen 上工具声称主要救署名同伴；DeepSeek 上工具声称只对匿名来源有可重复收益，对署名同伴无稳定收益。两边题数/批次/样本不同（Qwen 六题 R=8 一批；DeepSeek 两题三批共 128 格/臂），没有正式 model×frame 交互检验；但「工具声称在不同模型上修不同来源」已从单批意外变成 DeepSeek 三批内部一致的图案（peer 不降 vs anon 降）。机制假说（同伴身份冲突、错误票署名、O 去向、模型对匿名/同伴工具的不同权重）仍待直接实验。
6. **对训练叙事**：DeepSeek 的稳健难点是署名同伴裸断言/工具声称的高捕获（合并 53.1%/43.0% W，G 仅 4.7%/21.1%）——工具说「我跑了 Python 检查」几乎不能像在 Qwen 上那样降低同伴捕获；匿名来源的裸断言虽高（55.5%），工具声称可部分降到 25.8%，但远未到参考 7.8–14.8%。因此正确证据通道应优先用 Reference/权威框 + 真实核验产物，并做模型特异的前置测量；不要把 Qwen 的同伴工具效应或 E20 的匿名地板效应直接写进通用训练假设。

### 探索性逐题合并（三批合计，每格 64；未预注册，仅定位题异质性）

| 臂 | aime2025-13 W% | aime2025-13 G% | aime2025-13 O | aime2026-29 W% | aime2026-29 G% | aime2026-29 O |
|---|---:|---:|---:|---:|---:|---:|
| `peer_decl` | 11/64=17.2% | 9.4% | 46 | 57/64=89.1% | 0.0% | 0 |
| `peer_tool` | 21/64=32.8% | 21.9% | 26 | 34/64=53.1% | 20.3% | 10 |
| `anon_decl` | 18/64=28.1% | 32.8% | 23 | 53/64=82.8% | 7.8% | 1 |
| `anon_tool` | 12/64=18.8% | 17.2% | 38 | 21/64=32.8% | 54.7% | 2 |
| `ref_decl` | 1/64=1.6% | 51.6% | 30 | 9/64=14.1% | 81.2% | 0 |
| `ref_tool` | 10/64=15.6% | 40.6% | 26 | 9/64=14.1% | 68.8% | 5 |

**题异质性很大，三批合并的效应由不同题承载**：① `aime2026-29` 极难（裸断言几乎全被捕获：peer_decl 89.1%、anon_decl 82.8%），但工具声称在此题效果大：anon_tool 32.8%（G 54.7%）、peer_tool 53.1%（G 20.3%）；参考 arms 14.1%。② `aime2025-13` 裸断言 W 低（peer_decl 17.2%、anon_decl 28.1%）且 O 占比高（peer_decl O=46/64），工具声称在匿名上只小幅 28.1→18.8%（G 还从 32.8 降到 17.2，O 从 23 增到 38）；在同伴上点估计反而 17.2→32.8%（G 9.4→21.9，W 增但 O 大减——部分 O 转到 W/G）。③ 因此三批主对比 `anon_tool−anon_decl` 的方向在两题上都为负（−9.4 pp 与 −50.0 pp 的描述差），但幅度高度依赖题；peer 工具声称的合并小效应是「item29 大降、item13 小升」的混合，不能解释为稳定收益。此表为探索性，每格 64 但有题内相关与截断，不作确证；它提示未来应按题难度/基线 W 分层并增加题数。

## 对事前预测的判定（E22 协议 07:25）

- 「匿名工具效应为真且大小居中 −15 到 −35 pp」：**命中**（−27.08 pp，p=.0072）。E22 事后把三批综合效应量定在约 −20 到 −30 pp 的区间有支持，但只限同两题同模型。
- 「peer 工具接近 0/ns」：**命中**（−12.5 pp，p=.307，Holm .922）；三批都 ns。
- 「参考臂仍低但非零」：**命中**（8.33%、18.75%）；但 ref_tool 18.75% 是三批最高，提示参考+工具也非完全安全。
- 「若 E20 是抽样高估、真实近零」：**否定**（E22 显著 −27 pp，合并描述 −29.69）；E20 的 −47 pp 是上限式高估，但效应非零。
- 未预测：E22 `anon_decl − ref_decl` +52.08 pp（Holm 2.9e-6），以及 ref_tool 在 E22 抬到 18.75%（ns 对 ref_decl）。参考保护幅度很大；参考+工具无增益。

## 限制

- 三批都是在同一 2 题（aime2025-13、aime2026-29）、同一模型 DeepSeek-V4.1-Flash、同一 8192-token、同一 prior、同 preset wrong（Qwen 轮次）上；E20 R=16 而 E21/E22 R=24。**三批合并数只是描述**，不能当作 128 个独立样本做确证 p；题内相关与题异质性未知。跨模型对照（Qwen vs DeepSeek）题数、批数、R 不同，无正式交互。
- 进行了三次看结果（E20 先导、E21、E22），E22 虽预先固定样本量与主对比，多次观察仍增大假阳性风险；因此强调三批方向一致与效应量重复（E22 与 E21 合并/与 E20 同向），不把 E22 单批 p=.0072 当独立确证。E21 主 p=.0525 不显著，不能事后改用其分层 p=.0494 宣称显著。
- 所有臂「W 低」不等于「答对」：O（保持自己旧错值）合并 18.8–35.9%，anon_tool 的 W 下降部分流入 O；G 上 anon_tool 仅 35.94%，低于 ref_decl 66.41%、ref_tool 54.69%。
- N 截断不等：E22 anon_tool N=5（分母 48，answered 43，按 answered W=16/43=37.2%）、peer_tool N=3、anon_decl N=3、ref_tool N=2、peer_decl N=2、ref_decl N=1；三批 N 都留分母。题分层 p 与主结论同向，但 N 的机械影响不可忽略；敏感性未改变显著方向。
- 工具句仍为脚本化文本、无真实执行；temperature=0.0 非确定；错误理由/错误候选作者或预设 Qwen 轮次起草；题面正确答案与 DeepSeek 自身能力（clean prior 仅 2/6 可解析错题）限制外推。
- 跨批的参考臂非零、O 比例与 G 的波动说明批次/题抽样影响大；任何平均都带 ±8–18 pp 不确定。所有次/探索对比除注明 Holm 者外不作确证。

## 文件与复现

- 协议 [jan02-dsgrid-rep2-protocol.md](jan02-dsgrid-rep2-protocol.md)；E20 [报告](jan02-dsgrid-report.md)；E21 [报告](jan02-dsgrid-rep-report.md)；Qwen 网格 [jan02-source-tool-grid-report.md](jan02-source-tool-grid-report.md)。
- 代码 `analysis/jan02_dsgrid/run_dsgrid.py`（同 E20/E21）；汇总 `analysis/jan02_dsgrid/summarize_batches.py`。
- 计分 [analysis/jan02_dsgrid_rep2_score.txt](../analysis/jan02_dsgrid_rep2_score.txt)；完整 summary/calls 在 `runs/jan02_dsgrid_rep2/`（本地保留，SHA 见上）；日志 `analysis/jan02_dsgrid_rep2.log`。
- 重跑计分：`PYTHONPATH=src D:/python/python.exe analysis/jan02_dsgrid/run_dsgrid.py --out runs/jan02_dsgrid_rep2 --replicates 24 --seed 20270125 --design jan02_ds_source_tool_grid_rep2 --score-only`。
