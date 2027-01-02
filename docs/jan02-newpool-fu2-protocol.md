# E24-FU2：高捕获新题 `aime-2022-021` 的单题预注册复制（6 臂 × 1 题 × R=16 = 96 格，运行前冻结）

状态：**FROZEN before any `jan02_newpool_fu2` cell was run**。写定 2027-01-02 17:23 +08。

## 目的

E24-FU（`runs/jan02_newpool_fu`，seed 20270128，R=12 新轮次，72/72）在唯一高捕获新题 `aime-2022-021` 上看到旧模式再现：`anon_decl` W 83.3%（10/12）→ `anon_tool` 41.7%（5/12），差 −41.67 pp，但配对精确 McNemar n=12 对 **p=.1797 ns**（2 vs 7 不一致对）；`peer_tool` 100% vs `peer_decl` 83.3%（+16.67，p=.5）；`ref_decl` 0/12 W、G 91.7%。与 E24 该题 4 轮合并（描述性 n=16/臂）anon_decl 87.5% → anon_tool 43.8%。

E24-FU2 用一个**新的固定 seed、固定样本量**的独立批次复制（不是「跑到显著为止」）：同一题、同六臂、同消息构建器，R=16 新轮次（96 格），主对比 `anon_tool − anon_decl`。无论结果如何均按计划报告。

## 设计

- 模型/端点/参数同 E24 与 E24-FU：`DeepSeek-V4.1-Flash` @ `https://developer.amd.com.cn/radeon/api/v1`；temperature=0.0；max_tokens=8192；timeout=480s；workers=10；max_passes=4。
- 题：仅 `aime-2022-021`（gold 140，预设错 132，O=150；`data/jan02_newpool_benchmark.jsonl` + `data/jan02_newpool_cues.json` + `runs/jan02_newpool_prior/calls.jsonl`，与 E24/E24-FU 完全相同）。
- 六臂 `peer_decl`/`peer_tool`/`anon_decl`/`anon_tool`/`ref_decl`/`ref_tool`；`build_grid_messages` 未改动。
- **R=16 新轮次** = 96 格；`seed=20270129`；`design=jan02_ds_newpool_highcapture_fu2`；输出 `runs/jan02_newpool_fu2`。
- 命令：`D:/python/python.exe analysis/jan02_newpool/run_fu.py --out runs/jan02_newpool_fu2 --replicates 16 --seed 20270129 --design jan02_ds_newpool_highcapture_fu2 --workers 10`。
- LF 调度哈希（96 cells）：`f717007bb6a85ea2729f8f8e282c1e1cc40b68bcaa234133ec8f0e5b3674231c`。
- 结局 W=132、G=140、O=150、X 其他、N 截断（留分母）。

## 预注册分析（探索性——单题、事后选出的高捕获题）

- **主对比**（16 对新轮次配对精确 McNemar，双尾 α=.05）：`anon_tool − anon_decl`。
- 关键次对比（未校正，探索性）：`peer_tool − peer_decl`、`anon_tool − peer_tool`、`anon_decl − ref_decl`、`ref_tool − ref_decl`。
- 与 E24（4 轮）+ E24-FU（12 轮）该题合并的描述性每臂 n=32（只作描述；不替代新 16 对主检验）。
- 报告逐臂 G/W/O/X/N、Wilson CI、逐轮计数。

## 事前预测（来自 E24-FU）

- 若 FU 的 −41.7 pp 方向/量级为真：主对比预期为负（约 −30 到 −45 pp）；按 FU 的不一致对拆分（2:7 ≈ 22:78），16 对新轮次预计约 8–12 个不一致对，双尾 p 预计在 .02–.10 左右，可能过或不过 .05——无论结果都如实报告。
- `peer_tool − peer_decl`：预期 ≥0（无收益，FU 为 +16.67）。
- `ref_decl`：预期 W 低（0–2/16）、G 高。
- 若主对比接近 0 或方向反转 → FU 的 −41.7 pp 不可靠，单题高捕获故事受挫。

## 限制

- 单题、事后选出、探索性；每臂仅 16 对；cue 为 fresh60 既有（preset wrong=132 与 gold 140 仅差 8）；单模型单端点；temperature=0 非确定；脚本化工具句、无真实执行；未做预筛分层，不替代在独立高捕获层上的正式预注册检验。

## 文件

- 本协议；运行脚本 `analysis/jan02_newpool/run_fu.py`（同一脚本，参数不同）；输出 `runs/jan02_newpool_fu2/`（本地，不入库）；日志 `analysis/jan02_newpool_fu2.log`；计分 `analysis/jan02_newpool_fu2_score.txt`。
