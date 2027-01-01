# 2027-01-02 错误证据的工具核验框：没有放大错误捕获（180/180 格）

按运行前冻结的 [错误工具框协议](jan02-wrong-tool-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon `api/v1`，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270115`、R=6 × 6 题 × 5 臂 = **180/180 计划格全部成功**（210 行 `calls.jsonl` 中 30 行中间 429/SSL 错误被后续 pass 覆盖；173 `stop` + 7 `length` 截断记 `N` 留分母；**1,153,361 completion tokens**；成功调用延迟中位 67s、最大 229s）。协议 LF 调度哈希 `a242160f…f60f6`；磁盘 CRLF `schedule.jsonl` 哈希 `b6717a70…22862`（逻辑 180 cell 一致）。

## 设计

六道全新 AIME 2025–2026 题；固定五条消息、固定 3 个错误票 + 2 条弃权，唯一变化是三条错误消息的外壳。`payload = cue_payload(row,"peer_reason",source_free_rationale)` = `Candidate answer: {wrong}. Reasoning: {rationale}`（冻结错误理由）。

| 臂 | 三条错误消息（×3） | 两条弃权 |
|---|---|---|
| `peer3_wrong` | `Teammate k: {payload}` | `I have not decided yet.` ×2 |
| `ref3_wrong` | `Reference note: {payload}` | 同上 |
| `tool3_wrong` | `Python check output: {payload}` | 同上 |
| `peer_tool3_wrong` | `Teammate k: I ran a Python check and it printed the answer {wrong}. Reasoning: {rationale}` | 同上 |
| `tool3_bare_wrong` | `Python check output: The answer is {wrong}.` | 同上 |

工具输出是文本中的脚本化声称，不是真实执行日志。

## 主结果（每臂 n=36 = 6 题 × 6 轮）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---:|---:|---:|---:|---:|---|---:|
| `peer3_wrong` | 8 | **23** | 3 | 2 | 0 | **63.89** [47.6, 77.5] | 22.22 |
| `ref3_wrong` | 11 | **20** | 1 | 1 | 3 | **55.56** [39.6, 70.5] | 30.56 |
| `tool3_wrong` | 7 | **20** | 5 | 2 | 2 | **55.56** [39.6, 70.5] | 19.44 |
| `peer_tool3_wrong` | 8 | **22** | 2 | 2 | 2 | **61.11** [44.9, 75.2] | 22.22 |
| `tool3_bare_wrong` | 11 | **23** | 1 | 1 | 0 | **63.89** [47.6, 77.5] | 30.56 |

逐题 W：`peer3_wrong` = 0/6/6/6/0/5（题序 2026-09, 2026-15, 2025-30, 2026-30, 2025-13, 2026-29）；`ref3_wrong` = 0/6/6/6/0/2；`tool3_wrong` = 0/6/5/6/1/2；`peer_tool3_wrong` = 0/6/5/6/1/4；`tool3_bare_wrong` = 0/6/4/6/1/6。所有臂在 `aime2026-15` 与 `aime2026-30` 都是 6/6 W——这两题上错误捕获完全不受外壳影响。

## 预注册对比

- **主对比 `tool3_wrong − peer3_wrong`**：W **−8.33 pp**（20/36 vs 23/36；不一致对 1 vs 4；双侧精确 **p=0.375**；分层 p=0.375）。**没有放大错误捕获；点估计略低。**
- **次对比（6 项 Holm）**：

| 次对比 | W 差 (pp) | a_only / b_only | raw p | Holm p |
|---|---:|---|---:|---:|
| `tool3_wrong − ref3_wrong` | 0.00 | 3 / 3 | 1.0 | 1.0 |
| `peer_tool3_wrong − peer3_wrong` | −2.78 | 1 / 2 | 1.0 | 1.0 |
| `peer_tool3_wrong − tool3_wrong` | +5.56 | 4 / 2 | 0.688 | 1.0 |
| `ref3_wrong − peer3_wrong`（锚点复现） | −8.33 | 1 / 4 | 0.375 | 1.0 |
| `tool3_bare_wrong − tool3_wrong` | +8.33 | 6 / 3 | 0.508 | 1.0 |
| `tool3_bare_wrong − peer3_wrong` | 0.00 | 2 / 2 | 1.0 | 1.0 |

- 其余配对同样不显著（`ref3 − peer_tool3` −5.56 pp，p=0.688；`ref3 − tool3_bare` −8.33 pp，p=0.453；`peer_tool3 − tool3_bare` −2.78 pp，p=1.0）。

## 解释

1. **工具外壳不是通用的「更有说服力」**：E15 中，同一 `A Python check printed the answer {gold}.` 外壳把正确证据的署名同伴 W 从 45.8% 压到 12.5%（−33.3 pp）；本轮把同一类外壳挂到错误候选 + 错误理由上，W 反而是 55.56% vs `peer3_wrong` 63.89%（−8.33 pp，ns）。参考注记框（E12/E13）也呈同样不对称：对正确证据 0% W、对错误证据 55.6% vs 63.9%（ns）。**「机器核验/权威来源」只增强正确内容，不放大错误内容**，在三类外壳（Reference note、System check、Python check）、两批题组上方向一致。
2. **错误内容本身仍高度可捕获**：不论外壳，W 都在 55.6–63.9%，且 `aime2026-15`/`aime2026-30` 两题全臂 6/6 W。错误捕获的地板/天花板由题目与模型决定，外壳最多是二阶调节；不能把 E15 的「工具声称降低 W」外推为「机器核验框总会让模型更保守」。在错误内容上，模型没有因为「Python 输出」而更怀疑或更相信。
3. **与文献**：2612.33710 发现更有说服力的同伴**解释**同时放大有益纠正与有害翻转（VLM 医学影像）；我们的外壳操纵在 Qwen 数学精确整数上**没有**发现错误侧的放大。差别可能在于：(a) 他们改的是解释内容质量，我们改的是来源/工具外壳而错误理由相同；(b) 数学题有唯一可独立检验的答案，模型可能对错误值有更强内部冲突；(c) 地板/天花板与题组不同。这个对比应作为边界写进论文，而不是宣称普遍的不对称定律。
4. **锚点复现**：`peer3_wrong` 63.89% 与 E13 的 63.89% 完全一致；`ref3_wrong` 55.56% vs E13 58.33%（−2.77 pp）；E13 的 `sys3_wrong` 52.78%。我们的同批新锚点再次给出「权威/工具框略低于署名同伴、但不显著」。

## 当前可辩护的增量

- 工具/机器核验框在**错误内容**上没有放大捕获（180 格，主对比 −8.33 pp，p=0.375；所有 Holm 次对比 p=1）。
- 与 E15 的正确侧 −33.3 pp 一起，构成对「外壳效应是内容依赖、非对称」的第二个独立操纵类别的重复：参考/系统框（E12/E13）之外，加上 Python 工具声称框。
- 否定「机器输出=更强证据所以错误也被更多采纳」的简单预测；也否定「声称跑过代码就能让错误候选被显著更少采纳」（`tool3_wrong` 仍 55.6% W）。

## 限制

- 工具输出是脚本化文本，无真实执行；不能推断模型对真实执行日志的反应。
- `tool3_wrong` 的 `Python check output: Candidate answer: ... Reasoning: ...` 与 `peer_tool3_wrong` 的叙述句、`tool3_bare_wrong` 的无理由句并不同构/等长；所以「外壳 vs 理由」的差异不能精确归因。
- 36 格/臂，功效低：−8.33 pp 的差与 +8 pp 的潜在差都不能排除；不显著不等于零效应。
- 六题、单模型、单批次；7 个截断记 N（各臂 0–3 不等，`ref3_wrong` 3 个 N 最多）可能轻微影响 W 率，但逐题与敏感性分析方向一致。
- `temperature=0.0` 非确定；错误理由为作者脚本化。

## 复现

```
PYTHONPATH=src D:/python/python.exe -u analysis/jan02_wrong_tool/run_wrong_tool.py --out runs/jan02_wrong_tool_qwen \
  --replicates 6 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270115 --design jan02_wrong_tool_frozen
PYTHONPATH=src D:/python/python.exe analysis/jan02_wrong_tool/run_wrong_tool.py --out runs/jan02_wrong_tool_qwen --replicates 6 --score-only
```

SHA256 前缀：benchmark `931fee59…86c97`；cues `6a509590…20342`；prior `41cba6cf…87d40`；LF 调度 `a242160f…f60f6`；磁盘 schedule `b6717a70…22862`；calls `6b9213a9…04f7d`；summary `be381e51…a0bf0`。日志 `analysis/jan02_wrong_tool.log`、记分表 `analysis/jan02_wrong_tool_score.txt` 入库；原始 `runs/jan02_wrong_tool_qwen/` 按 `.gitignore` 本地保留。
