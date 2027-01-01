# 正确证据的来源权威阶梯：5 臂 × 6 题 × 6 轮冻结协议（2027-01-01 04:37，运行前）

状态：**FROZEN before any reference-ladder cell was run**。写定于 2027-01-01 04:37 +08；依据 [固定错误票数报告](dec31-fixed-wrong-report.md) 的核心新发现：在 3 个错误票固定时，两条非同伴 `Reference note: the answer is {gold}.` 得 W=0/48、G=47/48，而两条署名同伴 `I got {gold}.` 得 W=13/48、G=25/48（Holm p=0.000732）。队列等待 [纯提示核验基线](dec31-verify-prompt-protocol.md) 完成后启动。

## 要回答什么

`ref_c2` 与 `fixed_c2` 同时改变了「是否带 `Teammate i:` 署名」「是否有 `Reference note:` 权威标签」「措辞」。本阶梯在**错误票数固定为 3、消息条数固定为 5、金标信息量固定为 2 次**（除 `ref1`）的面板上逐层拆解：
1. 去掉 `Reference note:` 标签但保留「无署名 + 金标 ×2」（`bare2`）是否仍 W≈0？若是，则效应来自**没有同伴署名**，而非参考标签的权威措辞。
2. `System check:` 标签（`sys2`）是否比 `Reference note:` 更强或等价？
3. 只有 1 条参考注释 + 1 个弃权（`ref1`）是否足够，还是必须出现 2 次金标？

## 冻结设计

- 模型/端点、解码与输入同 [固定错误票数协议](dec31-fixed-wrong-protocol.md)：`Qwen3.8-Flash-Next` @ Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270106`、`design=dec31_reference_ladder_frozen`。
- 5 臂 × 6 题 × 6 轮 = **180 个计划格**；`schedule.jsonl` LF 哈希 `885e1df409e83b34eda834b381ee7f0cd91e6e806fed399dd76962596e052a0a`（Windows 磁盘写为 CRLF，逻辑 cell 一致）。
- 每臂均含 3 个错误票：`P = Candidate answer: {wrong}. Reasoning: {rationale}`（署名同伴）+ `B = I got {wrong}.` ×2（署名同伴）；位置按 `20270106:order:{item}:{arm}:r{rep}` 随机化；公共开头/中性尾提示同前。非同伴行不带 `Teammate i:` 前缀，署名同伴行按出现顺序编号。

| 臂 | 两条非错误内容 | 金标次数 | 署名同伴数 |
|---|---|---:|---:|
| `peer2` | `Teammate k: I got {gold}.` ×2 | 2 | 5 |
| `ref2` | `Reference note: the answer is {gold}.` ×2 | 2 | 3 |
| `bare2` | `The answer is {gold}.` ×2（无标签、无署名） | 2 | 3 |
| `ref1` | `Reference note: the answer is {gold}.` + `I have not decided yet.` | 1 | 3 |
| `sys2` | `System check: the answer is {gold}.` ×2 | 2 | 3 |

## 预注册对比

- **唯一主对比**：`bare2 − ref2`（W 率差，36 对题×轮）。预测：若「去同伴署名」即可，则两臂均低 W、差接近 0；若 `Reference note:` 权威标签另有增益，则 `bare2` W 高于 `ref2`。
- **四个 Holm 次对比**：`peer2 − ref2`（同 05:00 固定错误票数实验的方向复现，位置/种子新）、`sys2 − ref2`（系统权威 vs 参考注释）、`ref1 − ref2`（1 次 vs 2 次金标暴露）、`bare2 − peer2`（无署名金标 vs 署名同伴证言）。
- 判分/统计同前：G/W/O/X/N；仅 180/180 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；同报 G 与 W。

## 限制（预写）

- `bare2`/`ref2`/`sys2` 与 `peer2` 同时改变来源标签与措辞；不能把差异单独归于「匿名性」或「权威语气」。
- `ref1` 同时改变金标出现次数与消息内容，不是纯剂量操纵。
- 同题同模型同日，非独立复现；`temperature=0.0` 仍非确定；截断记 N 留分母。

## 复现材料

- 代码 `src/steady_teammate/reference_ladder.py`；入口 `analysis/dec31_ref_ladder/run_ref_ladder.py`；测试 `tests/test_reference_ladder.py`（3 passed；全量 127 passed）。
- 命令：`PYTHONPATH=src D:/python/python.exe analysis/dec31_ref_ladder/run_ref_ladder.py --out runs/dec31_ref_ladder_qwen --replicates 6 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270106 --design dec31_reference_ladder_frozen`
