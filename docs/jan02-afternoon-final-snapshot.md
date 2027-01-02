# 2027-01-02 下午推进最终快照（15:18–17:45 +08）

一页式索引；细节见 [下午交接](jan02-afternoon-handoff.md)、[当日总结](jan02-day-summary.md)、各报告与协议。所有模型调用走 AMD Radeon Token Factory（`DeepSeek-V4.1-Flash` 与 `Qwen3.8-Flash-Next`）；`rcc credits status` 余额 140 未动（未开 GPU 实例）。

## 规模（含上午）

- **14 个有效设计、3,196/3,196 有效格全部成功**：上午 11 个（2,740 格）+ 下午 **E24**（288 格）+ **E24-FU**（72 格）+ **E24-FU2**（96 格）。
- 有效 completion tokens **15,353,952**（14,149,578 + 841,368 + 138,939 + 224,067）；截断 `N` 共 168 格（全部留分母）。
- 账本 17 份 `calls.jsonl`：3,564 个成功调用格、4,135 行（571 行瞬态 429/SSL/502 等错误在后续 pass 被覆盖，最终 error=0）、17,604,810 completion tokens、176 `length`。
- 新增测试 `tests/test_newpool_data.py`（锁定 12 题池指纹 `428ecf5e…` 与 cue 对应）；`pytest` 全套 exit 0；文档本地断链 0；`main` 与 `origin/main` 同步（tip `c59eb13`），working tree clean。

## 下午三个运行

| 运行（`runs/`） | 协议 / 报告 | 设计 | 主结果 |
|---|---|---|---|
| `jan02_newpool_grid`（E24） | [协议](jan02-newpool-protocol.md) / [报告](jan02-newpool-report.md) | 6 臂×12 新 clean-wrong 题×R=4 = 288/288；seed 20270127 | 主 `anon_tool − anon_decl` **−2.08 pp**（10.42% vs 12.50%，3 vs 4 对，p=1.0，题分层 1.0）**未复现**；7 项 Holm 全 1.0；W 逐臂 4.17–18.75%（31/288），O 31.6%；`peer_tool − peer_decl` +8.33 pp（p=.289）；ref 臂 W 最低（4.17/8.33%）、G 最高（56.25/50.00%）；题级 sign-flip p=1.0；探索性 G：`anon_tool` 43.75% vs `anon_decl` 27.08%（p=.115 ns），`anon_decl−ref_decl` G p=.00052 |
| `jan02_newpool_fu`（E24-FU） | [协议](jan02-newpool-fu-protocol.md) / [报告](jan02-newpool-fu-report.md) | 6 臂×1 题（`aime-2022-021`）×R=12 = 72/72；seed 20270128；事后选出 | 新 12 轮 W：peer_decl 83.3、peer_tool 100、anon_decl 83.3、anon_tool **41.7**（G 58.3）、ref_decl **0**（G 91.7）、ref_tool 16.7；主 −41.67 pp（2 vs 7，p=.180 ns）；`anon_decl−ref_decl` +83.33（p=.00195）；合并 E24 4 轮 n=16/臂：anon_decl 87.5→anon_tool 43.8 |
| `jan02_newpool_fu2`（E24-FU2） | [协议](jan02-newpool-fu2-protocol.md) / [报告](jan02-newpool-fu2-report.md) | 6 臂×1 题×R=16 = 96/96；seed 20270129；固定 N 复制 | W：peer_decl 87.5、peer_tool 81.25、anon_decl 62.5、anon_tool **50.0**（G 43.75）、ref_decl **6.25**（G 87.5）、ref_tool 25.0；主 **−12.50 pp**（4 vs 6，p=.754 ns）**未复现 FU 大效应**；`peer_tool−peer_decl` −6.25（p=1）；`anon_decl−ref_decl` +56.25（9 vs 0，p=.0039） |

**同题三批汇总（E24 4 + FU 12 + FU2 16 = 32 轮/臂，描述性）** W%/G%：peer_decl 84.4/6.2、peer_tool 87.5/3.1、anon_decl **75.0**/9.4、anon_tool **46.9**/**50.0**、ref_decl **3.1**/**90.6**、ref_tool 25.0/71.9。逐批 `anon_tool − anon_decl`：−50 → −41.67 → −12.50 pp（三批方向全负）；FU+FU2 合并 28 对 6 vs 13（−25.0 pp，post hoc p=.167）；全部 32 对 6 vs 15（−28.1 pp，post hoc p=.078，未预注册）。

## 主要结论（可辩护的版本）

1. **E20–E22 的「DeepSeek 上匿名+工具中等补偿」不是跨题稳定属性**：12 道新 clean-wrong 题裸捕获只有 10–12.5%（旧两题 53–55%），主对比 −2.08 pp p=1.0；5/12 题全臂 W=0，`aime-2022-021` 一题占 14/24 个 W 格；新题 O=31.6%。
2. **题的可捕获性（裸断言基线）是条件的假设**：唯一高捕获新题 `aime-2022-021` 三批方向一致为负，但 FU 的 −41.7 pp 被 FU2 固定样本复制缩小到 −12.5 pp（p=.754）；32 轮汇总 −28.1 pp（post hoc p=.078）、G 9.4→50.0%。表述：「方向一致、量级可能中等（约 −20~−30 pp）、统计脆弱、批间方差大」，不能写「高捕获新题复现了旧模式」，也不能写「工具声称无效」（低捕获题地板受限）。
3. **署名同伴+工具声称**：E24 +8.33 pp（ns）、FU +16.67 pp（ns）、FU2 −6.25 pp（ns）；三批同题汇总 84.4→87.5%——三处都没有收益。
4. **参考/权威框跨池最稳**：E24 ref_decl 4.17%、ref_tool 8.33% W（最低）、G 56.25/50.00%（最高）；FU/FU2 的 ref_decl W 0%、6.25%，G 91.7%、87.5%，`anon_decl−ref_decl` G p=.00052 / W p=.0039。低捕获池里 W 地板差只有 8.33 pp（p=.289 ns）。
5. **下一步**：见 [jan02-next-design-capturability.md](jan02-next-design-capturability.md)（阶段 1 基线臂预筛可捕获性并预注册高/低分层；阶段 2 高捕获层 6 臂多题正式检验；阶段 3 provenance 臂：真实可执行 verifier 产物 vs 文本声称 vs 伪造日志）；文献线索见 [jan02-afternoon-literature.md](jan02-afternoon-literature.md)（3 篇读到摘要原文 + 7 条搜索片段，未并入 literature.md；未做系统检索）。

## 主要文件

- 新运行报告：[E24](jan02-newpool-report.md)、[E24-FU](jan02-newpool-fu-report.md)、[E24-FU2](jan02-newpool-fu2-report.md)；协议：[E24](jan02-newpool-protocol.md)、[E24-FU](jan02-newpool-fu-protocol.md)、[E24-FU2](jan02-newpool-fu2-protocol.md)；[下午文献](jan02-afternoon-literature.md)、[下一轮设计](jan02-next-design-capturability.md)、[下午交接](jan02-afternoon-handoff.md)。
- 新数据：`data/jan02_newpool_benchmark.jsonl`（12 题，SHA `6a3bcc73…34b5b3`）、`data/jan02_newpool_cues.json`、prior `runs/jan02_newpool_prior/calls.jsonl`（本地）。
- 新代码：`analysis/jan02_newpool/{screen_new,rescreen_long,gen_cues,gen_cues_extra,build_dataset,run_newpool,run_fu,analyze_extra,fu_extra,fu2_extra}.py`；测试 `tests/test_newpool_data.py`。
- 计分：`analysis/jan02_newpool_score.txt`、`analysis/jan02_newpool_fu_score.txt`、`analysis/jan02_newpool_fu2_score.txt`；日志 `analysis/jan02_newpool{,_fu,_fu2}.log`、`analysis/jan02_newpool/screen*.log`。
- 已更新：`docs/jan02-day-summary.md`（标题/规模/第 12–14 行/下午两节）、`docs/innovation-brief.md` §19（含两次追加）、`README.md`（E24/FU/FU2 条目与叙述段）、`analysis/jan02_day/aggregate.json`、`docs/jan02-final-summary.md` / `docs/jan02-handoff.md` 顶部指针。
- Git：`ede9cc8`（E24 预注册）→ `d5fba33`（E24 报告）→ `9b4fb8e`（FU 预注册）→ `e2881af`（FU 报告）→ `045a401`（文献+设计）→ `93c0b94`（FU2 预注册）→ `ef11fc4`（FU2 报告与修订）→ `c59eb13`（SHA 尾部修正）；全部已 push 到 `origin https://github.com/zhaozilong6666/steady-teammate.git` 的 `main`。

## 未做 / 留给下一时段

- 真实可执行 verifier 产物 vs 脚本化声称 vs 伪造日志（未运行；文献与设计已备）。
- 机制 2×2×2（错票署名 × 正确行来源 × 证据体）与 O→G/O→W/G→W 去向的正式检验。
- 预筛高/低捕获分层、多题、足够 N 的正式预注册检验（E25 预案已写）。
- `verifier-grounded teammate distillation` 训练（仍为草案；未训练；GPU 实例未开）。
- 新的题源 clean 屏幕（现有 MathArena 60 + fresh60 60 已用尽；`aime2026-28` 32768 复筛 HTTP 502 未重试；fresh60 的 13 个截断未再复筛）。
- 系统文献增量（仅做了下午速记）。
