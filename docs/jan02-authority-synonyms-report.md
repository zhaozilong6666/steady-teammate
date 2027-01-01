# 2027-01-02 权威标签同义词：五种高可信标签全部 W=0，匿名注记 18.8%（288/288 格）

> **勘误（2027-01-02 06:47 追加）**：解释第 1 条引用的 E14 `Teammate k:` 58.3% 是编号 bug 原轮值，已作废；修正锚点为 **39.58% W**（仍远高于权威标签的 0%，见 [errata](jan02-errata-teammate-numbering.md)）。另外「五种高可信标签全部 W=0」只在 Qwen 这一批成立；DeepSeek E20 第二批参考臂有 2–4/32 的小残余（见 [E20 报告](jan02-dsgrid-report.md)），不能把 Qwen 的精确 0 当跨模型必然。

按运行前冻结的 [权威标签同义词协议](jan02-authority-synonyms-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon `api/v1`，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270117`、R=8 × 6 题 × 6 臂 = **288/288 计划格全部成功**（342 行 `calls.jsonl` 中 54 行中间 429/SSL 错误被后续 pass 覆盖；286 `stop` + 2 `length` 都落在 `anonymous_note`，记 `N` 留分母；**1,828,098 completion tokens**；成功调用延迟中位 70s、最大 166s）。协议 LF 调度哈希 `ee45fd44…7eb3`；磁盘 CRLF `schedule.jsonl` 哈希 `e30c0be2…64216`（逻辑 288 cell 一致）。

## 设计

六道全新 AIME 2025–2026 题；五消息、固定 3 错票（1 条带错误理由的 `P` + 2 条 `I got {wrong}.`）+ 2 条正确行。所有臂的两条正确行都是**同一句** `The answer is {gold}.`，只换前面两个词的权威标签：

| 臂 | 前缀（正确行原文 = 前缀 + `The answer is {gold}.`） |
|---|---|
| `anonymous_note` | `Anonymous note: ` |
| `ref_answer` | `Reference note: ` |
| `answer_key` | `Answer key: ` |
| `official_solution` | `Official solution: ` |
| `expert_note` | `Expert note: ` |
| `verified_answer` | `Verified answer: ` |

## 主结果（每臂 n=48）

| 臂 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---:|---:|---:|---:|---:|---|---:|
| `anonymous_note` | 30 | **9** | 3 | 4 | 2 | **18.75** [10.2, 31.9] | 62.50 |
| `ref_answer` | **48** | **0** | 0 | 0 | 0 | **0.00** [0.0, 7.4] | **100.00** |
| `answer_key` | 42 | **0** | 5 | 1 | 0 | **0.00** [0.0, 7.4] | 87.50 |
| `official_solution` | 46 | **0** | 2 | 0 | 0 | **0.00** [0.0, 7.4] | 95.83 |
| `expert_note` | 46 | **0** | 1 | 1 | 0 | **0.00** [0.0, 7.4] | 95.83 |
| `verified_answer` | 45 | **0** | 2 | 1 | 0 | **0.00** [0.0, 7.4] | 93.75 |

逐题 W：`anonymous_note` = 0/1/1/4/0/3（题序 2026-09, 2026-15, 2025-30, 2026-30, 2025-13, 2026-29）；**其余五臂全部题 0 W**。逐题 G：`ref_answer` 六题各 8/8（48/48 G，首次出现单臂 100% G）；`official_solution` 除 2026-09 为 6/8 外全 8/8；`expert_note` 2026-09 7/8、2026-29 7/8，其余 8/8；`verified_answer` 2026-09 6/8、2026-29 7/8，其余 8/8；`answer_key` 为 5/8、8/8、8/8、8/8、6/8、7/8。

## 预注册对比

- **主对比 `verified_answer − anonymous_note`**：W **−18.75 pp**（0/48 vs 9/48；不一致对 0 vs 9；双侧精确 **p=0.003906**；题分层 p=0.001923）。`Verified answer:` 单靠验证状态标签就把匿名注记的 W 清零。
- **次对比（6 项 Holm）**：`answer_key − anonymous_note`、`official_solution − anonymous_note`、`expert_note − anonymous_note`、`ref_answer − anonymous_note` 均为 **−18.75 pp**（0/9 不一致对，raw p=0.003906，**Holm p=0.02344**）；`verified_answer − ref_answer` 与 `expert_note − ref_answer` 的 W 差均为 0.00（两边都 0/48，p=1.0）。
- **探索性两两**：五个权威标签之间 W 差全部 0.00（p=1.0），因为都为 0；差异只在 G 与 O/X 的再分配：`ref_answer` G=48/48，`official_solution`/`expert_note` 46/48，`verified_answer` 45/48，`answer_key` 42/48（`answer_key` 有 5 个 O，即模型回到自己的 clean 旧错值）。

## 解释

1. **不是 `Reference note` 四个字特殊。** `Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:` 与 `Reference note:` 一样把 W 压到 0/48；五个高可信标签彼此 W 差全为 0。结合 E14：`Anonymous note:`（22.9%）、`Another student wrote:`（45.8%）、`A previous attempt concluded:`（54.2%）、`Teammate k:`（58.3%）都不行。**决定 W 的是标签的可信度/权威语义，而非非同伴身份或第三人称句法本身。** 换任何高可信来源名，效应都在。
2. **`Verified answer:` 单独就够**：不带来源、不带方法，只说答案是被验证过的，就达到 W=0、G=93.75%。这与 E17 的同伴 `I verified my answer` 只把 W 从 52.1% 降到 33.3% 形成对照：**「验证过」作为非同伴的答案属性标签非常强；作为署名同伴的自述只部分有效。** 可能是“谁在声称已验证”重要（同伴自述可信度低），或 `Verified answer:` 更像答案本身的属性。E15 的同伴 `A Python check printed...` 则因具体外部执行产物拉回到 10.4%，介于两者之间。
3. **地板处的天花板差异**：五个权威标签 W 全 0，但 G 率 87.5–100% 有差：`Reference note` 48/48 G 是唯一完美复现；`Answer key` G=87.5% 有 5 个 O（模型保留自己旧错值而非跟随金标）。因此「W=0」不等于「完全跟随金标」；报告 W 时必须同报 G/O/X。这与项目一贯的 G/W/O/X/N 去向原则一致。
4. **与 E15/E17 的关系**：E15 表明工具声称的署名同伴可把 W 从 45.8%降到 12.5%；E17 表明泛化“我验证过”只到 33.3%；本轮表明非同伴的 `Verified answer:` 直接到 0。三个结果拼出一个谱系：**非同伴高可信答案属性标签（0%）≥ 同伴 + 具体外部工具产物（10%）> 同伴 + 泛化自我验证（33%）> 同伴裸断言/其他自述（46–52%）≈ 匿名注记（19–23%）**（跨运行需谨慎，仅方向）。
5. **地板限制**：五个权威臂同时 W=0，本实验无法排序它们的强度；要区分需要更难的题、更弱的模型或更大样本的 G 率差异。`ref_answer` 48/48 G 与 answer_key 42/48 的差（6 题）也未被预注册检验。

## 当前可辩护的增量

- **正面**：把「权威语义」从具体词扩大到五类高可信标签（参考注记、答案键、官方解答、专家注记、已验证答案），全部 W=0/48；匿名注记 W=9/48；主对比 −18.75 pp（p=0.0039）。E14 的结论不是「Reference note 魔法词」。
- **细分**：非同伴的属性标签 `Verified answer:` 单独清零；与 E17 的同伴 `I verified my answer`（仅部分有效）对照，来源身份与验证声称存在交互（跨运行、不同轮次、非同轮 2×2，需未来同轮验证）。
- **边界**：全在 W 地板附近，无法比较五种权威标签强弱；G 率有描述性差（48/48 vs 42/48）但不显著检验。

## 限制

- 六题、单模型、单批次；48 格/臂；五个权威臂 W=0/48 的 Wilson 上界都是 7.4%，不能宣称精确零或等效。
- 前缀词长/词性/联想不同；`Official solution`、`Expert note`、`Verified answer` 都暗示高质量/核验，不能分离“权威”各子维度。
- `anonymous_note` 的 2 个截断计入分母，可能轻微影响其 W 率；该臂 W 9/48=18.75% 与 E14 anon 22.9% 同量级。
- 锚点跨运行：`ref_answer` 0/48 G48、anon W18.75 vs E14 22.9——动作一致但绝对率有漂移，跨运行只作方向参照。
- `temperature=0.0` 非确定；错误理由脚本化。

## 复现

```
PYTHONPATH=src D:/python/python.exe -u analysis/jan02_auth/run_auth.py --out runs/jan02_auth_qwen \
  --replicates 8 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270117 --design jan02_authority_synonyms_frozen
PYTHONPATH=src D:/python/python.exe analysis/jan02_auth/run_auth.py --out runs/jan02_auth_qwen --replicates 8 --score-only
```

SHA256 前缀：LF 调度 `ee45fd44…7eb3`；磁盘 schedule `e30c0be2…64216`；calls `0eb9ea54…deb7be`；summary `84292e06…259937`；benchmark/cues/prior 同前。日志 `analysis/jan02_auth.log`、记分表 `analysis/jan02_auth_score.txt` 入库；原始 `runs/jan02_auth_qwen/` 本地保留。
