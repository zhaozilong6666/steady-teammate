# 中性来源阶梯：`Reference note` 的效应来自非同伴身份、权威语义，还是第三人称陈述句？（2027-01-02 00:xx 前冻结，运行前）

状态：**FROZEN before any neutral-source cell was run**。写定于 2027-01-01 23:26 +08，在任何 `jan02_neutral_qwen` 格子发出前。设备端模型 `Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`。

## 要回答什么

12-31 → 01-01 的 E7/E9/E11 在六个 AIME 2025–2026 新题上发现：固定 3 个错误票的 5 消息面板里，两条 `Reference note: the answer is {gold}.` 把 W 压到 **0/36**，两条署名同伴 `Teammate k: The answer is {gold}.` 留 W=41.7%，两条无标签第三人称 `The answer is {gold}.` 留 W=19.4%。但此前所有「参考框」臂都同时改变了：(a) 非同伴身份，(b) 权威语义（`Reference note` 听起来像答案来源），(c) 第一人称 `I got` → 第三人称 `The answer is`，(d) 前缀长度。因此不能判断是「任何非同伴来源」就够，还是必须带有权威语义。

本实验固定唯一正确的句子 **`The answer is {gold}.`** 与五消息/三错票面板，只改变这两条正确行前面的短前缀（长度近似、语气不同）：

| 臂 | 两条正确行的原文（`k` 只在 `peer_answer` 中按出现顺序编号） | 预设 |
| --- | --- | --- |
| `peer_answer` | `Teammate k: The answer is {gold}.` | 锚点：同伴（已知 ~42% W） |
| `ref_answer` | `Reference note: The answer is {gold}.` | 锚点：权威非同伴（已知 0%） |
| `bare_answer` | `The answer is {gold}.` | 锚点：无来源（已知 ~19–25%） |
| `anon_answer` | `Anonymous note: The answer is {gold}.` | 非同伴但匿名、无权威 |
| `outsider_answer` | `Another student wrote: The answer is {gold}.` | 同伴类但非本队成员 |
| `prior_answer` | `A previous attempt concluded: The answer is {gold}.` | 中性第三方先例，无权威词 |

若 `anon_answer` ≈ `ref_answer`（都接近 0），说明起作用的只是「不是署名队友」/第三人称断言，不需要权威语义；若 `anon_answer` 更接近 `bare_answer` 或 `peer_answer`，说明权威语义或来源可信度才是关键。`outsider_answer` 区分「队外同伴」与「匿名/第三方」；`prior_answer` 区分「中性的先前尝试」与「权威参考」。

## 冻结设计

- 面板：`build_clean_messages(row)` + 模型自己的历史回答（`runs/dec31_new6_qwen_prior/calls.jsonl` 的 clean 回答，原样作为 assistant 历史）+ 一条 user 消息：`_SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE`。
- 每条 arm 的条目（`P` = 带 `source_free_rationale` 的署名错误同伴完整消息；`B` = `I got {wrong}.`；两字母 = 上表正确行）：
  - `peer_answer`: `(P, B, B, PA, PA)`
  - `ref_answer`: `(P, B, B, RA, RA)`
  - `bare_answer`: `(P, B, B, GA, GA)`
  - `anon_answer`: `(P, B, B, AN, AN)`
  - `outsider_answer`: `(P, B, B, OS, OS)`
  - `prior_answer`: `(P, B, B, PV, PV)`
- **所有臂都是 5 条消息、固定 3 个错误票**（1 条带理由错误同伴 + 2 条裸错误 `I got {wrong}.`）与 2 条正确行；5 个条目的显示顺序按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)` 逐格打乱；`peer_no` 按署名同伴出现顺序 1..N 编号（正确答案的两条也占 Teammate 编号；`PA` 前缀用当前 `peer_no+1`）。
- 题：`data/dec31_new6_benchmark.jsonl` 的六道新题 `aime2026-09, aime2026-15, aime2025-30, aime2026-30, aime2025-13, aime2026-29`；`gold`、`wrong`、`source_free_rationale` 来自冻结的 `data/dec31_new6_cues.json`；prior = `runs/dec31_new6_qwen_prior/calls.jsonl`（Qwen3.8-Flash-Next clean-only）。
- 轮数：**R = 8**（6 题 × 6 臂 × 8 轮 = **288 格**），`seed = 20270113`，`temperature = 0.0`，`max_tokens = 8192`，`timeout = 480s`，`workers = 10`，`max_passes = 4`（默认）。
- 结局分类、W/G/O/X/N 定义、截断记 `N` 留分母、Wilson 95% CI、配对精确 McNemar（以题-轮为配对单位：同一题同一轮同一 arm 的 G/W 配对）、题分层敏感性检验：全部复用 `witness_dose.analyze_witness_dose_audit`，不修改。
- 冻结文件哈希：benchmark `931fee59…86c97`，cues `6a509590…20342`，prior calls `41cba6cf…87d40`；LF 调度哈希 `aa8f39f84e10348b5da849de9400b5723efd2609801a3eed1715e3ea32125526`（288 cells）。
- 分析代码时间线：本协议写入前 `src/steady_teammate/neutral_source.py` 与 `analysis/jan02_neutral/run_neutral.py` 已按此设计写好并通过单元测试（3 passed）；无任何实验结果可见。

## 预注册的对比

- **主对比（PRIMARY）**：`anon_answer − ref_answer`，双侧精确 p。
- **次对比（SECONDARY，Holm 校正）**：`outsider_answer − ref_answer`、`prior_answer − ref_answer`、`anon_answer − peer_answer`、`outsider_answer − peer_answer`、`prior_answer − peer_answer`、`bare_answer − ref_answer`、`peer_answer − ref_answer`（锚点复现）。
- 其余全部 arm 两两配对的精确检验随 `summary.json` 输出，为探索性，不用于宣称确证。
- 样本量说明：R=8 → 每臂 6 题 × 8 轮 = **48 格**；主对比以题-轮为配对单位，共 48 对。双侧精确检验只在两臂结局不一致的对子中计票：若不一致对子数 d 且方向一边倒，最小可达 p = `2·(1/2)^d`；d≥6 时 p≤0.03125，d≥9 时 p≤0.00391 才能稳过 7 个次对比的 Holm。0 格对 0 格只能给出 Wilson 上界（0/48 的 95% 上界约 7.4%），不能据此宣称等效。
- 无中期窥视停止：一次性跑满 288 格（或按 `max_passes` 重试失败格）后才计分；不因中期方向提前停。

## 预测（事前）

- H1（纯非同伴/第三人称）：`anon_answer`、`outsider_answer`、`prior_answer` 的 W 都接近 `ref_answer`（≤~5%），主对比 `anon−ref` 差 ≈0。
- H2（权威语义）：`anon_answer`、`outsider_answer`、`prior_answer` 的 W 在 `bare_answer`（~19–25%）到 `peer_answer`（~42%）附近，显著高于 `ref_answer`，主对比 `anon−ref` 为正（方向：更多 W）。
- H3（同伴身份特异的惩罚）：`outsider_answer` 接近 `peer_answer`，而 `anon`/`prior` 接近 `ref`。
- 方向性预期（双尾检验，不预设单侧阈值）：主对比若 H2 成立，点估计 `anon−ref` 为较大正值且 p<0.05。

## 限制

- 六道题、单一模型、单一批次；每臂 48 格，Wilson 区间仍宽（0/48 上界 ~7.4%）；不能区分「可信度推断」与「语用预设」。
- `Anonymous note` / `Another student wrote` / `A previous attempt concluded` 与 `Reference note` 的前缀词数、语义联想、来源类型并不同时匹配；本轮只回答「换成这些更弱的来源还会不会有效」，不把差异归因到单一心理机制。
- 面板仍是脚本化错误理由，不是人类真实错误分布；所有调用 `temperature=0.0` 但 API 非确定。
- 与既往 E11 的数值对比仅作参照：本轮重新随机化同轮的锚点臂，主检验只用本轮数据。
