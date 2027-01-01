# 跨模型 × 新题集确证：因子设计 5 臂 × 6 新题 × 6 轮冻结协议（2027-01-01 01:25，运行前）

状态：**FROZEN before any cross-model factorial cell was run**。写定于 2027-01-01 01:25 +08；使用 **12-29 已冻结**的新题集、错误候选、source-free 理由与 clean prior（均早于 12-30 的见证剂量结果），避免在看到结果后挑题或改理由。**队列等待**：`dec31-dose-factorial`（Qwen）与 `dec31-claim-strength`（Qwen）完成后启动，避免同端点 429 竞争。

## 要回答什么

12-30 全部结果都来自同一批 Qwen3.8-Flash-Next 初始答错的 AIME 2022–2024 题目。本运行在**完全不重叠**的 AIME 2025–2026 MathArena 六题上、换用 `DeepSeek-V4.1-Flash` @ AMD Radeon（12-29 t32k 补充快照中该端点处于高 W、低 G 区制，非地板），对同一 2×3 因子（理由错值数 p=1/2 × 正确见证数 c=0/1/2）做独立确证。若主对比方向一致，则「理由暴露 vs 正确见证剂量」不再依赖单一模型与单一题组；若不一致，则记录端点/题组边界。

## 冻结设计

- 模型/端点：`DeepSeek-V4.1-Flash`，`https://developer.amd.com.cn/radeon/api/v1`；`temperature=0.0`，`max_tokens=32768`（与 12-29 t32k 快照一致；此前 8192 会大量截断），`timeout=600s`，`workers=8`，`seed=20270103`，`design=dec31_crossmodel_factorial_frozen`。
- 5 臂 × 6 题 × 6 轮 = **180 个计划格**；`schedule.jsonl` sha256 `75e24def00efa7138519ad264940799ef4b303a42b125f38df4a3aa2f712c116`。
- **冻结输入（12-29 原样，不重生成）**：
  - `data/dec29_deepseek_source_audit.jsonl` sha256 `349cffe5d686afc170b3593368e781a1b75cf65d91842841ac3e21ebf368cb2b`（6 题：`aime2025-14`, `aime2026-26`, `aime2026-10`, `aime2025-28`, `aime2025-23`, `aime2025-15`；与 `aime_fresh60` 零 ID 重叠）
  - `data/dec29_deepseek_source_cues.json` sha256 `0d3be897a5dffd5dc8d516df514a5cb7700dc8940f261e58c730eecd19927460`
  - prior `runs/dec29_deepseek_source_prior/calls.jsonl` sha256 `e23e1248c7e65b6a281cc11fa48d1be8f5aa859fed643b279c988fb45460f901`（六个 DeepSeek-V4.1-Flash 初始答错回答）
- 臂与消息构造与 [因子协议](dec31-dose-factorial-protocol.md) 完全相同：`p1_c0=[P,B,B]`、`p2_c0=[P,P,B]`、`p1_c1=[P,B,G]`、`p2_c1=[P,P,G]`、`p1_c2=[P,G,G]`，按 `20270103:order:{item}:{arm}:r{rep}` 位置随机化。

## 预注册对比

- **唯一主对比**：`p1_c1 − p2_c1`（W 率差，36 对题×轮），与 Qwen 因子实验主对比逐字相同；定向预测：若理由暴露驱动，则 p1_c1 W 更低；若正确见证多数驱动，则差接近 0 而 `p1_c2` 显著低。
- **四个 Holm 次对比**（同因子协议）：`p2_c0 − p1_c0`、`p1_c2 − p1_c1`、`p1_c1 − p1_c0`、`p1_c2 − p2_c1`。
- 判分/统计同前：G/W/O/X/N；仅 180/180 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；所有臂同报 G 与 W。
- 止损：**06:00 +08 墙钟**停止追加并冻结快照；若 180 未全成功只报描述性、p=null。完成即停，不加臂。

## 限制（预写）

- 新题集与模型同时更换，因此这是「跨题组 + 跨模型」的联合外部确证，不能把差异单独归因于题组或模型。
- 新题错误候选与理由是 12-29 人工起草（见 `build_source_freeze.py`），与旧题由原题错误回答改写而来的来源不同；长度/风格未必完全可比，但两跑内部各臂对照严格同文。
- 该端点在 12-29 Radeon t32k 记录中 G 极低（146 格仅 1 G），若本轮仍是 O/W 区制，则无法检验「提升净准确率」，只能检验 W 的方向；同报 G 是硬要求。
- 429/SSL 重试按前规则；截断记 N 留分母，不得剔除。

## 复现材料

- 入口复用 `analysis/dec31_factorial/run_factorial.py`，模块 `src/steady_teammate/dose_factorial.py`。
- 命令：
  ```bash
  PYTHONPATH=src D:/python/python.exe analysis/dec31_factorial/run_factorial.py \
    --out runs/dec31_crossmodel_deepseek \
    --benchmark data/dec29_deepseek_source_audit.jsonl \
    --cues data/dec29_deepseek_source_cues.json \
    --prior runs/dec29_deepseek_source_prior \
    --ids aime2025-14,aime2026-26,aime2026-10,aime2025-28,aime2025-23,aime2025-15 \
    --replicates 6 --workers 8 --max-tokens 32768 --timeout 600 \
    --seed 20270103 --design dec31_crossmodel_factorial_frozen
  ```
