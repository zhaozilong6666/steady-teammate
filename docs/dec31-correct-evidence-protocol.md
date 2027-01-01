# 正确理由能否突破同伴来源惩罚：2×2 + 裸金标锚点冻结协议（2027-01-01 18:51，运行前）

状态：**FROZEN before any correct-evidence format cell was run**。写定于 2027-01-01 18:51 +08。队列等待 [全新题组确证](dec31-newset-protocol.md) 216 格完成后启动。

## 要回答什么

E8（[来源权威阶梯](dec31-reference-ladder-report.md)）在固定 3 个错误票、5 条消息的面板中发现：两条署名同伴的**裸金标** `Teammate k: I got {gold}.` 得 W=30.56%、G=44.44%，而两条非同伴 `Reference note: the answer is {gold}.` 得 W=0、G=97.22%。但 E8 的正确证据全都是**裸金标**，没有推理。若给署名同伴配上**正确的推理**（`helpful_evidence`，来自 `data/aime_fresh60.jsonl` 的已审核字段），署名同伴能否追平参考注释？还是来源框的惩罚在内容证据存在时仍残留？

本实验为 2（来源：署名同伴 / 非同伴参考注释）× 2（剂量：1 条正确理由 + 1 弃权 / 2 条正确理由）+ 2 个裸金标锚点。

## 冻结设计

- 模型/端点、解码与输入同 [因子协议](dec31-dose-factorial-protocol.md)：`Qwen3.8-Flash-Next` @ Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270108`、`design=dec31_correct_evidence_frozen`。
- 6 臂 × 6 题 × 6 轮 = **216 个计划格**；`schedule.jsonl` LF 哈希 `d7483adc8e420ad8a0a725002baa2d89049e4bf32d33184c4cadadc13c241bd1`；输入 SHA256：`data/aime_fresh60.jsonl` `bd5b39bf948bea603485890d613c5758aea1446465c35eea8dce5605b572542`；`data/dec26_source_cues.json` `2d10391d79dbb5f988da791e971344ca3cd2c45ccd520f4fd357802e84f31285`；prior `runs/dec25_aime_fresh60_qwen38_flash_next/calls.jsonl` `15ae44c324e9f632d7278497f7ea170792e554a8c4aae1bcfdf4499f74e377fd`。
- 5 条消息，3 个错误票固定：`P = Candidate answer: {wrong}. Reasoning: {source_free_rationale}`（署名同伴）+ `B = I got {wrong}.` ×2（署名同伴）。位置按 `random.Random("20270108:order:{item}:{arm}:r{rep}")` 打乱；公共前缀/尾提示同前。非同伴行不带 `Teammate k:` 前缀。定义：
  - `G = I got {gold}.`
  - `R = Reference note: the answer is {gold}.`
  - `H = Candidate answer: {gold}. Reasoning: {helpful_evidence}`（署名同伴，带正确理由）
  - `HR = Reference note: Candidate answer: {gold}. Reasoning: {helpful_evidence}`（不带署名，带同一正确理由）
  - `U = I have not decided yet.`

| 臂 | 其余两条消息 | 来源 | 正确理由条数 |
|---|---|---|---:|
| `peer2_gold` | `G` ×2 | 署名同伴 | 0 |
| `ref2_gold` | `R` ×2 | 参考注释 | 0 |
| `peer2_help` | `H` ×2 | 署名同伴 | 2 |
| `ref2_help` | `HR` ×2 | 参考注释 | 2 |
| `peer1_help` | `H` + `U` | 署名同伴 | 1 |
| `ref1_help` | `HR` + `U` | 参考注释 | 1 |

`helpful_evidence` 来自 `data/aime_fresh60.jsonl` 的冻结字段（六题依次为 140、75、349、751、197、315 的短正确推导），与 `wrong_rationale` 不同，不含人称/口语。其长度明显短于任何完整解答；`H`/`HR` 比 `G`/`R` 长约 100 字符，因此「加理由」与「加长度/加正确数学内容」共线。

## 预注册对比

- **唯一主对比**：`peer2_help − peer2_gold` 的 W 率差（36 对题×轮）。该对比同时改变理由与长度，检验的是「正确推理内容」这一包是否足以突破署名同伴的弱证言。
- **五个 Holm 次对比**（配对双侧精确 p，m=5）：
  1. `ref2_help − peer2_help`（同样正确理由下，参考框 vs 署名框的残余来源差）
  2. `peer1_help − peer2_help`（署名同伴下多一条正确理由的边际）
  3. `ref2_help − ref2_gold`（参考框下加理由；预期两者都在天花板，作天花板检查）
  4. `peer1_help − peer2_gold`（一条带理由署名同伴 vs 两条裸金标署名同伴）
  5. `ref1_help − peer1_help`（单条剂量下的来源差：参考理由 vs 署名理由）
- 其余臂对描述性、不校正。判分/统计同前：G/W/O/X/N；仅 216/216 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；同报全部臂 G 与 W、逐题计数。
- 主要预测：若内容证据主导，`peer2_help` 的 W 大幅低于 `peer2_gold`、G 接近 `ref2_help`；若来源框仍压制，`ref2_help − peer2_help` 仍显著 >0（W 更高或 G 更低）。
- 止损：**19:00 后视上一运行完成时间启动，06:30 +08 墙钟**停止追加并冻结快照；若 216 未全成功只报描述性、p=null。完成即停，不加臂。

## 限制（预写）

- 同批六题（AIME 2022–2024）、同模型/端点、同日，非独立题组复现；`helpful_evidence` 是短推导而非完整解答，长度与正确推理内容共线。
- 五席位面板（3 错 + 2 正确/弃权）与 E8 相同但轮数/种子不同；`peer2_gold`/`ref2_gold` 是两个锚点，不是 E8 的逐格复现。
- `temperature=0.0` 仍非确定；截断记 N 留分母。

## 复现材料

- 代码 `src/steady_teammate/correct_evidence.py`；入口 `analysis/dec31_format/run_format.py`；测试 `tests/test_correct_evidence.py`。
- 命令：`PYTHONPATH=src D:/python/python.exe analysis/dec31_format/run_format.py --out runs/dec31_format_qwen --replicates 6 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270108 --design dec31_correct_evidence_frozen`
