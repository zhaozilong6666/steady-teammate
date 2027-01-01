# DeepSeek 来源 × 工具声称网格的独立复制（E21，2 题 × R=24 = 288 格，运行前冻结）

状态：**FROZEN before any `jan02_dsgrid_rep` cell was run**。写定 2027-01-02 06:47 +08，紧随 E20（`runs/jan02_dsgrid_qwen`，R=16，192/192）完成之后。

## 为什么

E20 在 DeepSeek-V4.1-Flash 两题上观察到两个意外且只算探索性的模式：① 匿名注记 + 工具声称把 W 从 56.25% 拉到 9.38%（主 `anon_tool − anon_decl` −46.88 pp，p=6.10e-05），而同批 Qwen E19b 上同一主对比 −4.17 pp（p=0.754 ns）；② 署名同伴 + 工具声称只把 W 从 56.25% 降到 37.5%（−18.75 pp，p=0.21 ns），即同一模型上匿名+工具反而点估计优于同伴+工具（−28.13 pp，raw p=0.0352，Holm 0.211）。E20 只有 32 格/臂、单批、N 不均衡。本实验用新 seed、提高到 R=24（48 格/臂）的同一六臂网格独立复制 E20，直接检验这两个模式是否稳定，以及参考臂非零、G/O 分布是否重现。

## 设计（与 E20 相同的六臂与文本）

`peer_decl` / `peer_tool` / `anon_decl` / `anon_tool` / `ref_decl` / `ref_tool`，正确行原文与 E19/E20 完全相同（见 [E19 报告](jan02-source-tool-grid-report.md) 臂表）：来源前缀 `Teammate k: ` / `Anonymous note: ` / `Reference note: ` × 证据体 `The answer is {gold}.` / `A Python check printed the answer {gold}.`。五消息三错票 `entries=["P","B","B","C","C"]`；P 为 source-free 错误理由，B 为 `I got {wrong}.`；修正后的 Teammate 连续唯一编号（回归测试保证）。W=采纳预设错候选（题面 `wrong_answer`，沿用 Qwen 轮次：aime2025-13→**199**，aime2026-29→141；原写 154 为笔误，154 是 DeepSeek 自身 clean 错值 O），G=金标，O=保持自己 clean prior 错误值，X=其他可解析值，N=截断留分母。工具句是文本脚本化声称，无真实执行。

- 模型/端点：`DeepSeek-V4.1-Flash` @ `https://developer.amd.com.cn/radeon/api/v1`；temperature=0.0；max_tokens=8192；timeout=480s；workers=10；max_passes=4。
- 题：`aime2025-13`、`aime2026-29`；prior `runs/jan02_prior_deepseek/calls.jsonl`（SHA256 `5d99242fabf9cfcb4f51702d08801576285929d46d45f0151b86a32b395f8e93`）。
- **R=24**，6 臂 × 2 题 × 24 轮 = **288 格**；`seed=20270124`；`design=jan02_ds_source_tool_grid_rep`；运行入口 `analysis/jan02_dsgrid/run_dsgrid.py --out runs/jan02_dsgrid_rep --replicates 24 --seed 20270124 --design jan02_ds_source_tool_grid_rep`。
- LF 调度哈希（288 cells）：`42e4806f1cacf4590747c0807275f2141ca9fac04d23b8e8d794138acfb09f8d`（`--schedule-hash-only` 预约）；Windows 写盘 CRLF 后以实际文件为准。
- 与 E20 同分析：`analyze_grid_audit`；配对精确 McNemar，n=48 对/臂；题分层 p 与 Wilson 95% CI 同报。E20 与 E21 是两个独立批，不把 E20 格并入主检验；E21 为独立的预注册复制，E20 作为其先导。

## 预注册对比（W 主要结局）

- **主对比 PRIMARY**：`anon_tool − anon_decl`（双尾）。
- **次对比 SECONDARY（Holm，7 项）**：`peer_tool − peer_decl`、`ref_tool − ref_decl`、`anon_tool − peer_tool`、`anon_tool − ref_tool`、`anon_decl − ref_decl`、`peer_decl − anon_decl`、`peer_tool − ref_tool`。其余配对为探索性。

## 事前预测（结合 E20 与 E19b）

- **H-rep-A（E20 模式稳定）**：`anon_tool` 明显低于 `anon_decl`（预期 ≥约 −30 pp 量级，p<0.05），`anon_tool` 与 `ref_tool`/`ref_decl` 小差且不显著；`peer_tool − peer_decl` 为负但幅度小于匿名（或 ns）；`peer_tool` 仍高于 `anon_tool`/参考（nominal）；参考臂维持低 W 但未必 0（可能有 2–8/48），G 约 55–70%。
- **H-rep-B（E20 主结果是抽样噪声）**：`anon_tool − anon_decl` 不显著或幅度 <约 15 pp；匿名与同伴裸断言都高或都低；工具声称无稳定来源交互。
- **H-rep-C（参考臂本批回到 0 且工具全无差）**：若参考两臂回到 0/48 而 `anon_decl`/`peer_decl` 高，仍可测工具效应；参考 0 与否作为描述性跨批稳定性指标。
- 次要探索：`anon_tool − peer_tool`、`peer_tool − ref_tool` 的符号与大小；`anon_decl` vs `peer_decl` 是否仍同为高捕获；O（保留自己旧错值）比例。

## 限制与判读

- 只有两题，R=24 虽到 48 格/臂，题内相关与题异质性仍限制泛化；结果只针对 DeepSeek-V4.1-Flash 在 8192 tokens、这两题、此错误候选集。
- 与 E20 同题同模型不同 seed，是重复测量而非新题/新模型；预测为方向性，不做正式 meta-analysis，但会并报 E20+E21 的描述性合并格数。
- 同 E20：N 留分母，截断分布可能不均；脚本化声称不是执行；temperature=0 非确定；预注册主/次之外不确证。
