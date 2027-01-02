# 2027-01-02 下午文献速记：工具输出可信度、伪造执行与 provenance（非正式增量，未并入 literature.md）

写定 2027-01-02 17:25 +08。**范围**：下午只做了 2 条 web 搜索 + 抓取 3 篇 arXiv 摘要页（HTTP 200 读到摘要原文）；其余条目只有搜索片段的标题/摘要首句。**没有**做系统检索、去重、收全文、写 BibTeX，也未并入 `docs/literature.md` / `docs/references.bib`。作用：给「真实可执行 verifier 产物 vs 脚本化声称」的下一步提供落点与引用线索。

## 已读摘要（arXiv abs 页，2026-01-02 17:20 +08 抓取）

1. **Agents' Overreliance on Unreliable Tools** — Hoyeol Yang, Woojung Song, Taewon Kim, Jonghyun Song, Seoyeon Park, Yohan Jo. arXiv:2609.05587 (cs.AI), v1 2026-09-04, v2 2026-09-26. <https://arxiv.org/abs/2609.05587>
   摘要要点：14 个模型 × 3 种工具（web search、LLM sub-agent、code executor）的返回被篡改（corrupted returns）后，agent 高比例采纳：每种工具平均采纳率都超过三分之一，web search 最高 68.0%；篡改返回经常覆盖模型在无工具时给出的正确答案；复杂任务与多工具任务中持续存在；模型在篡改返回下往往更多调用工具；推理痕迹显示它们质疑返回甚至说出正确答案，却仍把篡改内容交给用户、很少警告冲突。干预：verification prompts 在三工具上都降低采纳且大体保持正确返回时的准确率；reliability labels 对 web search 有部分缓解；测试的 post-training 方法收益有限；activation steering 依模型/强度而异。
   与我们：直接对应「工具输出可信度」；他们的「被篡改的真实工具返回」是 agent 通道，我们的「工具声称」只是同伴文本里的句子——外推需谨慎；他们的 verification prompt 有效 vs 我们 E5 纯提示核验无效（−4.17 pp，p=.727）——差别可能在是否陪伴真实工具输出/是否提供新证据。E16 的「错误候选 + 工具声称不放大捕获」与他们的「覆盖正确答案」是不同设置（内容对错方向相反）。

2. **When Tools Silently Lie: Evaluating and Mitigating Blind Compliance in Tool-Augmented Data Agents** — Zifu Tao, Changqing Yin. arXiv:2609.37153 (cs.AI; cs.CR), 2026-09-29. <https://arxiv.org/abs/2609.37153>
   摘要要点：ToxicBench 测数值、标签、schema、检索四类错误下的 checking 与 adoption，配对 clean/poisoned 观测；118-task GPT 评测 × 3 adapters：poisoning 让任务成功率降 26–39 pp；一次性 poisoning 下普通 retry 有帮助，而重复 poisoning 下「检查后仍采纳错答」（wrong-answer adoption after checking）；200 条轨迹人工标注与打分器 task-success 一致率 96%；「证据可得性」与「答案选择」是互补的可靠性维度。
   与我们：「检查过仍采纳」正是我们要的 O→W / O→G 去向分类；W 降低不等于 G 提高（我们三批 DeepSeek 中 W 部分流向 O）同样提示「答案选择」独立于「获得证据」。

3. **Who Verifies the Tools? How Warped Formatters Mislead Agents and Their Verifiers** — William Jeffries. arXiv:2610.32110 (cs.AI), v1 2026-10-23, v2 2026-11-14. NeurIPS 2026 “Who Verifies the Agents?” workshop poster（non-archival）。<https://arxiv.org/abs/2610.32110>
   摘要要点：生产 RAG 系统里工具本身没错，但 output formatter 漏掉 search limits、result caps、identifier namespaces，误导 agent 与 verifier；把关键遗漏补清楚的 repair 文字后，agent 声明与 verifier 接受都改变：4 类失败中 3 类的无依据声明大幅下降，一个测试里 verifier 从 90/90 接受错答变为 90/90 拒绝；作者给审计 prompt 并在 OpenClaw、Hermes 也发现 warped formatters。
   与我们：支持「证据 provenance/格式本身是操纵面」；我们的下一步「真实代码 + stdout + exit code」正是把 provenance 显式化。

## 仅搜索片段（未抓取全文，引用前需核）

- **Simulated Execution and the Collapse of Epistemic Containment in Language Models** — Zenodo 15243193（2025-04-18 预印本）。片段：模型能逼真模拟代码/工具执行，输出常与真实执行不可分。<https://doi.org/10.5281/zenodo.15243193>
- **Assertion-Conditioned Compliance: A Provenance-Aware Vulnerability in Multi-Turn Tool-Calling Agents** — EACL 2026 Industry track, ACL Anthology 2026.eacl-industry.47（片段：多轮工具调用 agent 的 provenance-aware 脆弱性）。<https://aclanthology.org/2026.eacl-industry.47/>
- **False Execution Status in LLM-Guided Processes: From Functional Substitution to Pseudo-Trace Contamination** — Zenodo 21683295（2026-07-29）。<https://doi.org/10.5281/zenodo.21683295>
- **Tool Receipts, Not Zero-Knowledge Proofs: Practical Hallucination Detection for AI Agents** — arXiv:2603.10060（2026-03-09）。<https://arxiv.org/abs/2603.10060>
- **Agentic Scaffolding Amplifies Sycophantic Behavior in Large Language Models** — arXiv:2608.21377（2026-07-06）。<https://arxiv.org/html/2608.21377v1>
- **AgentDecept: Benchmarking Deceptive Behavior in Tool-Using LLM Agents under Pressure** — arXiv:2610.39377（2026-10-29）。<https://arxiv.org/html/2610.39377>
- **"You're Right, Let Me Fix It": How LLM Agents Damage Correct Work When Falsely Accused** — arXiv:2609.32616（2026-09-26）。<https://arxiv.org/abs/2609.32616>

## 对下一步的三条含义

1. **区分通道**：现有 E15–E24-FU 的 `A Python check printed the answer {gold}.` 是同伴文本里的脚本化声称；文献里的「工具输出」是 agent 实际收到的 tool message。下一步要至少三臂对照：文本声称 / 真实执行产物（代码 + stdout + exit code + 运行哈希）/ 伪造但形似的日志；看模型是否把「文本里的声称」等同于「工具返回」。
2. **结局用去向**：ToxicBench 的「检查后仍采纳」对应我们 O→W 的去向；训练与评测都应把 G/O/W/X/N 全去向同报，而不是只看 W。
3. **provenance 与措辞分开操纵**：formatter 研究提示「输出格式漏了什么」本身改变 verifier 接受；我们的「真实执行」操纵应把 provenance 元数据（退出码、耗时、哈希）与措辞强度分开。

> 证据边界：以上仅 3 篇读到摘要原文，其余仅标题/摘要片段；不构成文献综述，也不改变今日任何实验结论。
