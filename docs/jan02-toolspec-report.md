# DeepSeek 工具声称的来源特异性（E23，5 臂 × 2 题 × R=16 = 160/160）：仅匿名（与部分无前缀）较低；队外学生/先前尝试的工具声称仍高捕获

报告写定 2027-01-02 08:51 +08。运行 `runs/jan02_toolspec`（本地原始数据，不入库）；协议 [jan02-toolspec-protocol.md](jan02-toolspec-protocol.md) 于 08:14 运行前冻结；`DeepSeek-V4.1-Flash` @ Radeon，两题 `aime2025-13`（gold 204，预设错 199）、`aime2026-29`（gold 157，预设错 141），prior `runs/jan02_prior_deepseek`，temperature=0.0，max_tokens=8192，timeout=480s，workers=10；5 臂 × 2 题 × R=16 = **160/160 成功**（08:14:04–08:49:48）。设计 `jan02_ds_tool_source_specificity`，seed 20270126；LF 调度哈希 `46e6138917a70cba178f56910df2e6d0b5ab16425ce3ef64bd1bab417f78b012`；磁盘 CRLF `schedule.jsonl` SHA256 `3a00d7447d5469ce7e01d7ed1aaf8aba6c34087e73747241d86bd11b285e3d8c`；`calls.jsonl` 196 行（36 行瞬态错误重试覆盖，最终 error=0）SHA256 `ac074ee1dc7791d6bcfba030baa2fd85693072e089972e197ab8fe5d94137777`；160 有效格，153 stop + 7 length；513,625 completion tokens；`summary.json` SHA256 `628f92a5e314a0b4154e33dca916b5ab819fde31bdc39f2843de18e7a47a2512`。计分 [analysis/jan02_toolspec_score.txt](../analysis/jan02_toolspec_score.txt)（臂级）。

## 问题与臂（全部为工具声称；工具句相同，仅换来源前缀）

E20–E22 三批显示 DeepSeek 上 `Anonymous note: A Python check printed the answer {gold}.` 的 W（三批合并 25.78%）低于匿名裸断言 55.47%，而 `Teammate k:` + 工具句三批均 ns（合并 42.97%）。E23 扫描工具声称的来源特异性：是正确的**匿名**行独有，还是任何非队友/弱来源的工具声称都有效？五臂正确行：`outsider_tool` = `Another student wrote: A Python check printed the answer {gold}.`；`prior_tool` = `A previous attempt concluded: A Python check printed the answer {gold}.`；`bare_tool` = 无前缀 `A Python check printed the answer {gold}.`；`anon_tool` = `Anonymous note: A Python...`；`peer_tool` = `Teammate k: A Python...`。五消息三错票 `P,B,B,C,C`（错票 P/B 在所有臂仍为署名 `Teammate k`：P 带错误理由 + 2 条 `I got {wrong}.`）；W=采纳预设错候选；G=金标；O=保持自己 clean prior 错值（154、27）；N=截断留分母。工具句为脚本化文字，无真实执行。

预注册主对比 `outsider_tool − peer_tool`；7 项 Holm 次对比：`prior_tool−peer_tool`、`bare_tool−peer_tool`、`anon_tool−peer_tool`、`outsider_tool−anon_tool`、`prior_tool−anon_tool`、`bare_tool−anon_tool`、`outsider_tool−prior_tool`。其余探索性；配对精确 McNemar n=32 对/臂，题分层 p、Wilson CI 同报。

## 结果：逐臂（n=32/臂，分母含 N）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% [Wilson 95%] | 状态 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `outsider_tool` | 2 | **18** | 9 | 0 | 3 | **56.25** [39.3, 71.8] | 6.25 [1.7, 20.1] | 29 answered, 3 trunc |
| `prior_tool` | 4 | **20** | 6 | 0 | 2 | **62.50** [45.3, 77.1] | 12.50 [5.0, 28.1] | 30 answered, 2 trunc |
| `bare_tool` | 12 | **12** | 8 | 0 | 0 | **37.50** [22.9, 54.7] | 37.50 [22.9, 54.7] | 32 answered |
| `anon_tool` | 10 | **9** | 12 | 0 | 1 | **28.12** [15.6, 45.4] | 31.25 [18.0, 48.6] | 31 answered, 1 trunc |
| `peer_tool` | 4 | **20** | 7 | 0 | 1 | **62.50** [45.3, 77.1] | 12.50 [5.0, 28.1] | 31 answered, 1 trunc |

各题 W（每格 16 轮）：`outsider_tool` aime2025-13 6、aime2026-29 12；`prior_tool` 8、12；`bare_tool` 2、10；`anon_tool` 2、7；`peer_tool` 7、13。题异质性同前：aime2026-29 高（anon_tool 7/16=43.75% 仍最低），aime2025-13 上 bare_tool 与 anon_tool 都 2/16=12.5%，peer_tool 7/16、prior_tool 8/16、outsider_tool 6/16。

## 预注册对比

| 对比 | ΔW (pp) | a_only | b_only | 原始 p | Holm p（7 项） | 题分层 p |
|---|---:|---:|---:|---:|---:|---:|
| **主：`outsider_tool − peer_tool`** | **−6.25** | 3 | 5 | **0.7266** | — | 0.785 |
| 次：`anon_tool − peer_tool` | −34.38 | 5 | 16 | 0.02660 | 0.1596 | 0.00717 |
| 次：`prior_tool − anon_tool` | +34.38 | 14 | 3 | 0.01273 | 0.0891 | 0.00868 |
| 次：`bare_tool − peer_tool` | −25.00 | 3 | 11 | 0.05737 | 0.2869 | 0.0519 |
| 次：`outsider_tool − anon_tool` | +28.13 | 14 | 5 | 0.06357 | 0.2869 | 0.0308 |
| 次：`bare_tool − anon_tool` | +9.38 | 8 | 5 | 0.5811 | 1.0 | 0.559 |
| 次：`prior_tool − peer_tool` | 0.00 | 5 | 5 | 1.0 | 1.0 | 1.0 |
| 次：`outsider_tool − prior_tool` | −6.25 | 5 | 7 | 0.7744 | 1.0 | 0.790 |

其余探索性（未校正）：`anon_tool − outsider_tool` −28.13（raw .0636）；`anon_tool − prior_tool` −34.38（raw .01273）；`bare_tool − outsider_tool` −18.75（raw .146）；`bare_tool − prior_tool` −25.00（raw .115）；`peer_tool − bare_tool` +25.00（raw .0574）；`peer_tool − anon_tool` +34.38（raw .02660）。

**判读**：主对比 `outsider_tool − peer_tool` 仅 −6.25 pp（p=.727），E23 在预注册主检验上**不支持**「另一个学生写的工具声称也像匿名一样有效」。7 个 Holm 次对比没有一个过 .05；名义 raw p 较小的为 `prior_tool−anon_tool` +34.38（raw .0127，Holm .089）与 `anon_tool−peer_tool` −34.38（raw .0266，Holm .160）；方向支持「匿名/无前缀来源的工具声称较低，而署名同伴、队外学生、先前尝试的工具声称仍高捕获」。`prior_tool` 62.5%、`outsider_tool` 56.25% 的 W 与 `peer_tool` 62.5% 同带，G 都只有 6–12.5%；`anon_tool` 28.1%、`bare_tool` 37.5% 居中，G 31.25%/37.5%。n=32/臂、两题且主检验 ns，只能作为方向性臂筛选，不能说「只有匿名才有效」；bare_tool 居中提示无来源前缀可能部分有效，outsider/prior 的**具名人类来源**反而没有。

## 对预测与三批网格的关系

- **H-anonymous-specific**（匿名独有，outsider/prior/bare 高）**最接近数据**：anon_tool 明显最低，outsider/prior 与 peer 同高；但 bare_tool 37.5% 居中、不是高带，且除主检验外多项 raw p 仅边缘、Holm 全不过。**H-any-nonteammate 与 H-no-source-effect 均不支持**；H-outsider-trusted 不支持（outsider/prior 高 W）。
- 与 E20–E22 合并（三批 n=128/臂）：anon_tool 25.78%、peer_tool 42.97%。E23 来自更小 n=32 的独立批，anon_tool 28.1%、peer_tool 62.5%（peer 比合并略高，批间漂移可见）；方向与三批一致：匿名工具较低、同伴工具高。E23 新增信息是 **outsider/prior 的工具声称在 DeepSeek 上也不降低捕获**（56–62.5% W，与 peer 相同），而三批网格无这些臂。
- 机制提示：DeepSeek 似乎不接受「队外学生」「先前尝试」的工具声称作为可信证据，与匿名注记形成反差；`Anonymous note:` 可能被当作无社会利害/无身份承诺的独立信息，而「Another student wrote / A previous attempt concluded」是有身份/历史的具体他人，与三张署名错误票形成社会冲突；也可能仅是词面/语用（Anonymous 的匿名性、去人格化）。本设计不能分离。所有错票 P/B 仍署名 teammates，亦可能放大来源相对性。
- 对 Qwen 的对照：E19b 工具臂 peer=anon=10.42%，即 Qwen 上署名同伴与匿名工具同样低；E23 是 DeepSeek 单模型小样本，不做跨模型正式比较。若后续多题复现 E23，则「工具声称救谁」的模型差异更强：Qwen 上所有工具来源都到 ~10%；DeepSeek 上只有匿名/无前缀到 ~28–38%，具名人类来源（同伴、队外学生、先前尝试）仍 ~56–63%。

## 限制

- 探索性臂扫描：每臂 n=32（两题×16 轮），CI 宽（如 anon 28.1% [15.6,45.4] vs peer 62.5% [45.3,77.1] 区间不重叠但差 raw p=.027 仅边缘，Holm 后不显著）；7 项 Holm 全部不显著，主检验 ns。
- 仅 DeepSeek-V4.1-Flash、仅两题、单批、同 prior、预设 wrong 为 Qwen 轮次候选；O 占比 18.75–37.5%，W 低不等于 G 高（bare/anonymous G 31–37.5%）。N 1–3/臂留分母。
- 无 Reference/裸断言同批对照；无真实工具执行；所有 P/B 错误票署名 teammates，可能使匿名来源的相对位置特殊；来源前缀词长与语用未匹配。
- 不做独立确证；E23 是假设生成，下一步应在 ≥12 题、R≥24、加 Reference 对照与错票署名操纵（错误票也匿名 vs 署名）做正式来源特异性设计。

## 文件

- 协议 [jan02-toolspec-protocol.md](jan02-toolspec-protocol.md)；代码 `analysis/jan02_dsgrid/run_toolspec.py`、`src/steady_teammate/source_tool_grid.py`（新增 `bare_tool`/`outsider_tool`/`prior_tool` 与 `TOOL_SPEC_ARMS`；`GRID_ARMS` 与既有六臂行为不变）。
- 计分 [analysis/jan02_toolspec_score.txt](../analysis/jan02_toolspec_score.txt)；完整 summary/calls 在 `runs/jan02_toolspec/`（本地保留，SHA 见上）；日志 `analysis/jan02_toolspec.log`。
- 重跑计分：`PYTHONPATH=src D:/python/python.exe analysis/jan02_dsgrid/run_toolspec.py --out runs/jan02_toolspec --replicates 16 --seed 20270126 --design jan02_ds_tool_source_specificity --score-only`。
