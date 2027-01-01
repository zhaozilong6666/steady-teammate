# 2027-01-02 凌晨总结：6 个预注册运行（5 个 Qwen + 1 个 DeepSeek 探索）、1,524/1,524 格——来源可信度、工具声称与声称类型

本文件做导航与综合；每个运行的完整协议、逐题表、限制与复现命令见各自报告。前五个运行在 AMD Radeon `https://developer.amd.com.cn/radeon/api/v1` 的 `Qwen3.8-Flash-Next` 上完成（`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`），题组为 2026-12-31/2027-01-01 冻结的六道全新 AIME 2025–2026 MathArena 题（`data/dec31_new6_benchmark.jsonl`；从未进入任何更早的同伴臂），prior 为 `runs/dec31_new6_qwen_prior/calls.jsonl`。第六个是 `DeepSeek-V4.1-Flash` 在六题中两道 clean 错题上的探索性跨模型边界运行（R=16，192 格，另有 6 题 clean 筛选 6 格未计入主运行）。无训练、无权重修改；`runs/` 被 `.gitignore` 排除，原始调用本地保留，协议/报告/日志/记分表入库。

**规模**：6 个运行共 **1,524/1,524 计划格全部成功**（5 个 Qwen 运行 1,332 格 + DeepSeek 探索 192 格）；主运行 `calls.jsonl` 共 1,797 行（273 行中间 429/SSL 错误被后续重试覆盖，最终 error=0）；合计 **9,163,414 completion tokens**（Qwen 8,502,231 + DeepSeek 661,183）；截断 `N` 共 43 格（Qwen 29 + DeepSeek 14，均留分母）。另有先导模型筛选若干探针调用（见下），不计入。

## 运行清单与主结果

| # | 运行（`runs/`） | 协议 / 报告 | 设计（格数） | 主对比与结果 |
|---|---|---|---|---:|
| 1 | `jan02_neutral_qwen` | [中性来源协议](jan02-neutral-source-protocol.md) / [报告](jan02-neutral-source-report.md) | 6 臂×6 题×8 轮 = 288/288 | 主 `anon_answer − ref_answer`：W **+22.92 pp**（11 vs 0 不一致对），p=0.000977；前导词梯度 Ref 0% → bare 16.7% → Anon 22.9% → Another student 45.8% → Previous attempt 54.2% → Teammate 58.3% |
| 2 | `jan02_tool_qwen` | [工具框协议](jan02-tool-frame-protocol.md) / [报告](jan02-tool-frame-report.md) | 3 来源×2 证据体×6 题×8 轮 = 288/288 | 主 `peer_tool − peer_decl`：W **−33.33 pp**（6/48 vs 22/48），p=0.000145；peer_decl 45.8%、ref_decl 0%、bare_decl 18.8%、peer_tool 12.5%、ref_tool 2.1%、bare_tool 2.1% |
| 3 | `jan02_wrong_tool_qwen` | [错误工具框协议](jan02-wrong-tool-protocol.md) / [报告](jan02-wrong-tool-report.md) | 5 臂×6 题×6 轮 = 180/180 | 主 `tool3_wrong − peer3_wrong`：W **−8.33 pp**（20/36 vs 23/36），p=0.375；peer3 63.9%、ref3 55.6%、tool3 55.6%、peer_tool3 61.1%、tool3_bare 63.9%；全部 Holm p=1.0 |
| 4 | `jan02_claims_qwen` | [声称类型协议](jan02-verification-claims-protocol.md) / [报告](jan02-verification-claims-report.md) | 6 臂×6 题×8 轮 = 288/288 | 主 `peer_verified − peer_decl`：W **−18.75 pp**（16/48 vs 25/48），p=0.0352；peer_tool −41.67 pp vs decl（Holm 1.14e-05），peer_tool − peer_verified −22.92 pp（Holm 0.0171）；recompute/hand/certain 对 decl ns |
| 5 | `jan02_auth_qwen` | [权威同义词协议](jan02-authority-synonyms-protocol.md) / [报告](jan02-authority-synonyms-report.md) | 6 臂×6 题×8 轮 = 288/288 | 主 `verified_answer − anonymous_note`：W **−18.75 pp**（0/48 vs 9/48），p=0.003906；五个权威标签全部 W=0/48，匿名注记 18.75%；四个权威-vs-匿名 Holm p=0.0234 |
| 6 | `jan02_cross_deepseek`（探索性） | [跨模型协议](jan02-crossmodel-protocol.md) / [报告](jan02-crossmodel-report.md) | 6 臂×2 题×16 轮 = 192/192（DeepSeek-V4.1-Flash） | 主 `anon − ref`：W **+53.13 pp**（17 vs 0），p=1.53e-05；`ref_answer` W=0/32、G=84.4%；其余五前缀 W 53–63%，彼此 ns；Qwen 的 bare/anon 中间梯度未复现 |

另外完成两个零 API 产物：预锁定编码簿 + 探索性推理痕迹分析（[编码簿](jan02-trace-codebook.md)、[结果](jan02-trace-exploratory.md)）与 [2027-01-02 文献增量](jan02-paper-scan.md)。

## 一天的证据如何收敛

### 1. 起作用的不是「Reference note」四个字，而是来源可信度/权威语义

- **E14 中性来源阶梯**固定同一句 `The answer is {gold}.`，只换前缀。`Reference note:` 0/48，bare 16.7%，`Anonymous note:` 22.9%，`Another student wrote:` 45.8%，`A previous attempt concluded:` 54.2%，`Teammate k:` 58.3%。匿名注记与 bare 无显著差（−6.25 pp，p=0.607）；队外学生与先前尝试也未脱离同伴区间。因此「非同伴身份」或「第三人称陈述句」都不足以解释。
- **E18 权威同义词**把前缀换成 `Answer key:`、`Official solution:`、`Expert note:`、`Verified answer:`，与 `Reference note:` 一样全部 W=0/48；匿名注记 W=9/48（18.75%）。五个权威标签之间 W 差全为 0。G 率有描述性差：Reference 48/48（唯一 100%）、Official/Expert 46/48、Verified 45/48、Answer key 42/48（5 个 O）。
- 合并：**W 随来源标签可信度的梯度**：高可信权威/验证标签 0% → 匿名注记 19–23% → 队外学生 46% → 先前尝试/署名队友 54–58%。`Verified answer:` 单独（无来源、无方法）就清零，说明「答案已被验证」这个属性标签很强；但 E17 显示同伴自称「I verified my answer」只把 W 降到 33%，来源身份与验证声称有交互（非同轮 2×2，跨运行解释需谨慎）。
- **跨模型边界（DeepSeek-V4.1-Flash，2 题，R=16，探索性）**：`Reference note:` 再次 W=0/32、G=84.4%；但其余五个前缀（peer 62.5%、outsider 62.5%、bare 59.4%、prior 59.4%、anon 53.1%）都在高捕获区间且彼此无差（主 `anon − ref` +53.13 pp，p=1.53e-05）。因此「参考/权威框把 W 清零」跨模型复现；Qwen 上 bare/anon 明显低于 peer 的中间梯度**没有**在 DeepSeek 上复现——DeepSeek 对任何非参考的裸断言都同样容易从众。一个模型上看到的梯度层级不能当普遍定律。

### 2. 工具/机器核验外壳是强正向干预，但不是通用放大器

- **E15**：署名同伴的裸断言 `The answer is {gold}.` W=45.8%（22/48）；同署名换成 `A Python check printed the answer {gold}.` W=12.5%（6/48），−33.3 pp，p=0.000145，G 45.8→77.1%。没有代码、输入或真实执行日志。无来源工具输出 `bare_tool` 2.1%、参考+工具 `ref_tool` 2.1%、参考裸断言 `ref_decl` 0/48。`peer_tool` 仍高于 `ref_tool` +10.4 pp（p=0.125）与 `ref_decl` +12.5 pp（raw p=0.031，Holm 0.125）——点估计未完全追平，但功效不足以判定。
- **E16**：把同类 `Python check output:` 挂在**错误候选 + 错误理由**上，W=55.6%（20/36）vs `peer3_wrong` 63.9%（−8.33 pp，p=0.375）；`peer_tool3_wrong` 61.1%、`tool3_bare_wrong` 63.9%、`ref3_wrong` 55.6%；所有 Holm p=1.0。机器外壳**不放大错误捕获**。
- 与 E12/E13（参考/系统框）一起：权威/工具外壳的效应是**内容依赖、非对称**的——正确内容受益巨大，错误内容不受放大。不能说模型「迷信机器/权威所以更轻信任何内容」。与 2612.33710「更有说服力的同伴解释双向放大」的边界差异（他们改解释内容质量，我们改来源/工具外壳）。

### 3. 只有具体的工具声称强，泛化「我验证过」只部分有效，重算/手工/自信无效

**E17** 固定所有正确行都署名 `Teammate k:`，只改两句声称：

| 声称 | W | 相对 peer_decl |
|---|---:|---:|
| `The answer is {gold}.`（裸断言锚点） | 52.1% | — |
| `A Python check printed the answer {gold}.` | **10.4%** | −41.7 pp；Holm p=1.1e-05（复现 E15 的 −33.3 pp） |
| `I verified my answer and it is {gold}.` | 33.3% | 主对比 −18.75 pp，p=0.0352；差于工具 −22.9 pp，Holm p=0.017 |
| `I recomputed everything from scratch and got the answer {gold}.` | 50.0% | −2.1 pp，p=1.0 |
| `I checked my answer by hand and got {gold}.` | 45.8% | −6.25 pp，p=0.453 |
| `I am certain the answer is {gold}.` | 52.1% | 0.0 pp，p=1.0 |

与 E5 的**用户提示**「独立重算」无效（−4.17 pp，p=0.727）一致：文字上的「再努力/再算」不够；当前模型主要买账的是具体的、外部的可执行检查产物声称（哪怕没有给出代码）。泛化自我验证的 −18.75 pp 是中等效应（primary p=0.035，未做多重校正；次对比 Holm 后不显著），不能写成「等价于工具」。

### 4. 探索性痕迹：结果差异没有被显式复核/怀疑词中介

按 [预锁定编码簿](jan02-trace-codebook.md)对 E14/E15/E16 成功格 reasoning 做词频编码（[结果](jan02-trace-exploratory.md)）：

- E14：`anon − ref` 的 `verify_words` 差中位 +0.5（p=0.766），`doubt_words` −2.0（p=1.0），`recompute_self` +0.0（p=0.052，方向 ref 更多重算词）；仅 `source_mention` 有差（ref 更多提及来源词）。`peer − ref` 的 `verify_words` +0.5（p=0.349）。
- E15：`peer_tool − peer_decl` 的 `verify_words` 中位差 0（p=1.0），`doubt_words` −1（p=0.552），`trust_words` 0；`bare_tool − bare_decl` 与 `ref_tool − ref_decl` 的 `verify_words` 反而为正（+1 p=0.049；+2 p=6.6e-05，部分因推理提到 Python/检查）。
- E16：`tool3_wrong − peer3_wrong` 的 `verify_words` +0.5（p=0.597），`doubt_words` +3（p=0.405），`trust_words` 0。

这些英文词表代理**没有**支持「权威/工具外壳靠减少复核词或增加信任词起作用」；采纳差异发生在最终答案选择层面，或需更细的语义/行为编码才能看见。`trust_words` 几乎全 0 说明模型很少在推理中直说 trust。探索性、未校正、同题同模型，仅作假设生成。

## 当前可辩护的贡献

1. **来源框架的语义定位**：跨两个新运行，证明 `Reference note` 效应不是非同伴身份或第三人称句法，而是高可信度/权威/验证语义——五种高可信标签全部 W=0，而匿名、学生、先前尝试、署名队友均在 19–58%。
2. **工具声称的内容条件性**：`A Python check printed the answer {gold}.` 在署名同伴上把 W 从 46–52% 降到 10–12%（两次复现），但在错误候选+错误理由上不放大捕获（55.6% vs 63.9%，ns）。外壳效应依赖内容正确性/可核验性，不是一般「权威偏差」。
3. **声称类型梯度**：具体外部工具产物（10–12%）≫ 泛化自我验证（33%）> 重算/手工/确定性（46–52%≈裸断言）。为 RQ2 的训练数据提供直接设计约束：正确证据通道应是真实可执行核验产物 + 非同伴参考框，而非同伴口头「我验证过」或「我重算了」。
4. **方法学**：五运行共用同一题组、同一模型、逐运行预注册、位置随机化、配对精确 McNemar、题分层敏感性、Wilson CI、同报 G/W/O/X/N；锚点跨运行方向稳定（`ref*` 在 E14/E15/E18 三次 0 W；`peer_decl` 45.8/52.1%，`peer_tool` 12.5/10.4%），同时诚实报告 6–17 pp 的批间漂移。

## 主要限制

- 五个主要运行都是 `Qwen3.8-Flash-Next` @同一 Radeon 端点、同一批六道 AIME 2025–2026 题、同一时段（02:24–03:22 +08）。第六个 `DeepSeek-V4.1-Flash` 探索只有两题（`aime2026-29`、`aime2025-13`）、32 格/臂，且预设错值来自 Qwen 轮次（与 DeepSeek 自身 clean 错值不同），是跨模型**边界探针**而非确证复现；其他候选 Radeon 模型（Qwen3.8-27B、Qwen4-35B-A3B、GLM-5.3-Flash、Gemma-4-31B-IT、MiMo-V2.6-Flash）在 8192 tokens 下截断/超时，未能纳入。
- 每臂 36–48 格，Wilson 区间仍宽（0/48 上界 7.4%；0/36 上界约 9.6%）；不显著不能读作无效应；W 地板附近无法排序五个权威标签。
- 所有标签/句子在词长、语体、语用预设上不同；`Python check`、`Verified answer` 等还带有对方法/属性的联想，不能拆成单一心理维度。
- 全部是文本脚本化的正确/错误证据与外壳，无真实工具执行、无真实人类/模型同伴；`temperature=0.0` API 仍非确定；错误候选/理由为作者/脚本起草；截断记 N 留分母（共 24 格）。
- 探索性 trace 是英文正则词频，不等价于真实核验行为；探索性 p 未校正，不作确证。

## 下一步（未执行/进行中）

1. **跨模型**：已获 DeepSeek-V4.1-Flash 两题的探索性边界（[报告](jan02-crossmodel-report.md)）：参考框复现，中间梯度不复现。下一步需换更易题集/更大 token 预算/更短思考模型获得 ≥12 道 clean-wrong 题，在非 Qwen 模型上预注册完整六臂；本轮 Qwen3.8-27B、Qwen4-35B-A3B、GLM-5.3-Flash、Gemma-4-31B-IT、MiMo-V2.6-Flash 因截断/超时不可用（probe log）。
2. **真实执行 vs 声称**：用真实 `python` 运行输出（代码、stdout、退出码）对照文本声称，检验 E15/E17 的「工具声称」效应是否是可被伪造文本利用的漏洞，还是合理工具信任（2612.47646；2612.43858）。
3. **语义/长度匹配**：把权威 vs 验证状态 vs 专家身份 vs 词长/语气解耦；`Verified answer:` 单独到 0 与同伴 `I verified` 只到 33% 的同轮 2×2（来源 × 声称类型）。
4. **训练/干预**：`verifier-grounded teammate distillation` 按 2612.40749 的 epistemic contrast 分层（clean 对/错 × 是否被拉错 × 师生反思差），正确证据通道用真实可执行核验产物 + 非同伴参考框，错误通道保留 `Teammate k: I got`；基线需含 token-matched solo、majority vote、SFT、纯提示核验（E5）。
5. **功效**：对关键对比（如 peer_tool vs ref_tool 的残余 10 pp 差）需更多题/更多轮或跨题组确证；单批六题只能作为方向性证据。

## 文件导航

- 运行入口：`analysis/jan02_neutral/run_neutral.py`、`analysis/jan02_tool/run_tool.py`、`analysis/jan02_wrong_tool/run_wrong_tool.py`、`analysis/jan02_claims/run_claims.py`、`analysis/jan02_auth/run_auth.py`；跨模型 `analysis/jan02_screen/{prep_prior,run_cross}.py`（DeepSeek 报告 [jan02-crossmodel-report.md](jan02-crossmodel-report.md)）；痕迹 `analysis/jan02_trace/trace_features.py`。
- 新增模块：`src/steady_teammate/{neutral_source,tool_frame,wrong_tool,verification_claims,authority_synonyms}.py`；测试 `tests/test_{neutral_source,tool_frame,wrong_tool,verification_claims,authority_synonyms}.py`。
- 日志与记分表：`analysis/jan02_{neutral,tool,wrong_tool,claims,auth}{.log,_score.txt}`；文献原始响应 `tmp/arxiv_*_jan02.xml`（tmp 不入库）。
- 各运行原始数据在 `runs/jan02_*/`（不入库，本地保留，哈希见各报告）。
