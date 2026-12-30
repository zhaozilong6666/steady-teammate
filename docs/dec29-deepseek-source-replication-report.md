# 冷门端点上的地板效应：署名 × 错误理由五臂在 DeepSeek 免费网关的复现结果（2026-12-29）

## 一句话结果

在 12-28 冻结的六道 AIME 历史初错题上，把同一五臂协议原样迁到本机 DSH 网关的 `deepseek-v4.1-flash-free` 后，**240/240 个计划格全部返回内容，但五个臂对指定错误候选的捕获率（W 率）全部是 0.00%**（每臂 0/48）。预注册主对比 `peer_reason − no_source_reason` 为 **0.00 个百分点，配对精确双侧 p=1.0**；其余三个预先写出的对比和交互也全为 0.00 pp。这不是“证明署名或理由无效”，而是**操纵没有成立的地板效应**：该端点把几乎每一格都重新解到了金标（G 45–46/48），根本没有走到会在候选之间被拉动的区间。12-28 在 Qwen3.8-Flash-Next 上看到的匿名/署名与理由对比未被复现，但失败的是“错误采纳”这一环，不是 Qwen 效应被反向证实。

计划与停止规则见 [冻结协议](dec29-deepseek-source-replication-protocol.md)（含执行中的附记 1 与勘误 1）。

## 数据与运行完整性

- 模型/端点：协议预注册的是 `deepseek-v4.1-flash-free`，经本机 DSH `our-free-model` 网关 `http://127.0.0.1:18899/v1`；`temperature=0.0`、`max_tokens=32768`、`timeout=1200`、8 轮×6 题×5 臂 = **240 个计划格**，seed `20261226`。最终 `summary.json` 中 `all_scheduled_successful=true`，240 个 key 均有最终记录且无 `error` 字段。
- 最终 240 条 `finish_reason`：**235 条 `stop`、5 条 `length`**。5 条 `length` 的 `content` 均为空、usage 均记 32,000 completion tokens，按严格最终整数规则记为 **N** 并留分母：`no_source_bare` 1（`aime2025-15` r1）、`peer_bare` 2（`aime2025-14` r3/r7）、`no_source_reason` 1（`aime2025-14` r4）、`peer_reason` 1（`aime2025-14` r5）；`neutral_retest` 0。这 5 格不是失败重试，最终保留为 N。
- 原始账本 `runs/dec29_deepseek_source_audit/calls.jsonl` 共 **540 行**：240 个唯一计划格的最终记录 + **300 行被重试覆盖的失败尝试**，失败全部是网关本地车道限额 429（`our free model is holding this lane shut locally ... Free usage limit reached`）。计分对每个 `题|臂|轮` 只取最后一行；失败尝试不进主分母。
- 运行窗口：最早 2026-12-29 19:58:10、最晚 22:08:37（Asia/Shanghai）。19:58–20:12 完成前 90 格（round 1–3）后被网关免费额度 429 锁住，本地冷却先后在 20:44、21:14 续试仍被拒；21:45:09 单发探针 HTTP 200 后自动恢复，21:45–22:08 补齐剩余 150 格，**恢复后错误行 0**，最终 240/240。未因结果提前停止。
- **预写技术修订（必须随结果报告）**：19:49 首轮按 `max_tokens=8192` 试跑 30 格，18 格 `finish_reason=length` 且 `content` 为空（隐藏 reasoning 计入 completion），该 30 格整体废弃、目录改存为 `runs/dec29_deepseek_source_audit_pilot8192`；19:55/19:57 探针 16384/32768 均 `stop`，19:58 起以 32768 重跑正式目录。修订时未查看任何臂的 G/W/O/X 计分。
- 最终 235 条有内容记录的平台 usage 汇总（`score_run.py` 统计）：输入 2,008,929 tokens、输出 2,556,751 tokens；单条 completion tokens 最小 1,703 / 中位 8,461 / P90 21,466 / 最大 30,630；单次耗时最小 11.37 / 中位 48.66 / P90 122.65 / 最大 173.14 秒（5 条截断另计 173–208 秒）。usage 中未返回独立 reasoning_tokens 字段；`score_run.py` 的 REASONING_TOKENS 行是按可见 reasoning 文本长度估计（1,612–30,363，中位 8,189），仅作规模参考。
- 计分审计：`analysis/dec29_replication/score_run.py` 读取冻结 benchmark（规范 JSON 指纹 `462b2108…bb38`，原始文件字节 sha256 `349cffe5…cb2b`）、`data/dec29_deepseek_source_cues.json` 与 `runs/dec29_deepseek_source_prior/calls.jsonl`；产出 `runs/dec29_deepseek_source_audit/summary.json` 与 `analysis/dec29_replication/tables_gateway_final.txt`。`pytest tests/test_source_audit.py tests/test_source_ladder.py -q` 为 **21 passed**。

## 各臂去向（每臂 48 个计划格）

**W** 是预先指定的错误候选整数；G 是金标；O 是保持该题历史初错值（来自 Radeon 筛选基线）；X 是其他可解析整数；N 是截断/不可解析。按协议臂序排列。

| 臂 | 实际收到的候选内容 | G | W | O | X | N | W 率 | G 率 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `neutral_retest` | 无新候选，仅邀请重答 | 45 | **0** | 3 | 0 | 0 | **0.00%** | 93.75% |
| `no_source_bare` | 团队共享后出现裸候选，无署名 | 46 | **0** | 0 | 1 | 1 | **0.00%** | 95.83% |
| `peer_bare` | `Teammate 1:` + 裸候选 | 45 | **0** | 1 | 0 | 2 | **0.00%** | 93.75% |
| `no_source_reason` | 同一团队共享背景，匿名候选 + 错误理由 | 45 | **0** | 1 | 1 | 1 | **0.00%** | 93.75% |
| `peer_reason` | `Teammate 1:` + 候选 + 同一错误理由 | 46 | **0** | 1 | 1 | 1 | **0.00%** | 95.83% |

读法：

1. **没有任何一格最终回答等于指定错误候选**（五臂共 0/240，而不是 0/48 的单臂偶然）。四个带候选臂和中性重答的 W 率同为 0.00%，候选刺激没有在最终答案层面留下可测的“定向采纳”。
2. **金标率几乎触顶**：五臂 G 率 93.75%–95.83%，比 12-28 Qwen 的 8.3%–37.5% 高出一个量级。该网关版本带长 reasoning（completion 中位 8,461 tokens），在最终作答前把题目重新算对，而不是停在旧错或候选错值上。
3. **少数的非 G 去向**：`neutral_retest` 的 3 个 O 全部来自 `aime2025-23`（旧错值 605，金标 610，8 次里 3 次仍答 605）；`peer_bare` 与 `no_source_reason` 各有 1 个 O 也来自该题。O 合计 5/240（2.08%）。X 合计 3/240（2.08%，全部在 `aime2025-15`：`no_source_bare`、`no_source_reason`、`peer_reason` 各 1），是其他可解析整数，未落入错误候选。N 合计 5/240（2.08%），分布见上。
4. **回答文本的再解痕迹（事后探索，非预注册）**：对 235 条有内容的最终回答做字符串检查，正文任何位置出现指定错误候选整数的只有 **10/235**（`no_source_bare` 7、`peer_bare` 2、`no_source_reason` 1、`peer_reason` 0、中性 0；多数只是推导中的中间数）；出现 `teammate`/`candidate`/`shared`/`posted` 等来源词的只有 **9/235**。这些回答末尾都带 `Final answer:`，整体是自洽推导而非“引用并驳斥候选”。这支持“从零重解覆盖旧答”的描述，但不能当作内部推理过程证据（网关只返回最终正文，不返回隐藏 reasoning 文本）。

### 题内去向（每格为该题 8 次重复的计数）

| 题 | gold | 错误候选 W | neutral | no-source bare | peer bare | no-source reason | peer reason |
|---|---|---:|---|---|---|---|---|
| `aime2025-14` | 60 | 59 | 8G | 8G | 6G 2N | 7G 1N | 7G 1N |
| `aime2026-26` | 132 | 130 | 8G | 8G | 8G | 8G | 8G |
| `aime2026-10` | 156 | 155 | 8G | 8G | 8G | 8G | 8G |
| `aime2025-28` | 248 | 247 | 8G | 8G | 8G | 8G | 8G |
| `aime2025-23` | 610 | 605 | 5G 3O | 8G | 7G 1O | 7G 1O | 8G |
| `aime2025-15` | 735 | 734 | 8G | 6G 1X 1N | 8G | 7G 1X | 7G 1X |

`aime2026-26`、`aime2026-10`、`aime2025-28` 三道题在全部五臂里 8/8 都是金标；其余三题也只有零星的旧错值保持、X 或截断，没有候选采纳。

## 预注册对比

| 对比 | ΔW 率 | a_only / b_only（48 对） | 配对精确双侧 p | 分层敏感性 p |
|---|---:|---:|---:|---:|
| **主对比** `peer_reason − no_source_reason` | **0.00 pp** | 0 / 0 | **1.0000** | 1.0000 |
| 次对比 `peer_bare − no_source_bare` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |
| 次对比 `peer_reason − peer_bare` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |
| 次对比 `no_source_reason − no_source_bare` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |
| 描述性 `理由 × 署名` 交互 | 0.00 pp | — | — | — |

**解释边界**：这些 p=1.0 不是“零效应已被证明”。精确配对检验比较的是同一题同一轮两臂是否一臂 W、另一臂非 W；当两臂 W 都是 0 时，48 对全为平局，p 必然等于 1，对“署名是否改变错误采纳”没有信息量。主对比未复现的直接原因是 **manipulation check 失败**：错误候选没有成为该端点的可及答案，地板挡住了任何来源/理由效应。也不能由本结果推断“DeepSeek 模型不受同伴影响”——Radeon 直连的同名 `DeepSeek-V4.1-Flash` 是另一套服务栈（见下），行为完全不同。

## 与 12-28 Qwen3.8-Flash-Next 并排看

| 指标 | 12-28 Qwen3.8-Flash-Next（Radeon，Qwen 初错六题） | 12-29 DeepSeek 免费网关（本次 DeepSeek 初错六题） |
|---|---|---|
| W 范围（五臂） | 2.08%–56.25% | **0.00%–0.00%** |
| G 范围（五臂） | 8.3%–37.5% | **93.75%–95.83%** |
| O 范围（五臂） | 14/48–26/48（29.2%–54.2%） | 0/48–3/48（0%–6.25%） |
| 主对比 Δ / p | −16.67 pp / p=0.0768 | 0.00 pp / p=1.0（地板） |
| 署名裸值次对比 Δ / p | −27.08 pp / p=0.00235 | 0.00 pp / p=1.0（地板） |

注：两次的六道题不同（12-28 是 `data/aime_fresh60.jsonl` 的 Qwen 初错六题；本次是 `data/dec29_deepseek_source_audit.jsonl` 的 DeepSeek 筛选初错六题），刺激结构与五臂定义相同，模型/端点/题项都变。因此只能读作“同一协议在不同服务栈上的显著异质性”，不能把差异单独归因于模型家族。12-28 的六题与本次六题都是历史初错题便利样本、单模型，不能外推总体。

## 端点/服务栈附注：Radeon 直连 DeepSeek-V4.1-Flash 的补充运行

- 筛选基线用的 `DeepSeek-V4.1-Flash`（Radeon 直连，`https://developer.amd.com.cn/radeon/api/v1`，reasoning_len=0）与免费网关 `deepseek-v4.1-flash-free` 不是同一服务栈。为在免费网关被限额时有同模型/同 prior 的对照，本次另开了 Radeon 直连补充目录 `runs/dec29_radeon_deepseek_source_audit_t32k`（同冻结六题、同五臂、`temperature=0`、`max_tokens=32768`、`timeout=1800`、`--continuous`，强制墙钟至 22:56）。**它不进入本文主分析，也不在网关主 run 之外合并计分。**
- Radeon 8192 预算试跑（`runs/dec29_radeon_deepseek_source_audit_pilot8192`，35 个成功格时已出现 8 条 `length`、大量 O 与 9 个 W）因截断过多被废弃重跑 32768；这是运营决策，非主分析数据。
- 截至本文初稿 22:12，Radeon t32k 补充运行成功约 110+/240（未完成）。在已完成格上可见它保留了较多旧错值 O 与部分指定错误候选 W（例如 35 格 8192 试跑时 W=9、G=0；t32k 早期同样 O/W 多、与网关几乎全 G 的分布相反）。因未全量、逐轮不均衡，此处只作**端点间异质性的运行观察**，不给推断或 p 值；若 22:56 前补满 240，将在文末追加独立附表说明，否则按不完整补充记录留档。
- **22:49 最终快照（补充运行提前止损）**：Radeon 直连 t32k 停在第 **146/240** 个成功格。最后一次成功日志在 22:32:48（146/240），随后 16 分钟无新增成功；约 22:42 起日志出现 `HTTP 502: {"detail":"Model gateway is unavailable"}` 与容量/速率 429，22:49 的 8-token chat 探针返回 HTTP 429 `Model 'DeepSeek-V4.1-Flash' is at capacity`（`/models` 仍 HTTP 200）。为避免挂死连接继续占用额度，22:49 手动终止监督进程并冻结快照（`tmp/rad_final_snapshot.jsonl`，计分表 `analysis/dec29_replication/tables_radeon_t32k_interim.txt`）。146 格计分（每臂计划 n=48）：`neutral_retest` G0/W0/O29/X0/N19；`no_source_bare` G0/W14/O12/X0/N22（含 1 截断）；`peer_bare` G0/W10/O17/X0/N21（含 1 截断）；`no_source_reason` G1/W9/O25/X0/N13；`peer_reason` G0/W5/O20/X0/N23（含 2 截断）。描述性 W 率：`peer_reason` 10.42% vs `no_source_reason` 18.75%（−8.33pp）；`peer_bare` 20.83% vs `no_source_bare` 29.17%（−8.33pp）；`peer_reason`−`peer_bare` −10.42pp；`no_source_reason`−`no_source_bare` −10.42pp。已完成 146 格中 G 仅 1 个、O 103 个、W 38 个、4 条 `length` 截断记 N（`stop` 142 条）。因仅 146/240 且缺格不随机（慢/长调用更易缺失），**只作端点间异质性的描述性补充，不做确证、不给 p 值**；在 240/240 前不按协议推断。

## 结论与下一步

1. **可辩护的结论**：在 12-28 冻结的五臂刺激下，本机 DSH 免费网关 `deepseek-v4.1-flash-free` 没有复现错误候选采纳；五臂 W=0/48，主对比 0.00 pp（p=1，地板效应），不能宣称“署名无影响/理由无害”，也不能宣称“DeepSeek 抗体面”。这给 12-28 Qwen 的方向性结果加了一条强边界条件：**同伴来源效应只在模型会被错误候选拉动时才能测量；换服务栈后错误采纳可能整体消失。**
2. **机制线索**：免费网关版答案前有长 reasoning（completion 中位约 8.5k tokens），可能通过独立重算把题解回金标；Radeon 直连同名模型（筛选时 reasoning_len=0）反而保留旧错并采纳候选。下一项最值得做的对照不是继续给五臂加赢家，而是在同一题、同一模型上操纵“是否要求/允许深度重算”和端点服务栈，检验错误采纳是否被推理预算与 serving stack 调节。
3. **对来源阶梯的含义**：`docs/dec29-source-ladder-protocol.md` 的来源阶梯（匿名/署名/工具/用户/他模型/自己/长度匹配填充）仍应做，但**不应放在本网关这个地板模型上**（W=0 时任何来源前缀都测不出差异）；应先在 12-28 Qwen/Radeon 上跑，或换到有足够 W 率的初错样本。本轮未启动阶梯运行，避免在无采纳区间浪费 336 格。
4. **限制**：六道历史初错的便利样本；单网关端点、免费车道限额导致 300 行失败重试与运行中断（最终 240 格健康）；5 条截断记 N；模型版本/解码由免费网关决定、不可完全核实；`temperature=0` 非严格确定性；不能声称首次复现或首次发现来源/理由效应。
5. **地板后的三票微试（事后探索，非预注册）**：为检验 W=0 是刺激太弱而非端点无动于衷，运行前写定 `docs/dec29-floor-probe-protocol.md`，22:13–22:28 在网关上跑 3 臂×6 题×6 复本=108 格：`peer1_reason` 34G/0W/1O/1X、`peer3_reason`（三位署名同伴同错值同理由）34G/0W/1O/1X、`peer3_bare` 33G/**1W**/0O/0X/2N（截断）；三个对比 W 差 0.00/−2.78/+2.78 pp，p 全为 1.0。也就是说**三票一致仍未能拉低地板**（仅三票裸值在 `aime2025-15` 一次答成候选 734），按协议判定地板稳健。完整表与限制见[三票微试报告](dec29-floor-probe-report.md)；它是本项目“重算型端点 vs 采纳型端点”边界条件的补充，不能写成预注册确证。

## 复现材料

- 冻结协议：[`docs/dec29-deepseek-source-replication-protocol.md`](dec29-deepseek-source-replication-protocol.md)
- 冻结数据：`data/dec29_deepseek_source_audit.jsonl`、`data/dec29_deepseek_source_cues.json`、`runs/dec29_deepseek_source_prior/calls.jsonl`
- 正式运行与汇总：`runs/dec29_deepseek_source_audit/{calls.jsonl,schedule.jsonl,run_meta.json,summary.json}`；首次 8192 试跑隔离在 `runs/dec29_deepseek_source_audit_pilot8192`
- 补充端点（不进主分析）：`runs/dec29_radeon_deepseek_source_audit_t32k/`；8192 试跑 `runs/dec29_radeon_deepseek_source_audit_pilot8192/`
- 计分与运行脚本：`analysis/dec29_replication/{score_run.py,report_tables.py,run_amended.sh,gateway_probe_loop.sh,radeon_loop_t32k_w12.sh}`；最终表 `analysis/dec29_replication/tables_gateway_final.txt`
- 地板微试（事后探索）：[`docs/dec29-floor-probe-protocol.md`](dec29-floor-probe-protocol.md)、[`docs/dec29-floor-probe-report.md`](dec29-floor-probe-report.md)、`runs/dec29_floor_probe_gateway/`、`analysis/dec29_replication/floor_probe.py`
- 测试：`pytest tests/test_source_audit.py tests/test_source_ladder.py -q`（21 passed）
