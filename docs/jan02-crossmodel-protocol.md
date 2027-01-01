# 跨模型边界：DeepSeek-V4.1-Flash 上新六题子集的中性来源阶梯（探索性，冻结于运行前）

状态：**FROZEN before any `jan02_cross_deepseek` cell was run**。写定于 2027-01-02 03:52 +08。

## 缘由与选品（不是确证性跨模型复现）

- 原计划在非 Qwen 模型上完整复现六题中性来源阶梯。先行探测（`runs/jan02_model_screen6/`，`screen_models.py`，8192 tokens）发现 Radeon 上多数替代模型为超长思考模型，在 8192 或 32768 tokens 预算下 `content` 为空（`finish=length`）或单请求超 420s：Qwen3.8-27B 单题 203s/8192 截断；Qwen4-35B-A3B 125s 截断；GLM-5.3-Flash 124s 截断；Gemma-4-31B-IT 与 MiMo-V2.6-Flash 单题 >400s 超时；`analysis/jan02_screen_probe.log` 有原始输出。**这些模型不进入主运行**。
- `DeepSeek-V4.1-Flash` 在 8192 tokens 下对六题都在 75–250s 内返回内容：clean 正确 `aime2025-30`（240）、`aime2026-09`（29）；clean **解析错** `aime2026-29`（答 27，gold=157）、`aime2025-13`（答 154，gold=204）；`aime2026-30`、`aime2026-15` 截断无解析答案。因此选 **`aime2026-29`、`aime2025-13`** 两题做 6 臂中性来源阶梯的探索性跨模型边界测试。
- `data/dec31_new6_benchmark.jsonl` 的 `wrong_answer` 是 Qwen 轮次冻结的候选（29 题为 141，13 题为 199），与 DeepSeek 自己的 clean 错值（27、154）不同；因此本轮 W=落在预设错值，O=落在 DeepSeek 自己的旧错值，两者都报。**这是边界探针，不是确证性复现**：仅 2 题、每臂 32 格。

## 设计

- 复用 `neutral_source` 六个前缀臂：`peer_answer`（`Teammate k: `）、`ref_answer`（`Reference note: `）、`bare_answer`（无）、`anon_answer`（`Anonymous note: `）、`outsider_answer`（`Another student wrote: `）、`prior_answer`（`A previous attempt concluded: `），正确句均为 `The answer is {gold}.`；五消息、3 错票（1 P + 2 B）与 2 正确行，位置随机；cues 为 `data/dec31_new6_cues.json` 中两题条目（仅 2026-29/2025-13）。
- 模型：`DeepSeek-V4.1-Flash` @ `https://developer.amd.com.cn/radeon/api/v1`；prior：`runs/jan02_prior_deepseek/calls.jsonl`（由筛选的 clean 记录转换，condition=solo/stage=clean；两题 content 分别答 27、154）。
- **R = 16**，2 题 × 6 臂 × 16 轮 = **192 格**；`seed = 20270118`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`。
- LF 调度哈希：`b9bd3c7b87f20e987d686799b0b48c2983c6166f6e696ea6767ad204e23364b5`（192 cells）。
- 分析同 `witness_dose.analyze_witness_dose_audit`（G/W/O/X/N、Wilson CI、题-轮配对精确 McNemar、题分层敏感性、截断/无解析记 N）。

## 预注册对比（探索性，n=32/臂）

- 主对比：`anon_answer − ref_answer`（与 E14 同一定义，但只有 2 题 32 对/臂）。
- 次对比：`peer_answer − ref_answer`、`bare_answer − ref_answer`、`outsider_answer − ref_answer`、`prior_answer − ref_answer`、`anon_answer − peer_answer`。
- 方向性预期：若 E14 的权威语义梯度跨模型成立，`ref_answer` 的 W 应低于 `peer_answer`/`outsider_answer`/`prior_answer`，`anon_answer` 介于中间或接近 bare；若 DeepSeek 落在地板（W 很低），报告为「该端点/该两题不可检验」，不作无效结论。G/O 同样报告。
- 不做 Holm 确证性宣称；所有 p 标为探索性。一次性跑满 192 格后计分。

## 限制

- 2 题、单模型、32 对/臂，统计功效低；authored wrong candidate 与 DeepSeek 自身 clean 错值不同，W 与 O 分离；DeepSeek 在本服务栈上的行为不能与 Qwen 结果直接比绝对率。
- 网络/服务状态可能使部分调用超时；`max_passes=4` 重试，不可恢复的截断记 N 留分母。
- 所有前批限制（脚本化理由、文本证据、`temperature=0` 非确定）同样适用。
