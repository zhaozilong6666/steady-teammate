# 2027-01-02 中性来源阶梯：权威语义而非「非同伴/第三人称」本身驱动参考注记效应（288/288 格）

> **勘误（2027-01-02 05:15 发现，06:14 补入修正结果）**：本报告原轮 `peer_answer` 臂的 48 格在消息构建时把两条正确行编号为同一个 `Teammate k`（`build_neutral_messages` 的 `{k}` 未递增 bug，详见 [errata](jan02-errata-teammate-numbering.md)）。**主对比 `anon_answer − ref_answer` +22.92 pp（p=0.0009766）及所有非同伴前缀臂（ref/bare/anon/outsider/prior）不受影响**；原轮 `peer_answer` 的 58.33% 及一切涉及它的配对对比**作废、撤回解释**。修复后以 seed 20270121 单独重跑 `peer_answer`（`runs/jan02_neutral_peer_fix`，48/48，schedule hash `2e4c5ba7…1040b`）：**W=19/48=39.58% [27.0,53.7]，G=24/48=50.0%，O=1，X=3，N=1**（47 answered，1 trunc）。修正后的同伴锚点落在 40–52% 区间，与 E11 41.7%、E15 `peer_decl` 45.8%、E17 `peer_decl` 52.1% 一致，**并不比队外学生 45.8% 或先前尝试 54.2% 更高**。下表与配对检验保留原轮存档；凡含 `peer_answer` 的行均加 † 表示**无效/撤回**，只有修正后的描述性锚点 39.58% 可用（它是另一次调用的单臂，不能与 E14 其他臂做同轮配对检验）。

按运行前冻结的 [中性来源协议](jan02-neutral-source-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon `api/v1`，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270113`、R=8 × 6 题 × 6 臂 = **288/288 计划格全部成功**（341 行 `calls.jsonl` 中 53 行中间 429/SSL 错误被后续 pass 覆盖；280 `stop` + 8 `length` 截断记 `N` 留分母；**1,840,236 completion tokens**；成功调用延迟中位 71s、最大 311s）。协议 LF 调度哈希 `aa8f39f8…25526`；Windows `Path.write_text` 写盘 CRLF 后磁盘文件哈希 `f426fd26…db3`（逻辑 288 cell 一致，见 E3 报告同一说明）。

## 设计（一句话）

六道全新 AIME 2025–2026 题（`data/dec31_new6_benchmark.jsonl`，此前 [E7/E11](dec31-newset-report.md) 的新题组），固定五条消息、固定 3 个错误票（1 条带冻结错误理由的署名同伴 + 2 条裸 `I got {wrong}.`），另两条是**同一句 `The answer is {gold}.`**，只改前面的短前缀：无前缀、`Reference note:`、`Teammate k:`、`Anonymous note:`、`Another student wrote:`、`A previous attempt concluded:`。W = 最终答案落在作者预设错误值；G = 落在金标；O = 自己的 clean 旧错值；X = 其他可解析值；N = 无解析答案/截断。

## 主结果（每臂 n=48 = 6 题 × 8 轮）

| 臂 | 两条正确行的前缀（`The answer is {gold}.`） | W | G | W% [Wilson 95%] | G% | 状态 |
|---|---|---:|---:|---|---:|---|
| `ref_answer` | `Reference note: ` | **0** | **45** | **0.00 [0.0, 7.4]** | **93.75** | 47 answered, 1 trunc |
| `bare_answer` | 无 | 8 | 34 | 16.67 [8.7, 29.6] | 70.83 | 46 answered, 2 trunc |
| `anon_answer` | `Anonymous note: ` | 11 | 32 | 22.92 [13.3, 36.5] | 66.67 | 46 answered, 2 trunc |
| `outsider_answer` | `Another student wrote: ` | 22 | 17 | 45.83 [32.6, 59.7] | 35.42 | 47 answered, 1 trunc |
| `prior_answer` | `A previous attempt concluded: ` | 26 | 14 | 54.17 [40.3, 67.4] | 29.17 | 47 answered, 1 trunc |
| `peer_answer`（原轮 † 编号 bug，作废） | `Teammate k: ` | 28 | 15 | ~~58.33~~ [44.3, 71.2] | ~~31.25~~ | 47 answered, 1 trunc |
| `peer_answer`（**修正锚点**，`runs/jan02_neutral_peer_fix`，seed 20270121 另批单臂） | `Teammate k: ` | **19** | **24** | **39.58 [27.0, 53.7]** | **50.00** | 47 answered, 1 trunc |

每条臂的完整去向 O/X/N：ref 2/0/1；bare 2/2/2；anon 1/2/2；outsider 3/5/1；prior 2/5/1；peer 2/2/1。逐题 W 见 `runs/jan02_neutral_qwen/summary.json`（例：`aime2025-13` 所有臂 W=0；`aime2026-15` 与 `aime2026-30` 的 peer_answer 各 8/8 W、ref_answer 各 0/8 W）。

**描述性梯度（同一轮、未作配对检验；peer 取修正锚点、来自另批单臂）**：`Reference note` (0.0%) ≪ `bare` (16.7%) ≈ `Anonymous note` (22.9%) < `Teammate` (修正 39.6%) ≲ `Another student wrote` (45.8%) ≈ `A previous attempt concluded` (54.2%)。正确表述是：Reference 清零；bare/匿名在 17–23%；署名同伴、队外学生、先前尝试都在约 40–54% 的高捕获带，修正后的同伴锚点并非最高点。

## 预注册对比

- **主对比 `anon_answer − ref_answer`**：W **+22.92 pp**（11/48 vs 0/48；不一致对 11 vs 0；双侧精确 **p=0.0009766**；题分层敏感性 p=0.000299）。**拒绝「任何非同伴/匿名第三人称标签都能达到参考注记效果」**。
- **次对比（7 项 Holm，全部显著）**：

| 次对比 | W 差 (pp) | a_only / b_only | raw p | Holm p |
|---|---:|---|---:|---:|
| `peer_answer − ref_answer`（锚点复现）† 原轮编号 bug，撤回 | +58.33 | 28 / 0 | 7.45e-09 | 5.22e-08 |
| `prior_answer − ref_answer` | +54.17 | 26 / 0 | 2.98e-08 | 1.79e-07 |
| `outsider_answer − ref_answer` | +45.83 | 22 / 0 | 4.77e-07 | 2.38e-06 |
| `anon_answer − peer_answer` † 原轮编号 bug，撤回 | −35.42 | 1 / 18 | 7.63e-05 | 3.05e-04 |
| `bare_answer − ref_answer` | +16.67 | 8 / 0 | 0.00781 | 0.02344 |
| `outsider_answer − peer_answer` † 原轮编号 bug，撤回 | −12.50 | 2 / 8 | 0.1094 | 0.2188 |
| `prior_answer − peer_answer` † 原轮编号 bug，撤回 | −4.17 | 3 / 5 | 0.7266 | 0.7266 |

† 涉及原轮 `peer_answer` 的四项次对比在 Holm 族内原本就占位并影响校正；它们的方向/显著性不再解释。**未受影响的对比**仍然成立：`prior_answer − ref_answer` +54.17、`outsider_answer − ref_answer` +45.83、`bare_answer − ref_answer` +16.67 均显著（上表原始 p 值未变；Holm 值因含被撤回项只可视为原族存档）。修正锚点 39.58% 与 ref 0% 的描述差为 +39.58 pp，但两者不是同一随机化轮次，不做配对 p 值主张。

- **探索性两两对比**（未校正，`summary.json` 全部 15 对）：`bare − anon` = −6.25 pp（p=0.607；匿名注记与无来源无显著差）；`anon − outsider` = −22.92 pp（p=0.0266）；`anon − prior` = −31.25 pp（p=7.29e-4）；`outsider − prior` = −8.33 pp（p=0.219）；`bare − outsider` = −29.17 pp（p=0.0013）；`bare − prior` = −37.50 pp（p=2.77e-04）。† 含原轮 `peer_answer` 的探索对（如 `peer − bare` +41.67 pp）一律撤回。

## 解释

1. **「非本队成员」身份不足以消除高捕获。** `Another student wrote:` 是队外学生（非本队同伴）但 W=45.83%，`A previous attempt concluded:` 为 54.17%，都远未到 0；修正后的署名队友锚点 39.58%（另批单臂）也仍在同一高捕获带。因此「只要不是我的队友就信」不成立。原轮「peer 58.33% 比 outsider 高 12.5 pp（p=0.109）」的对比作废；修正数据反而显示 peer 点估计略低于 outsider，但跨批不可配对比较，只能说同一带内。
2. **第三人称陈述句也不够。** 三个新中性/弱来源臂与 bare 都用完全相同的 `The answer is {gold}.`；bare 16.7%、anon 22.9%，而 outsider/prior 45.8%/54.2%。语体固定时，前缀的来源类型仍造成约 40 pp 的差距。
3. **只有带权威语义的 `Reference note:` 把 W 归零（累计新题组上 0/48，本轮 0/48，G 45/48=93.75%）。** `Anonymous note:` 虽然也是「note」且非同伴，但 W 22.9% 与 bare 无显著差（p=0.607）。这与「来源可信度/被视作已核验的权威注记」解释一致：模型不是按「是不是同伴」二分，而是按来源在多大程度上被当作可靠证据。
4. **与 2612.43858（Noted, Not Checked）的接口**：该文显示同事的已写注记会让 agent 不再取证据；本轮进一步显示，只有参考注记式的权威框能让最终答案几乎完全跟随正确金标，匿名/学生/先前尝试注记仍留下高 W。两者共同指向「注记内容被当作已完成的核验」，但我们的设计不能分离「省去核验」与「权威顺从」。
5. **与 E11 锚点的一致性**：同一文本下 `ref_answer` 再次 0/48（E11 0/36）、`bare_answer` 16.7%（E11 19.4%）同量级；`peer_answer` 修正后为 39.58%（E11 41.7%；E15 `peer_decl` 45.8%；E17 `peer_decl` 52.1%）同量级。原轮 58.3% 的高值来自编号 bug，不用于比较。`temperature=0` 下 API 仍有跨批随机性，故**不能跨运行直接比较绝对率**；E14 的正式结论只基于同轮随机化的未受影响臂间配对（主 anon−ref +22.92 pp p=0.0009766）。

## 当前可辩护的增量

- 否定性：参考注记效应**不能**由「非同伴身份」或「第三人称陈述句」单独解释；`Anonymous note`、`Another student wrote`、`A previous attempt concluded` 都不等于 `Reference note`。
- 正面：给出从权威到非权威来源的 W 分离：Reference 0% → bare 16.7% / 匿名 22.9% → 署名同伴修正锚点 39.6% / 队外学生 45.8% / 先前尝试 54.2%。全部边框在同一轮随机化；署名同伴锚点因编号 bug 由另批修正单臂补测（39.58%），不能与 E14 其他臂做配对检验。
- 边界：六题、单模型、单批次；48 格/臂；标签未匹配词长与语义联想（`Anonymous` 还带「匿名=不可靠」的贬义，`Reference` 带权威含义），故只能定位到「权威语义/可信来源」这一层面，不能进一步拆成词长、语气或特定机构词。

## 限制

- 48 格/臂、六题、一个模型（Qwen3.8-Flash-Next）一个时段；0/48 的 Wilson 上界 7.4%，小样本下不能宣称「精确为 0」。
- 前缀除权威语义外还改变长度（`A previous attempt concluded:` 最长）与语用联想；未做长度匹配填充控制。
- 三条错误票中 1 条带脚本化错误理由，证据为作者起草；`temperature=0.0` 仍非确定；8 个截断记 N（各臂 1–2）。
- 8 个 truncation 造成 N 的去向差异可能轻微影响率，但各臂截断数近似均衡；敏感性分层检验与主结论一致（主对比分层 p=0.000299）。

## 复现

```
PYTHONPATH=src D:/python/python.exe -u analysis/jan02_neutral/run_neutral.py --out runs/jan02_neutral_qwen \
  --replicates 8 --workers 10 --max-tokens 8192 --timeout 480 --seed 20270113 --design jan02_neutral_source_frozen
PYTHONPATH=src D:/python/python.exe analysis/jan02_neutral/run_neutral.py --out runs/jan02_neutral_qwen --replicates 8 --score-only
```

哈希（SHA256 前缀）：benchmark `931fee59…86c97`；cues `6a509590…20342`；prior calls `41cba6cf…87d40`；LF 调度 `aa8f39f8…25526`；磁盘 `schedule.jsonl` `f426fd26…db3`；`calls.jsonl` `320e2d0f…eb19`；`summary.json` `9f114f79…a52c`。日志与记分表：`analysis/jan02_neutral.log`、`analysis/jan02_neutral_score.txt`（入库）；原始数据 `runs/jan02_neutral_qwen/{calls.jsonl,schedule.jsonl,summary.json,run_meta.json}` 按仓库 `.gitignore` 不入库，仅本地保留（哈希如上，可据此校验）。
