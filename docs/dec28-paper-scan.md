# 2026-12-28 文献定向核查：错误理由、来源署名与精确整数

本轮目的不是重做综述，而是给我们正在运行的五臂审计找最直接的邻项，提前堵住“首次研究”之类不可辩护的措辞。检索由只读子侦察执行，父会话用公开检索页复核了前三条的标题和日期；下面区分预印本、非同行评审 pilot 与已出版页面，不把摘要当成独立复现。Semantic Scholar 限流、GitHub API 429，未检索到不等于全球首创。

## 最直接的六条

1. **Protocol-dependent conformity in open-weight large language models under fixed wrong-peer signals** — Ling Xu 等，*AI Agent*，[论文页](https://www.oaepublish.com/articles/aiagent.2026.19)，DOI `10.20517/aiagent.2026.19`。他们在多选题固定指定错误选项，用五条 answer-only 同伴信号比较 batch/sequential/stepwise/self-iterative 等协议，并做保留历史消融。子侦察读到：把 `Source` 标签改成 `Model`，Qwen2.5-3B 的错误选项采纳从 87.79% 降到 13.70%；探索性措辞实验加入泛化理由后从 57.60% 升到 85.44%，但同时改长度和强调。**边界**：不是 AIME 初错整数、不是匿名共享对照，也没有干净拆分理由；但“固定错值、来源标签、轮次协议、理由提示”都已有组件证据。
2. **Who Convinced Whom? Tracing How LLMs Change Their Minds in Multi-Agent Systems** — Arnesh Batra 等，[arXiv:2610.35930](https://arxiv.org/abs/2610.35930)，2026-10-18。删除已有辩论上下文的答案行或推理行，并把同一段话在 self 与 peer 槽位互换。子侦察记录：仅答案的同伴影响 0.59 logits，仅推理 1.31，推理约占可归因影响 69%；同一文本放入 self 槽位在 Qwen/Llama/Gemma 也产生显著位移。**边界**：不是初错精确整数、也不是匿名共享条件，但已经直接比较 answer-only vs reasoning-only 并操纵来源归属。不能说我们首次比较错误理由和裸答案，也不能说谁署名只是表面修饰。
3. **When Models Defer to Wrong Answers: A Robustness Audit of Source-Attributed Cues in Multiple-Choice QA** — Manikandan Ravikiran、Siddharth Vohra，GroundLM @ EMNLP 2026，[ACL Anthology](https://aclanthology.org/2026.groundlm-1.69/)。固定错误选项，比较多类来源线索，主结果只在初始答对题上算 switch rate；只有选项、没有理由。**边界**：占据多选来源可信度线索，不回答 AIME 初错者转向指定错误整数。
4. **Talked Out of What They See? Peer Conformity in Vision-Language Models Interpreting Medical Images** — Zhuoqin Yang 等，[arXiv:2612.33710](https://arxiv.org/abs/2612.33710)，2026-12-20。医学影像 VLM 固定五条一致同伴投票，比较简单错误解释与 40–60 词更有说服力的错误解释，并设长度匹配中性文本；还操纵署名五模型/同模型五次/匿名。子侦察记录，更有说服力的错误解释提高纠正率 24.0–74.3 pp，也提高有害翻转 7.0–37.9 pp。**边界**：主对象是初对者的纠正/翻坏，不是初错 AIME 的指定整数捕获；但“错误解释比简单投票更有力”与匿名/署名线索不是新问题，且它已做长度匹配。
5. **The completeness cliff: models escape wrong reasoning until it's finished** — Alvin (Bowei) Zhang，[博客预印本](https://alvinzh04.github.io/blog/completeness-cliff.html)、[代码](https://github.com/AlvinZH04/Completeness-Cliff)，2026-07-25。**非同行评审 pilot**：AIME 2024/2025，固定同一错误答案，比较裸断言、泛化伪理由、15% 问题特定短理由、自己的完整错误推导；报告 short rationale 的恢复率依模型小幅升降，完整自有错误推导才使恢复崩塌。**边界**：不是同伴署名，通常模型本来会做这些题；但它已公开占据“AIME 精确整数 + 固定错值 + rationale vs bare”，我们甚至不能声称首次在该题域做这种消融。它提示“理由是否真的比裸值更强”应是待检验假设。
6. **Authority Bias in Language Models: Source Deference and User Agreement Are Not Interchangeable** — Abhinav Rajeev Kumar、Paras Chopra，[arXiv:2609.37616](https://arxiv.org/abs/2609.37616)，2026-09-29。自由回答中固定错误答案，比较无来源、核验来源支持、用户本人坚持，报告来源与用户效应可分离。**边界**：核验/检索式来源不等同于同伴或工具记录；它阻止把“权威来源效应”未经检验地改写成“工具记录一定强于队友”。

## 对当前窄问题的定位

- **不能宣称**：首次发现错误同伴带偏；首次比较 rationale 与 answer-only；证明错误理由一定比裸数字更有害；首次发现来源署名有效；首次研究重复/轮次协议；首次在 AIME 固定错值消融理由。
- **可以检验的窄问题**：在初错、精确整数、指定错值的边界内，同时正交操纵“裸错值/加错误理由”和“匿名共享/显式 Teammate 1”，描述金标纠正、保持原错、定向错值 W、其他整数 X、非答案 N，并保留题内多轮重复。贡献是精确联合估计与边界结果，不是任一主效应的首创权。
- **还要防的过度解释**：匿名臂仍处团队共享语境；理由臂比裸值臂多词，不是长度匹配的纯内容因果；API 重调用不是独立人类或独立模型；六道便利题不是总体样本。即使结果无差异，也只能说“本样本未检出”，不能说已证明理由/署名无作用。

## 下一步优先级（在结果出来后裁剪，不追着显著性换问题）

若出现值得追的署名或理由分离，竞争性解释是“队友标签只是一般来源提示/任何作者都同样有效”或“只是多出的词”；需要用同一富文本的多来源阶梯和长度匹配中性/无关文本做独立、预注册的探索，不宜在已见结果的六题上只加赢家臂。若结果为低捕获、无分离或不稳定，优先保留实测边界与完整数据，写清检验力限制，不用未执行的训练/门控故事替代证据。
