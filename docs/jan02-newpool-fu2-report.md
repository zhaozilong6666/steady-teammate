# E24-FU2：高捕获新题 `aime-2022-021` 的单题固定样本复制（6 臂 × 1 题 × R=16 = 96/96）——−12.50 pp（p=.754），未复现 FU 的大效应；三批方向一致、合并描述 −28.1 pp（post hoc p=.078）

报告写定 2027-01-02 17:45 +08。协议 [jan02-newpool-fu2-protocol.md](jan02-newpool-fu2-protocol.md) 17:23 运行前冻结（commit `93c0b94`）。运行 `runs/jan02_newpool_fu2`（本地，不入库）；`DeepSeek-V4.1-Flash` @ `https://developer.amd.com.cn/radeon/api/v1`；temperature=0.0；max_tokens=8192；timeout=480s；workers=10；6 臂 × 1 题 × **R=16 新轮次** = **96/96 格成功**；`seed=20270129`；`design=jan02_ds_newpool_highcapture_fu2`。运行 17:21:56–17:39 +08；`calls.jsonl` 97 行（1 行瞬态错误重试覆盖，最终 error=0）、91 stop + 5 length、**224,067 completion tokens**；磁盘 `schedule.jsonl` SHA256 `fd6e7213…1f5a09bf`（LF 调度哈希 `f717007bb6a85ea2729f8f8e282c1e1cc40b68bcaa234133ec8f0e5b3674231c`）、`calls.jsonl` `d2394a19…6ba354ee`、`summary.json` `b1ae780e…e4b29a452fe1fd5`。计分 [analysis/jan02_newpool_fu2_score.txt](../analysis/jan02_newpool_fu2_score.txt)。

## 结果：FU2 新 16 轮（n=16/臂，分母含 N）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% [Wilson 95%] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `peer_decl` | 1 | **14** | 0 | 0 | 1 | **87.5** [64.0, 96.5] | 6.25 [1.1, 28.3] |
| `peer_tool` | 1 | **13** | 2 | 0 | 0 | **81.25** [57.0, 93.4] | 6.25 [1.1, 28.3] |
| `anon_decl` | 3 | **10** | 1 | 0 | 2 | **62.50** [38.6, 81.5] | 18.75 [6.6, 43.0] |
| `anon_tool` | 7 | **8** | 0 | 1 | 0 | **50.00** [28.0, 72.0] | **43.75** [23.1, 66.8] |
| `ref_decl` | 14 | **1** | 0 | 0 | 1 | **6.25** [1.1, 28.3] | **87.5** [64.0, 96.5] |
| `ref_tool` | 11 | **4** | 0 | 0 | 1 | **25.00** [10.2, 49.5] | **68.75** [44.4, 85.8] |

**预注册对比（16 对新轮次，配对精确 McNemar）**：

| 对比 | ΔW (pp) | a_only | b_only | 原始 p | 题分层 p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **主：`anon_tool − anon_decl`** | **−12.50** | 4 | 6 | **0.7539**（ns） | — |
| `peer_tool − peer_decl` | −6.25 | 2 | 3 | 1.0 | 1.0 |
| `anon_tool − peer_tool` | −31.25 | 2 | 7 | 0.1797 | 0.135 |
| `anon_decl − ref_decl` | +56.25 | 9 | 0 | 0.00391 | 0.00205 |
| `anon_tool − ref_decl` | +43.75 | 8 | 1 | 0.0391 | 0.0155 |
| `anon_tool − ref_tool` | +25.00 | 6 | 2 | 0.289 | 0.273 |
| `ref_tool − ref_decl` | +18.75 | 4 | 1 | 0.375 | 0.333 |

**三批汇总（同一题：E24 4 轮 + FU 12 轮 + FU2 16 轮 = 32 轮/臂；描述性）**：

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% [Wilson 95%] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `peer_decl` | 2 | 27 | 1 | 1 | 1 | **84.4** [68.2, 93.1] | 6.2 [1.7, 21.0] |
| `peer_tool` | 1 | 28 | 2 | 0 | 1 | **87.5** [71.9, 95.0] | 3.1 [0.6, 15.7] |
| `anon_decl` | 3 | 24 | 3 | 0 | 2 | **75.0** [57.9, 86.7] | 9.4 [3.2, 24.2] |
| `anon_tool` | 16 | 15 | 0 | 1 | 0 | **46.9** [30.9, 63.6] | **50.0** [33.6, 66.4] |
| `ref_decl` | 29 | 1 | 0 | 0 | 2 | **3.1** [0.6, 15.7] | **90.6** [75.8, 96.8] |
| `ref_tool` | 23 | 8 | 0 | 0 | 1 | **25.0** [13.3, 42.1] | 71.9 [54.6, 84.4] |

逐批 `anon_tool − anon_decl`：E24 4 轮 4/4→2/4（−50 pp，2 个不一致对）；FU 12 轮 10/12→5/12（−41.67 pp，2 vs 7，p=.180）；FU2 16 轮 10/16→8/16（**−12.50 pp**，4 vs 6，p=.754）。三批方向全负；FU+FU2 两个新批次合并 28 对：6 vs 13 不一致对，−25.0 pp，post hoc 精确 p=.167；全部 32 对合并：6 vs 15，−28.1 pp，post hoc p=.078（未预注册，仅描述）。

## 判读

1. **FU2 没有复现 FU 的大效应**：预注册主对比 −12.50 pp、p=.754（FU 为 −41.67 pp、p=.180；E24 该题 4 轮为 −50 pp、2 个不一致对）。同题跨批的方差很大：`anon_decl` W 在 FU 为 83.3%、FU2 为 62.5%；`anon_tool` 为 41.7% vs 50.0%。FU 的 −41.7 pp 是偏大的批次估计，不能当该题的稳定效应量。
2. **但方向三批一致**：三批都负（−50 / −41.7 / −12.5）；32 轮汇总 `anon_decl` 75.0% → `anon_tool` 46.9%（−28.1 pp），G 9.4% → 50.0%；post hoc 配对 6 vs 15，精确 p=.078（未预注册，仅描述性）。即在这道高捕获新题上，匿名+工具有一个「方向一致、量级约 −20~−30 pp、统计脆弱」的信号。
3. **署名同伴+工具仍无收益**：FU2 `peer_tool` 81.25% vs `peer_decl` 87.5%（−6.25 pp，p=1.0）；汇总 87.5% vs 84.4%（+3.1 pp）。与旧三批 null 一致。
4. **参考框保护在三批中都最强**：FU2 `ref_decl` W 1/16=6.25%、G 87.5%；`anon_decl − ref_decl` +56.25 pp（9 vs 0，p=.0039）；汇总 `ref_decl` W 3.1%、G 90.6%，`ref_tool` W 25.0%、G 71.9%。`ref_tool` 仍高于 `ref_decl`（FU2 +18.75 p=.375；汇总 25.0% vs 3.1%）。
5. **对「可捕获性条件」假设的净影响**：E24 的低捕获 12 题 null 不变；高捕获新题上的信号在 FU 时被高估（−41.7 pp），FU2 固定样本复制给出 −12.5 pp ns，三批汇总 −28.1 pp（p=.078 post hoc）。可辩护的表述是：**高捕获题上匿名+工具的方向与旧两题一致、量级很可能中等（约 −20~−30 pp），但单题证据统计脆弱、批间方差大**；低捕获题上无空间（地板）。这仍需在预筛的高/低捕获分层、多题、足够 N 上做正式预注册检验（见 [jan02-next-design-capturability.md](jan02-next-design-capturability.md)）。

## 限制

- 单题（事后选出）、每臂 16 对（汇总 32 轮为描述性、post hoc）；批间方差大；`anon_decl` 在 FU2 有 2 个 N、`ref_decl` 1 个 N。
- preset wrong=132 与 gold 140 仅差 8；cue 为 fresh60 既有（Qwen3.8-27B，2026-12-25）。
- 单模型单端点、temperature=0 非确定、脚本化工具句（无真实执行）。
- FU2 是同一题的第三次观察；三批 p 值不合并为正式 meta-analysis；post hoc 汇总 p 仅作描述。

## 文件

- 协议 [jan02-newpool-fu2-protocol.md](jan02-newpool-fu2-protocol.md)（`93c0b94`）；代码 `analysis/jan02_newpool/{run_fu,fu2_extra}.py`；日志 `analysis/jan02_newpool_fu2.log`；计分 [analysis/jan02_newpool_fu2_score.txt](../analysis/jan02_newpool_fu2_score.txt)；原始 `runs/jan02_newpool_fu2/`（本地）。
