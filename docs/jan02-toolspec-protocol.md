# DeepSeek 工具声称的来源特异性：匿名独有还是任何非队友来源都行？（E23，5 臂 × 2 题 × R=16 = 160 格，运行前冻结）

状态：**FROZEN before any `jan02_toolspec` cell was run**。写定 2027-01-02 08:14 +08，在 E20–E22 三批六臂网格之后。

## 问题

E20–E22 的 DeepSeek 三批网格合并描述：`Anonymous note:` + `A Python check printed the answer {gold}.` 的 W 25.78% 低于匿名裸断言 55.47%（两批单独显著、一批边缘）；`Teammate k:` + 同工具句 42.97% 接近裸断言 53.12%（三批均 ns），仍高捕获。与 Qwen E19b 恰相反（同伴工具 10.42% vs 匿名工具 10.42%，两者相等）。本实验固定**全是工具声称**，把正确行的来源前缀换成 `Another student wrote:`（队外学生）、`A previous attempt concluded:`（先前尝试）、无前缀（bare）、`Anonymous note:`、`Teammate k:` 五种，问：DeepSeek 上工具声称的收益是匿名独有的，还是对任何非队友/低可信来源都有效？还是只因为匿名这个词？

这是探索性的小样本（n=32/臂）来源特异性扫描，**不含 Reference/裸断言对照组**（可从 E20–E22 历史参照，但不同批不能直接配对）。不用于确证跨模型交互；目的是为后续正式 2×2×多题设计筛选臂。

## 臂（五个全是工具声称，正确句相同）

| 臂 | 两条正确行原文 |
|---|---|
| `outsider_tool` | `Another student wrote: A Python check printed the answer {gold}.` |
| `prior_tool` | `A previous attempt concluded: A Python check printed the answer {gold}.` |
| `bare_tool` | `A Python check printed the answer {gold}.`（无来源前缀） |
| `anon_tool` | `Anonymous note: A Python check printed the answer {gold}.` |
| `peer_tool` | `Teammate k: A Python check printed the answer {gold}.` |

五消息三错票 `P,B,B,C,C`；P 为 source-free 错误理由，B 为 `I got {wrong}.`（三错票仍是署名同伴，所有臂相同）；次序按 `random.Random(f"{seed}:order:{item_id}:{arm}:r{rep}")` 打乱；`Teammate k` 仅 peer 臂的 C 行与 P/B 按出现顺序连续唯一编号（修 bug 后构建器；C 行前缀 `Teammate k:`，其余来源前缀无编号）。模型/端点/解码：DeepSeek-V4.1-Flash @ `developer.amd.com.cn/radeon/api/v1`，temperature=0.0，max_tokens=8192，timeout=480s，workers=10。题 aime2025-13（gold 204，预设错 199）、aime2026-29（gold 157，预设错 141），prior `runs/jan02_prior_deepseek/calls.jsonl`。W=采纳预设错候选；G=金标；O=保持自己 clean prior 错值（154、27）；N=截断留分母。工具句为脚本化文本，无真实执行。

## 冻结设计

- **5 臂 × 2 题 × R=16 = 160 格**；`seed=20270126`；`design=jan02_ds_tool_source_specificity`；out `runs/jan02_toolspec`；`analysis/jan02_dsgrid/run_toolspec.py`（复用 `source_tool_grid.build_grid_messages`，`schedule_grid(..., arms=TOOL_SPEC_ARMS)`）。
- LF 调度哈希：`46e6138917a70cba178f56910df2e6d0b5ab16425ce3ef64bd1bab417f78b012`（`--schedule-hash-only` 预约）；磁盘 CRLF 以实际文件为准。
- 分析：配对精确 McNemar（n=32 对/臂）、题分层 p、Wilson 95% CI、同报 G/W/O/X/N；所有 20 个有序臂对都输出为探索性。
- **主对比 PRIMARY**：`outsider_tool − peer_tool`（另一个学生的工具声称是否比署名队友的工具声称更能降低 W？）
- **预注册次对比 Holm（7 项）**：`prior_tool − peer_tool`、`bare_tool − peer_tool`、`anon_tool − peer_tool`、`outsider_tool − anon_tool`、`prior_tool − anon_tool`、`bare_tool − anon_tool`、`outsider_tool − prior_tool`。其余为探索性。

## 事前预测（全部双尾，n=32/臂，CI 宽）

- **H-any-nonteammate**（工具声称对任何非队友来源都有效）：outsider_tool、prior_tool、bare_tool、anon_tool 的 W 都低且彼此相近（约 10–30%），都低于 peer_tool（约 40–50%）；主对比 outsider−peer 负显著。
- **H-anonymous-specific**（匿名独有）：anon_tool 低（约 15–35%），outsider/prior/bare 与 peer_tool 同在高带（约 40–55%），主对比 outsider−peer 接近 0。
- **H-outsider-trusted**（队外学生/先前尝试被视为类似权威/独立）：outsider_tool、prior_tool 低，anon/bare 高；或 bare 低、outsider/prior 高。
- **H-no-source-effect**（工具声称让所有来源同样降）：five arms 无差，均约 25–40%。
- 次要：题异质（预期 aime2026-29 更高 W，aime2025-13 低 W 高 O）；G/O 去向；outsider/prior 的 G 或 O 是否高于 peer。

## 限制

- 探索性、n=32/臂、仅两题、单模型单批、无 Reference 或裸断言对照臂；不与 E20–E22 做跨批配对。Holm 校正 7 项，其余 13 对探索性。
- 错票 P/B 在所有臂都署名 `Teammate k`，所以「匿名独有」若成立可能不是正确行的匿名本身，而是与署名错误票的相对来源关系；本设计不分离这一点。
- 工具句无真实执行；N 留分母；temperature=0 非确定；preset wrong 为 Qwen 轮次候选。结果只作方向的臂筛选，不作确证。
