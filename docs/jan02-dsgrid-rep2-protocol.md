# DeepSeek 来源 × 工具声称网格的第二次独立复制（E22，R=24，288 格，运行前冻结）

状态：**FROZEN before any `jan02_dsgrid_rep2` cell was run**。写定 2027-01-02 07:25 +08，紧随 E21（`runs/jan02_dsgrid_rep`，R=24，288/288）完成之后。

## 目的

E20（R=16，n=32/臂）主 `anon_tool − anon_decl` = −46.88 pp（p=6.10e-05）；预注册复制 E21（R=24，n=48/臂）同对比 = −20.83 pp（6 vs 16 不一致对，raw 精确 p=0.05248，未过 0.05；题分层 p=0.04943）。E20 与 E21 方向一致，但效应量相差一倍多，E21 恰在阈值边缘；E20 的 peer 工具下降（−18.75 ns）在 E21 归零（−2.08 ns）。本次第二轮复制用新 seed、同样 R=24，在同一两题上估计主对比的真实大小与稳健性：不是「跑到显著为止」，而是一次预先固定样本量的第三批独立测量，用于给出效应量的重复分布与合计描述；无论结果如何均按计划报告。

## 设计与对比（与 E20/E21 相同）

- 模型/端点：`DeepSeek-V4.1-Flash` @ `https://developer.amd.com.cn/radeon/api/v1`；temperature=0.0；max_tokens=8192；timeout=480s；workers=10；max_passes=4。
- 题：`aime2025-13`（gold 204，题面 wrong_answer 199）、`aime2026-29`（gold 157，wrong_answer 141）；prior `runs/jan02_prior_deepseek/calls.jsonl`（SHA256 `5d99242fabf9cfcb4f51702d08801576285929d46d45f0151b86a32b395f8e93`）。W=采纳预设错候选；O=保持自己 clean prior 错值（154、27）；G=金标；X=其他；N=截断留分母。
- 六臂 `peer_decl`/`peer_tool`/`anon_decl`/`anon_tool`/`ref_decl`/`ref_tool`，文本/面板/`Teammate k` 修正编号与 E19/E20/E21 完全相同；工具句是脚本化文字，无真实执行。
- **R=24**，6 × 2 × 24 = **288 格**；`seed=20270125`；`design=jan02_ds_source_tool_grid_rep2`；运行 `analysis/jan02_dsgrid/run_dsgrid.py --out runs/jan02_dsgrid_rep2 --replicates 24 --workers 10 --seed 20270125 --design jan02_ds_source_tool_grid_rep2`。
- LF 调度哈希（288 cells）：`5340479cff823bf85efb11f0fc4be02fffe17b7e0497466a8f0806ed406f4e02`（`--schedule-hash-only` 预约）；磁盘 CRLF 以实际文件 hash 为准。
- 分析：`analyze_grid_audit`，配对精确 McNemar n=48 对/臂，题分层敏感性与 Wilson CI。
- 主对比 `anon_tool − anon_decl`（双尾）。次对比 7 项 Holm 与 E19b/E20/E21 完全相同：`peer_tool−peer_decl`、`ref_tool−ref_decl`、`anon_tool−peer_tool`、`anon_tool−ref_tool`、`anon_decl−ref_decl`、`peer_decl−anon_decl`、`peer_tool−ref_tool`。其余探索性。

## 事前预测（基于 E20、E21）

- 若匿名工具效应为真且大小居中：预期 `anon_tool − anon_decl` 为负，约 −15 到 −35 pp；在 n=48 对/臂且不一致对 ~20–25 时，双尾 p 预计 <0.05 的概率中等但不保证；`anon_tool` 可能仍高于 ref（部分补偿，非地板）。
- 若 E20 的 −47 pp 是抽样高估、真实效应近零：主对比不显著且点估计接近 0 或方向反转；则三次结果呈 E20 极端、E21/E22 接近零。
- peer 工具声称：基于 E21（−2.08 pp）与 E20 的 ns，预期 `peer_tool − peer_decl` 仍接近 0/ns；`peer_tool − ref_tool` 仍正（署名同伴+工具高捕获）。
- 参考臂：基于 E20（2/32,4/32）与 E21（4/48,6/48），预期 W 仍低但非零（合计约 4–12%），G 约 45–70%；O 仍高。若参考回到 0/48 也如实报告。
- 不做中途 peek 后的样本量更改；E22 完成后再与 E20/E21 并列报告（合并/加权描述仅为事后，不作确证）。

## 限制

同 E20/E21：两题、同 prior、同 preset wrong（Qwen 轮次候选）、同模型单端点、temperature=0 非确定、N 留分母；三批非独立新题，只是同题重复测量。三批 p 值不合并为正式 meta-analysis；不因多跑一次而把「显著」当预注册确认，也不把「不显著」当无效应。
