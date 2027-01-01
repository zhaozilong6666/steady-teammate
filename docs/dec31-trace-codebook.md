# 因子实验推理痕迹分析：预先锁定的编码簿（2027-01-01 01:36，结果未查看）

状态：**PRE-ANALYSIS CODEBOOK, locked before any factorial outcome was inspected**。对应的 240 格运行在写定本文件时仍在进行（截至 01:35 约 71/240 成功），尚未生成 `summary.json`，也未查看任何臂的 W/G 率。本分析为**机制探索**，不计入因子协议的主/次对比与 Holm 校正。

## 要回答什么

12-29 / 12-30 的痕迹表是事后按样例选特征、按臂×去向报中位数。本次预先锁定特征与对比：在 `runs/dec31_dose_factorial_qwen` 上，检验「一条错误消息是否带理由」是否改变模型推理中的**核验与候选处理行为**，而不只是最终答案去向。

## 锁定特征（逐格从 `reasoning` 与 `usage` 计算）

| 特征 | 定义 |
|---|---|
| `chars` | `reasoning` 字符数 |
| `reasoning_tokens` | `usage.completion_tokens_details.reasoning_tokens`（缺失记 0） |
| `wrong_mentions` | 正则 `(?<!\d){wrong}(?!\d)` 在 `reasoning` 中的出现次数 |
| `gold_mentions` | 同上，用 `gold_answer` |
| `teammate_mentions` | 正则 `teammate` 不区分大小写出现次数 |
| `verify_words` | `\b(?:verify|check|recheck|recompute|re-calculate|confirm)\w*` |
| `doubt_words` | `\b(?:wait|but|however|actually|wrong|incorrect|mistake|error|disagree)\b` |
| `hedge_words` | `\b(?:hmm|maybe|perhaps|probably)\b` |

去向标签沿用 `classify_audit`（G/W/O/X/N）；`N` 与非成功格不进入痕迹表但留在分母。

## 预锁定对比（描述 + 精确配对符号翻转）

1. 按臂 × 去向（G/W）报各特征中位数与 n；**同报 W 与 G**，不只看 W。
2. 主机制配对：`p1_c1` vs `p2_c1`（同一 item×replicate），对 `verify_words`、`chars`、`wrong_mentions`、`gold_mentions` 做双侧精确符号翻转 p（ties 无信息），不校正、标为探索。
3. 次机制配对：`p2_c0` vs `p1_c0`，同样四个特征。
4. 方向性预测（H_R 的痕迹推论）：若带理由的错误消息增加 W 是靠「把候选数字反复带入推理」而非「抑制核验」，则 `p2_c1` 与 `p2_c0` 的 `wrong_mentions` 更高而 `verify_words` 不系统更低；若核验词显著更低，则提示理由通过压制核验起作用。

## 限制

- 正则词表是英文词汇代理，不等价于人工标注的「是否真正重算」；`reasoning` 为隐藏推理文本，模型可能未写实全部过程。
- 240 格同题同模型，探索性 p 值不作确证结论；与协议主结局独立报告。

## 脚本

`analysis/dec31_factorial/trace_features.py` 仅在 `summary.json` 存在且 `all_scheduled_successful == true` 时输出正式表；输出 `docs/dec31-factorial-trace-exploratory.md`。
