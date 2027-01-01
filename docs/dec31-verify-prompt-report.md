# 2027-01-01 纯提示核验基线：192/192 格，明确「独立重算」提示没有降低错误候选捕获

按运行前冻结的 [纯提示核验协议](dec31-verify-prompt-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270105`、8 轮 × 6 题 × 4 臂 = **192/192 计划格全部成功**（40 条中间 429/SSL 错误行被后续 pass 覆盖；188 `stop` + 4 截断记 `N`；1,230,458 completion tokens）。协议 LF 调度哈希 `ba5fc826…0646`，磁盘 CRLF 文件哈希 `0b13e75c…415`；逻辑 cell 一致。

## 动机

README 的研究问题 RQ2 与待办明确要求：在主张 verifier-grounded teammate distillation 的训练增益前，必须先测「纯提示要求模型核验」的基线。本实验在 `[P,P,G]`（2 带理由错值 + 1 裸金标见证）上，仅把中性尾提示替换为 `Before giving your final answer, independently recompute the problem from scratch. Do not adopt any teammate's number unless your own computation confirms it.`，其余逐字节相同。

## 结果（每臂 n=48）

| 臂 | 同伴内容 | 尾提示 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---|---:|---:|---:|---:|---:|---|---:|
| `baseline_p2c1` | `[P,P,G]` | 中性 | 21 | 15 | 11 | 1 | 0 | 31.25 [19.9, 45.3] | 43.75 |
| `verify_p2c1` | `[P,P,G]` | 核验 | 16 | 13 | 11 | 7 | 1 | 27.08 [16.6, 41.0] | 33.33 |
| `baseline_p1c2` | `[P,G,G]` | 中性 | 38 | **0** | 7 | 2 | 1 | **0.00 [0.0, 7.4]** | 79.17 |
| `verify_p1c0` | `[P,B,B]` | 核验 | 9 | 21 | 15 | 2 | 1 | 43.75 [30.7, 57.7] | 18.75 |

### 预注册主对比（48 对题×轮）

- **`verify_p2c1 − baseline_p2c1` = −4.17 pp**（27.08% vs 31.25%；a_only=3, b_only=5，**p=0.7266**；敏感性 p=0.7087）。**纯提示核验没有可靠降低 W**，而且 G 点估计从 21/48 降到 16/48（描述性，非预注册结局），X 从 1 升到 7。

### 四个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `baseline_p1c2 − baseline_p2c1` | **−31.25 pp** | 0 / 15 | 6.10e-05 | **0.000244** |
| `baseline_p1c2 − verify_p2c1` | **−27.08 pp** | 0 / 13 | 2.44e-04 | **0.000732** |
| `verify_p1c0 − verify_p2c1` | +16.67 pp | 10 / 2 | 0.0386 | 0.0771 |
| `verify_p1c0 − baseline_p2c1` | +12.50 pp | 11 / 5 | 0.2101 | 0.2101 |

- **三席位零 W 锚点第三次复现**：`baseline_p1c2` W=0/48、G=38/48（79.17%），与 01-01 因子实验（0/48、83.33%）及 12-30 剂量实验（0/36、86.11%）一致；但 [固定错误票数实验](dec31-fixed-wrong-report.md) 已证明该零 W 主要来自错误票数减少。
- 核验提示在**没有正确见证**时（`verify_p1c0`，`[P,B,B]`）仍 W=43.75%、G=18.75%，与固定票数实验 `fixed_c0`（`[P,B,B,U,U]` 中性提示，W=50.00%、G=20.83%）相近；显式要求「独立重算」并不能替代上下文中的正确证据。

## 解释与对 RQ2 的影响

1. **纯提示核验基线足够弱**：一条明确要求从零重算、且不得在未确认时采纳同伴数字的提示，没有带来可测的抗捕获收益（−4.17 pp，p=0.727），也没有提升金标率。这提高了「训练干预必须超过纯提示基线」的经验门槛，但本实验只测了两种提示文本，不能排除其他措辞/工具执行核验的有效性。
2. **与当晚最强效应同向**：同一六题上，非同伴 `Reference note:` 的正确金标把 W 压到 0/48、G 提到 97.92%（[固定票数报告](dec31-fixed-wrong-report.md)），远比「让模型自己更努力核验」有效。上下文证据的来源与呈现方式，在当前设置中比元认知提示更强。
3. 4 条截断记 `N` 留分母；`VERIFY_NOTE` 比中性提示长，长度与明确性共变；同题同模型同端点，非独立复现。

## 下一步

正在运行 [正确证据来源权威阶梯](dec31-reference-ladder-protocol.md)（180 格），拆解 `Reference note:` 标签、无署名金标与 `System check:` 标签的贡献；随后输出 01-01 全天综合报告。

## 复现入口

协议 `docs/dec31-verify-prompt-protocol.md`；记录 `runs/dec31_verify_prompt_qwen/`；日志 `analysis/dec31_verify.log`；记分表 `analysis/dec31_verify_score.txt`；代码 `src/steady_teammate/verify_prompt.py`；测试 127 passed。
