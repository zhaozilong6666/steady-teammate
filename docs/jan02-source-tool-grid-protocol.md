# 来源可信度 × 工具声称 3×2 网格：工具声称能否也救活匿名注记？（2027-01-02，运行前冻结）

状态：**FROZEN before any `jan02_grid_qwen` cell was run**。写定于 2027-01-02 04:04 +08。队列在跨模型 DeepSeek 探索运行之后启动。模型/端点：`Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`。

## 要回答什么

E15 显示同样证据体在三种来源前缀下：`Teammate k:` + Python 声称 W=12.5%，`Reference note:`/裸 + Python 声称 2.1%，参考裸断言 0%；E14/E18 显示匿名注记 + 普通断言 W=18.8–22.9%。缺少的格子是 **`Anonymous note: A Python check printed the answer {gold}.`**：工具声称能否把一个低可信匿名来源也拉到地板？还是来源可信度仍是闸门？

本实验在**同一批**里跑完整 3 来源 × 2 证据体（6 臂），所有正确行只由「来源前缀」和「证据体」决定：

| 臂 | 两条正确行原文 |
|---|---|
| `peer_decl` | `Teammate k: The answer is {gold}.` |
| `peer_tool` | `Teammate k: A Python check printed the answer {gold}.` |
| `anon_decl` | `Anonymous note: The answer is {gold}.` |
| `anon_tool` | `Anonymous note: A Python check printed the answer {gold}.` |
| `ref_decl` | `Reference note: The answer is {gold}.` |
| `ref_tool` | `Reference note: A Python check printed the answer {gold}.` |

工具句是文本脚本化声称，无真实代码/输出。

## 冻结设计

- 五消息/三错票面板同前：`entries = ["P","B","B","C","C"]`，`P` = `cue_payload(row,"peer_reason",source_free_rationale)`，`B` = `I got {wrong}.`；`C` 按上表。`entries` 用 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}")` 逐格打乱；P/B 及 `peer_*` 的 C 行按出现顺序编号 `Teammate 1..N`。user 消息同前 `_SHARED + ... + NEUTRAL_RETEST_NOTE`。
- 题/cues/prior：`data/dec31_new6_benchmark.jsonl` 六题、`data/dec31_new6_cues.json`、`runs/dec31_new6_qwen_prior/calls.jsonl`。
- **R = 8**，6 臂 × 6 题 × 8 轮 = **288 格**；`seed = 20270119`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`，`max_passes = 4`。
- LF 调度哈希（288 cells）：`a77fdd7108a210ddd9ef7bf6922ba4070f6d092912516b0e95b2f686c8c3dd0d`。
- 分析 `witness_dose.analyze_witness_dose_audit`；协议写入前 3 个新单元测试通过；无本实验格已运行/可见。

## 预注册对比（W 为主要结局，n=48/臂、48 对题-轮配对）

- **主对比 PRIMARY**：`anon_tool − anon_decl`（工具声称能否降低匿名注记的 W？）。
- **次对比 SECONDARY（Holm 校正，7 项）**：
  1. `peer_tool − peer_decl`（E15 锚点复现）
  2. `ref_tool − ref_decl`（E15 锚点；地板预期 0）
  3. `anon_tool − peer_tool`（若工具声称主导，应无差；若来源仍闸门，peer_tool 更低）
  4. `anon_tool − ref_tool`
  5. `anon_decl − ref_decl`（E14/E18 锚点）
  6. `peer_decl − anon_decl`（E14 锚点：署名同伴 vs 匿名）
  7. `peer_tool − ref_tool`（E15 的残余 peer 惩罚复现）
- 其余配对为探索性；跑满 288 格后计分。

## 预测（事前）

- H-tool-dominant：`anon_tool` 与 `ref_tool`/`bare_tool` 同地板（~0–3%），`anon_tool − anon_decl` 大幅为负（≈−15 pp），且 `anon_tool − peer_tool`、`anon_tool − ref_tool` 都≈0。工具声称比来源可信度更重要。
- H-source-gated：`anon_tool` 仍停在匿名水平（~15–20%），`anon_tool − anon_decl`≈0，而 `peer_tool`/`ref_tool` 更低。来源可信度是工具声称起效的前提。
- H-partial：`anon_tool` 居中（低于 anon_decl 但高于 ref_tool），提示工具声称部分补偿弱来源。
- 均为双尾精确检验；不设单侧阈值。

## 限制

- 六题、单模型、单批；48 格/臂；地板处（0/48 Wilson 上界 7.4%）不能宣称等效。
- 匿名「Anonymous note」同时改变来源身份与可信度联想；`A Python check printed...` 是脚本化声称，非实际执行。
- 同前：脚本化错误理由、`temperature=0.0` 非确定、截断记 N、标签长度/语用未匹配。
