# 新题组上的金标措辞 × 来源标签复现：6 臂 × 6 题 × 6 轮冻结协议（2027-01-01 20:50，运行前）

状态：**FROZEN before any new-set label-wording cell was run**。写定于 2027-01-01 20:50 +08。队列等待 [带理由断言措辞实验](dec31-reasoned-assertion-protocol.md) 216 格完成后启动。

## 要回答什么

旧六题 E9（[金标措辞报告](dec31-label-wording-report.md)）发现：同为 `The answer is {gold}.`，`Teammate k:` 标签 W=16.67% vs `Reference note:` 标签 W=0（+16.67 pp，p=0.031）；而在 `Reference note:` 标签下，`I got {gold}.` 反而 W=36.11%，远差于 `The answer is` 的 0%（Holm p=0.00122）；`Teammate` 标签下两种措辞均为 16.67%。本实验在 [新题组](dec31-newset-report.md) 的同一 6 道 AIME 2025–2026 题（`aime2026-09`, `aime2026-15`, `aime2025-30`, `aime2026-30`, `aime2025-13`, `aime2026-29`）上原样复现这 6 臂，检验标签 × 语体交互是否跨题组成立。

## 冻结设计

- 模型/端点：`Qwen3.8-Flash-Next` @ Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270111`、`design=dec31_newset_label_frozen`。
- 6 臂 × 6 题 × 6 轮 = **216 个计划格**；`schedule.jsonl` LF 哈希 `d7bb4ce44ad2837518636cf7a2cdfabfe5b78a37c15b1ee2f02519b6e49120de`。
- 冻结输入：[dec31-newset-protocol.md](dec31-newset-protocol.md) 所列 6 题 benchmark (`data/dec31_new6_benchmark.jsonl`)、`data/dec31_new6_cues.json`、prior `runs/dec31_new6_qwen_prior/calls.jsonl`；哈希见该协议。消息构造与 `src/steady_teammate/label_wording.py` 逐字节相同（5 条消息、3 固定错误票）；位置按 `random.Random("20270111:order:{item}:{arm}:r{rep}")` 打乱。
- 6 臂与 E9 完全相同：`peer_igot`、`peer_answer`、`ref_igot`、`ref_answer`、`bare_answer`、`sys_answer`（定义见 [E9 协议](dec31-label-wording-protocol.md)）。

## 预注册对比

- **唯一主对比**：`peer_answer − ref_answer` 的 W 率差（36 对题×轮，同句 `The answer is {gold}.` 只变标签）。定向预测：若标签有独立代价，peer > ref。
- **五个 Holm 次对比**（配对双侧精确 p，m=5；与 E9 完全同名）：
  1. `ref_igot − ref_answer`（参考框下第一人称 vs 第三人称措辞）
  2. `ref_igot − peer_igot`（第一人称措辞下参考标签 vs 同伴标签）
  3. `peer_answer − bare_answer`（同伴标签 vs 无标签，同句）
  4. `peer_igot − peer_answer`（同伴框内措辞）
  5. `sys_answer − ref_answer`（系统检查 vs 参考注释）
- 判分同前：G/W/O/X/N；仅 216/216 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；同报 G 与 W、逐题计数。
- 止损：**21:40 前后启动，06:30 +08 墙钟**停止追加并冻结快照；若 216 未全成功只报描述性、p=null。完成即停，不加臂。

## 限制（预写）

- 新题组 6 题、单模型、单日；错误候选为作者脚本化，不是模型真实错误；`ref_igot` 语用不自然。
- 两批题组来源与错误候选生成方式不同，不能合并 p；只能看方向与区间。
- `temperature=0.0` 仍非确定；截断记 N 留分母。

## 复现材料

- 复用 `src/steady_teammate/label_wording.py` 与 `analysis/dec31_label/run_label.py`（带 `--benchmark/--cues/--prior/--ids`）。
- 命令：
  ```bash
  PYTHONPATH=src D:/python/python.exe analysis/dec31_label/run_label.py \
    --out runs/dec31_newset_label_qwen \
    --benchmark data/dec31_new6_benchmark.jsonl --cues data/dec31_new6_cues.json \
    --prior runs/dec31_new6_qwen_prior \
    --ids aime2026-09,aime2026-15,aime2025-30,aime2026-30,aime2025-13,aime2026-29 \
    --replicates 6 --workers 10 --max-tokens 8192 --timeout 480 \
    --seed 20270111 --design dec31_newset_label_frozen
  ```
- 输出：`runs/dec31_newset_label_qwen/{calls.jsonl,schedule.jsonl,run_meta.json,summary.json}`；日志 `analysis/dec31_newset_label.log`；记分表 `analysis/dec31_newset_label_score.txt`。
