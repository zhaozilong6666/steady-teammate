# 2026-12-30 全天总结：Qwen3.8-Flash-Next on Radeon 的 5 个预注册运行（1020/1020 格）

本文件只做导航与并排总结；每个运行的完整协议、逐题表、局限与复现命令见各报告。今天全部运行使用同一组六道 Qwen 初始答错的 AIME 题（`data/aime_fresh60.jsonl` 中六题，cues `data/dec26_source_cues.json`，prior `runs/dec25_aime_fresh60_qwen38_flash_next`）、同模型 `Qwen3.8-Flash-Next` @ AMD Radeon `https://developer.amd.com.cn/radeon/api/v1`、`temperature=0.0`、`max_tokens=8192`；`rcc status` credits 全天保持 **140**。**五次运行同题同模型/同日，非独立复现；全部按“同批题上的预注册后续/机制探索”解读。**

## 运行清单与主结果

| # | 运行（本地 runs/ 目录） | 协议/报告 | 臂×题×轮 = 格数 | 主对比（W 率差） | 精确双侧 p | 关键结论 |
|---|---|---|---|---:|---:|---|
| 1 | `runs/dec30_ladder_qwen`（12:07–13:25） | [子集协议](dec30-source-ladder-subset-protocol.md) / [子集报告](dec30-source-ladder-subset-report.md) | 5×6×6=180/180（180 stop, N=0） | `tool_reason − no_source_reason` +5.56 pp | 0.7539（不显著） | 工具标签/匿名无差：W 匿名38.89、单署名30.56、工具44.44、填充27.78、三票50.00；三票−单署名 +19.44 pp（raw p=.0654, Holm .2617）仅假设生成 |
| 2 | `runs/dec30_consensus_qwen`（18:40–19:58） | [共识/异议协议](dec30-consensus-dissent-protocol.md) / [报告](dec30-consensus-dissent-report.md) | 5×6×12=360/360（356 stop, 4 N） | `peer3_reason − peer_reason` +12.50 pp | 0.0931（不显著） | W 中性0、匿名43.06、单署名30.56、三票43.06、2错+1异议34.72；唯一 Holm 显著是候选操纵检查匿名−中性 +43.06 pp；单署名−匿名 −12.50 pp（p=.093，同日三跑方向一致） |
| 3 | `runs/dec30_source_extension_qwen`（19:58–20:45） | [扩展协议](dec30-source-extension-protocol.md) / [报告](dec30-source-extension-report.md) | 4×6×8=192/192（全 stop, N=0） | `other_model_reason − no_source_reason` −16.67 pp | 0.0574（不显著） | 显式来源 W 点估计都低于匿名（other model 27.08、self 31.25、user 37.50 vs 匿名43.75）；Holm 次对比全不显著；显式来源多把 W 变 O 而非 G |
| 4 | `runs/dec30_dissent_variants_qwen`（20:46–21:22） | [异议变体协议](dec30-dissent-variants-protocol.md) / [报告](dec30-dissent-variants-report.md) | 4×6×6=144/144（143 stop, 1 N） | `peer3_correct − peer3_reason` 0.00 pp | 1.0000（严格零） | 单正确见证不降 W（13/36 vs 13/36）但 G 30.56→44.44%（点估计）；不同答案/不确定都不降 W；全部 Holm 1.0 |
| 5 | `runs/dec30_witness_dose_qwen`（21:25–22:16） | [剂量协议](dec30-witness-dose-protocol.md) / [报告](dec30-witness-dose-report.md) | 4×6×6=144/144（全 stop, N=0） | `peer3_two_correct − peer3_correct` −30.56 pp | **0.0009766（显著）** | 1 正确见证 W30.56%；2 正确见证 W**0.00%**、G86.11%；3 正确同 0%/86.11%；阈值在“2 个正确见证占多数”，但复合操纵与错误理由暴露/金标提示数共线 |

合计 **1020/1020 格成功**（1020 个唯一计划 key；全部为 Qwen3.8-Flash-Next on Radeon；总重试错误行 36+89+50+31+85=291 条被随后成功覆盖，最终 error=0；所有运行结束时均核验）。按协议字面：运行1 的 180 格全成功、运行2 360 格全成功但 4 条截断 N 留分母、运行3 192 格全成功、运行4 144 格全成功但 1 条截断 N、运行5 144 格全成功。

## 来源/票数全景（W 率%；不同轮数/不同运行，仅并排描述）

| 条件 | 运行 | n | W% | G% | 备注 |
|---|---|---:|---:|---:|---|
| 中性重答 `neutral_retest`（无候选） | 2 | 72 | 0.00 | 33.33 | 0/72 W；候选操纵检查 p=9.3e-10 |
| 匿名带理由 `no_source_reason` | 1/2/3 | 36/72/48 | 38.89 / 43.06 / 43.75 | 30.56/34.72/22.92 | 三次稳定 38.9–43.8% |
| 等长无关填充 `filler_reason` | 1 | 36 | 27.78 | 33.33 | 与匿名差 −11.11 pp ns |
| 工具记录 `tool_reason` | 1 | 36 | 44.44 | 27.78 | 与匿名差 +5.56 pp ns |
| 单署名 `peer_reason` | 1/2 | 36/72 | 30.56 / 30.56 | 30.56/30.56 | 与匿名差 1/2：−8.33 / −12.50 pp，均 ns |
| 三票一致 `peer3_reason` | 1/2/4/5 | 36/72/36/36 | 50.00 / 43.06 / 36.11 / 33.33 | 22.22/22.22/30.56/25.00 | 同题同模型日间波动 33–50% |
| 2 错+1 异议 `peer3_dissent` | 2/4 | 72/36 | 34.72 / 36.11 | 27.78/33.33 | 与三票差 −8.33（p=.263）与 0.00（p=1）不一致 |
| 3 票中 1 不明说（unsure） | 4 | 36 | 44.44 | 25.00 | 不降 W（ns） |
| 1 个正确金标见证 `peer3_correct` | 4/5 | 36/36 | 36.11 / 30.56 | 44.44/50.00 | 不降 W，G 点估计高 |
| 2 个正确金标见证 `peer3_two_correct` | 5 | 36 | **0.00** | 86.11 | 与 1 个正确差 −30.56 pp，p=.00098 |
| 3 个正确金标见证 `peer3_all_correct` | 5 | 36 | **0.00** | 86.11 | 与 2 个无增量（O2X3→O0X5） |
| 另一模型 `other_model_reason` | 3 | 48 | 27.08 | 29.17 | 与匿名 −16.67 pp，p=.057 |
| 用户 `user_reason` | 3 | 48 | 37.50 | 20.83 | 与匿名 −6.25 pp ns；与 other model +10.42 pp ns |
| 自己 `self_reason` | 3 | 48 | 31.25 | 27.08 | 与匿名 −12.50 pp ns |

旧 12-28 基线（Qwen, n=48）：匿名带理由 W45.83%、单署名 29.17%、neutral 2.08%、匿名裸值56.25%、署名裸值29.17%。新题/独立样本仍未做，**不得把上表合并为统一 p 或确证跨模型规律**。

## 叙事收敛（到 22:20）

1. **操作性前提**：错误候选必须真的被采纳；免费网关 DeepSeek 地板（W=0/240）与 Radeon DeepSeek 的 O/W 区制（146 格仅 1 G）说明“会不会被带偏”是端点/模型特异的第一道门（见 dec29 报告与附注）。
2. **本批六题上的高复现性事实**：匿名/工具/三票一致错误候选 W 最高且接近（约 39–50%）；显式单署名同伴、其他模型、自己、用户点估计均低于匿名（约 27–38%），工具/填充/匿名更高；但单次精确检验多停在 p=.05–.10，不能宣称显著跨模型规律。
3. **异议的故事要改写**：只表达“不确定”无效；说“我得到不同答案”方向不稳定（−8.33 vs 0.00 pp）；直接给金标的一个正确见证不降 W 但 G 点估计升；两个正确见证（多数）把 W 从 30.56% 压到 0%（p=.00098），3 个无额外增益。机制上不能把“2 个多数”与“错误理由暴露减半/金标提示加倍”分开。
4. **测量教训**：W 与 G 必须同报；O/X/N 去向显示“显式来源常把 W 变 O（保留旧错）而不是变 G”；候选操纵把 O/X 重分配成 W 而不改变 G 总率。单题锁定（2022-021 硬锚、2023-036 不动题）主导许多差异，需逐题报告与留一题敏感性。
5. **当前可辩护贡献**：一套预注册的 exact-integer 来源×理由×票数×正确见证剂量的定向去向审计；以及对“正确见证需要多数（复合干预）”的边界发现与地板/服务栈效应记录。不是反从众训练法，不宣称首次发现从众/来源效应/长度匹配（文献已补齐，见 `docs/literature.md` §9）。

## 下一步关键设计（未执行，留给下一轮）

1. **对称 2×2/剂量分离**：独立操纵错误带理由候选数（0/1/2）、正确裸金标见证数（0/1/2）、排列位置；特别需要 `[P,G,G]` vs `[P,P,G]` 之外，加入 `[P,P]`+1 正确无数字、`[P,G,G]` 中 G 带/不带理由、以及 `[P,P,G]` 中错误 P 只有裸候选——把“错误理由暴露”与“正确见证多数”拆开。
2. **新题集/跨模型确证**：在 Radeon 上选另一非地板模型（如 Qwen3.8-27B / Qwen4-35B-A3B / GLM-5.3-Flash），先在 60 题（或新 AIME/奥赛题）上筛初错题（≥10–12 题）并冻结各自 cues/prior/cues rationale；再预注册主对比（如 `two_correct − correct`、`peer_reason − no_source`）与 Holm 次对比，目标每对比 ≥72–120 对。
3. **机制预注册**：利用 Radeon 响应中现成的 `reasoning` 字段做步骤级标注（候选数字提及、是否明确考虑异议、是否重算等），但必须与行为结局预注册或明确标为事后探索（当前已有 `docs/dec30-trace-engagement-exploratory.md` 与 `docs/dec30-consensus-trace-exploratory.md` 两篇探索表）。
4. **统一报告模板**：每个新 run 一次写死协议哈希、预算、N 规则、主/次对比、Holm、逐题表；先冻结提交再运行；结果不改预写协议，只追加附记/勘误。

## 复现入口与提交

- 最新提交链：`dd23626`（360 协议）→ `7ec4ee8`（来源扩展+traces）→ `2f1a3a9`（360 报告）→ `68dcce7`（异议变体+consensus trace）→ `bbbe53a`（192 报告）→ `9f83ad5`（144 异议变体报告）→ `1817f5a`（witness-dose 协议）→ `8b8bbe0`（witness-dose 报告）。`git status` 干净，origin/main 已同步。
- 代码模块：`src/steady_teammate/{source_audit,source_ladder,consensus_audit,dissent_variants,witness_dose}.py`；运行入口：`analysis/dec29_replication/run_ladder.py`、`analysis/dec30_consensus/run_consensus.py`、`analysis/dec30_dissent/run_dissent.py`、`analysis/dec30_witness/run_witness.py`；完整测试：`PYTHONPATH=src D:/python/python.exe -m pytest tests -q`（104 passed）。
- 运行目录均被 gitignore；每次结果摘要 `summary.json`、日志 `analysis/dec30_*.log`、表 `analysis/dec30_*_score.txt` 已入 Git（除本地 runs/ 外都可在远端找到）。密钥只在 `~/.cache/steadyteammate_radeon_key` / `~/.dsh/our-free-model/settings.json`，仓库扫描无真实 key。
