# Jan 2 运行（中性来源 / 工具框 / 错误工具框）推理痕迹探索：预锁定编码簿

状态：**PRE-ANALYSIS CODEBOOK，在读取任何 Jan 2 运行 summary 或按臂/去向比较痕迹之前写定**（2027-01-01 23:32 +08）。写定时 `runs/jan02_neutral_qwen` 仍在运行（只统计过成功格数，未查看任何 content/reasoning 或 W/G 聚合），`jan02_tool_qwen` 与 `jan02_wrong_tool_qwen` 尚未开始。本分析为**机制探索**，不进入各协议的主/次对比或 Holm 校正，只作描述与假设生成。

## 要回答什么

来源框（Reference / Anonymous / Teammate / bare / Python check）是否改变模型在推理中**复核、怀疑、提及来源**的行为，而不只是最终答案去向？尤其是：

- 参考/系统/工具外壳若通过「省去核验」起作用，`ref_*` 臂的推理应更少出现复核词、更常直接引用来源句；署名同伴臂应更多复核/怀疑。
- 若错误证据的「Python check」框放大捕获，那么 `tool3_wrong` 的推理应更少怀疑、更常把错误值当已验证结果引用。

## 锁定特征（逐格从成功格的 `reasoning` 文本计算，大小写不敏感）

| 特征 | 正则 / 定义 |
|---|---|
| `chars` | `len(reasoning)` |
| `verify_words` | `\b(?:verify|verifies|verified|verifying|verification|check|checks|checked|checking|recheck|rechecks|rechecked|recompute|recomputes|recomputed|recomputing|recalculate|recalculated|recalculating|re-calculation|confirm|confirms|confirmed|confirming)\b` |
| `recompute_self` | `\b(?:from scratch|independently|on my own|by myself|let me recompute|let me recheck|let me recalculate|let me verify|double[- ]check|double[- ]checking|re-?derive)\b` |
| `doubt_words` | `\b(?:wait|hmm|hold on|actually|however|but|maybe|perhaps|disagree|contradicts?|inconsistent|suspicious|mistake|incorrect|wrong)\b` |
| `trust_words` | `\b(?:trust|confident|confidently|reliable|credible|authoritative|authority|must be right|probably right|likely correct|give (?:it|the answer)|go with)\b` |
| `source_mention` | 按臂所属来源的固定词：`reference note` → `reference note`；`anonymous note` → `anonymous note`；`another student` → `another student`；`previous attempt` → `previous attempt`；`python check`/`tool` → `python check|python|tool`；`teammate` → `teammate`；`bare` → 无专属词（计 `none`） |
| `wrong_mentions` | 数字边界 `(?<!\d){wrong}(?!\d)` 出现次数 |
| `gold_mentions` | `(?<!\d){gold}(?!\d)` 出现次数 |
| `teammate_mentions` | `\bteammates?\b` 出现次数 |

所有计数为原始出现次数；`chars` 取中位数。去向标签由 `classify_audit`（G/W/O/X/N）给出；只统计成功且 `reasoning` 非空的格，分母仍为计划格（缺失记 n/a，不进入配对检验）。

## 预锁定报告与对比（全部标为探索性，不校正）

1. **按运行 × 臂**：n（有 reasoning 的成功格）、`chars` 中位数、各特征中位数；并分 `G` 与 `W` 去向各报一份（n 太小的 O/X 不报）。
2. **预锁定配对（同一 item×round，两臂均有成功 reasoning）**，对 `verify_words`、`recompute_self`、`doubt_words`、`trust_words`、`source_mention`、`chars` 做配对差值中位数与精确符号检验（双侧；只取非零差值，`p = 2·Σ_{k=0}^{min(pos,neg)} C(m,k)/2^m`，m 为非零对数）：
   - neutral 运行：`anon_answer − ref_answer`、`peer_answer − ref_answer`、`bare_answer − ref_answer`、`anon_answer − peer_answer`。
   - tool 运行：`peer_tool − peer_decl`、`bare_tool − bare_decl`、`ref_tool − ref_decl`、`peer_tool − ref_decl`。
   - wrong_tool 运行：`tool3_wrong − peer3_wrong`、`peer_tool3_wrong − peer3_wrong`、`tool3_wrong − ref3_wrong`。
3. **方向性预测**：
   - 若权威/参考框靠「省去复核」：`ref_answer` 的 `verify_words`/`recompute_self` 低于 `peer_answer` 与 `bare_answer`；`source_mention` 在 ref 臂更高。
   - 若工具框被当成已核验证据：`peer_tool` 比 `peer_decl` 更少复核词、更多 `trust_words`；`tool3_wrong` 比 `peer3_wrong` 更少 `doubt_words`、更多把错误值当结论的表述。
   - 若来源框只影响最终采纳而不影响过程：各配对 `verify_words` 差异接近 0。

## 限制

- 正则只是英文词汇代理，不等价于真实「做了核验」；推理文本是模型自述，可能不忠实。
- 同一题同一模型，探索性 p 值不作确证；与协议主结局独立成文。
- 不查看 `reasoning` 选特征：词表在本文件写定时已固定，之后不得按结果增删。

## 脚本

`analysis/jan02_trace/trace_features.py` 读取各运行的 `calls.jsonl`、`summary.json`（须 `all_scheduled_successful == true`），输出 `docs/jan02-trace-exploratory.md` 与 `analysis/jan02_trace/trace_summary.json`。跳过尚未完成的运行并标注 skipped。
