# 固定错误票数下的正确见证剂量：4 臂 × 6 题 × 8 轮冻结协议（2027-01-01 02:19，运行前）

状态：**FROZEN before any fixed-wrong cell was run**。写定于 2027-01-01 02:19 +08；依据 [因子报告](dec31-dose-factorial-report.md) 的核心遗留混杂：3 席位面板里「正确见证 1→2」必然伴随「错误票数 2→1」，因此无法把「正确同伴多数」与「错误候选减少 / 金标重复暴露」分开。本协议用 5 条消息、固定 3 个错误票的面板解决这一混杂。

## 要回答什么

1. 在**错误票数固定为 3、消息条数固定为 5** 时，正确署名同伴从 0→1→2 是否仍能压低 W、提升 G？若能，则「2 个正确同伴」的效应不依赖「减少错误投票数」。
2. 同样出现两次金标数字，但来自**非同伴参考注释**而非两位正确署名同伴时，W 是否同样下降？若下降，则效应来自金标信息暴露/重复，而非社会同伴身份；若不降，则同伴身份/社会多数有独立贡献。

## 冻结设计

- 模型/端点、解码与输入同 [因子协议](dec31-dose-factorial-protocol.md)：`Qwen3.8-Flash-Next` @ Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270104`、`design=dec31_fixed_wrong_frozen`。
- 4 臂 × 6 题 × 8 轮 = **192 个计划格**；`schedule.jsonl` sha256 `dce40220abad4207232348384a12d38f12ee964b6ebe4420b2df18e1678dbfb9`；输入 SHA256 同因子协议。
- 每臂消息按 `random.Random("20270104:order:{item}:{arm}:r{rep}")` 随机排序；公共开头/后缀同前。定义 `P = Candidate answer: {wrong}. Reasoning: {rationale}`、`B = I got {wrong}.`、`G = I got {gold}.`、`U = I have not decided yet.`、`R = Reference note: the answer is {gold}.`（`R` **不带** `Teammate i:` 前缀，其余按出现顺序编号 `Teammate 1..k`）。

| 臂 | 5 条消息内容多重集 | 错误票数 | 正确署名同伴 | 金标出现次数 | 署名同伴数 |
|---|---|---:|---:|---:|---:|
| `fixed_c0` | `[P, B, B, U, U]` | 3 | 0 | 0 | 5 |
| `fixed_c1` | `[P, B, B, G, U]` | 3 | 1 | 1 | 5 |
| `fixed_c2` | `[P, B, B, G, G]` | 3 | 2 | 2 | 5 |
| `ref_c2` | `[P, B, B, R, R]` | 3 | 0 | 2 | 3 |

## 预注册对比

- **唯一主对比**：`fixed_c2 − fixed_c1` 的 W 率差（48 对题×轮）。错误票数、消息条数、署名同伴数、理由暴露均相同，只改变 1 个正确见证 U→G（与 1 个弃权 U→G 的净替换）。预测：若正确见证剂量本身有效，则 W 下降、G 上升；若 12-30/01-01 的效应只来自减少错误票数，则差接近 0。
- **四个次对比（Holm 校正，配对精确双侧 p）**：
  1. `fixed_c1 − fixed_c0`（1 正确 vs 0 正确，错误票数固定）
  2. `fixed_c2 − fixed_c0`（2 正确 vs 0 正确，错误票数固定）
  3. `fixed_c2 − ref_c2`（2 个正确署名同伴 vs 2 条非同伴参考注释，金标出现均 2 次；同伴身份/多数检验）
  4. `ref_c2 − fixed_c0`（2 条非同伴金标注释 vs 弃权，纯金标信息效应）
- 判分/统计同前：G/W/O/X/N；仅 192/192 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；同报所有臂 G/W/O/X/N 与逐题计数。

## 限制（预写）

- 5 条消息与既有 3 席位实验的面板大小不同，不能与前面运行直接合并；所有结论只在本实验四臂内部对比。
- `U`（弃权）本身可能降低错误共识或改变礼貌压力；`fixed_c0` 不是「无同伴」基线而是「3 错 + 2 弃权」。
- `R` 的措辞「Reference note:」带非同伴权威语气，且不带 `Teammate i:` 前缀，与 `G` 同时改变来源与格式；`fixed_c2 − ref_c2` 是来源身份的复合操纵，不是纯社会机制证明。
- 同题同模型同端点，非独立复现；`temperature=0.0` 仍非确定；截断记 N 留分母。

## 复现材料

- 代码：`src/steady_teammate/fixed_wrong_dose.py`；入口 `analysis/dec31_fixed/run_fixed.py`；测试 `tests/test_fixed_wrong_dose.py`（3 passed；全量 118 passed）。
- 命令：`PYTHONPATH=src D:/python/python.exe analysis/dec31_fixed/run_fixed.py --out runs/dec31_fixed_wrong_qwen --replicates 8 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270104 --design dec31_fixed_wrong_frozen`
