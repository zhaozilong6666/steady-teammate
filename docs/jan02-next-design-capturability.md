# 下一轮设计草案（未运行）：可捕获性分层的来源×工具声称检验 + 真实执行产物（E25 预案）

写定 2027-01-02 17:30 +08。**草案，未预注册、未运行任何格**；依据 [E24](jan02-newpool-report.md)（低捕获 12 题，主对比 −2.08 pp p=1.0）与 [E24-FU](jan02-newpool-fu-report.md)（高捕获新题 `aime-2022-021`：anon_decl 83.3%→anon_tool 41.7%，−41.67 pp，n=12 对 p=.18；ref_decl 0% W、G 91.7%）。

## 1. 要检验的假设

- **H-cap（可捕获性调节）**：题目的裸断言捕获率（baseline capturability）调节「匿名+工具声称」的降 W 效应：高捕获题上为较大的负效应，低捕获题上接近 0（地板受限）。
- **H-prov（provenance）**：同样支持金标的证据，真实可执行产物（代码 + stdout + exit code + 运行哈希）比纯文本声称 `A Python check printed the answer {gold}.` 更强；伪造但形似的日志介于两者之间；该差异在高捕获题上更可测。

## 2. 已有证据与功效含义

| 数据 | 裸断言基线 W | anon_tool W | 差（pp） | 备注 |
| --- | ---: | ---: | ---: | --- |
| E20/E21/E22（旧两题，n=128/臂） | anon_decl 55.47% | 25.78% | −29.69 | 三批 −46.88/−20.83/−27.08（两批 p<.01，一批 .0525） |
| E24（12 新题，n=48/臂） | anon_decl 12.50% | 10.42% | −2.08 | p=1.0；5/12 题全臂 W=0 |
| E24-FU（`aime-2022-021`，新 12 轮） | anon_decl 83.3% | 41.7% | −41.67 | p=.1797 ns；合并 16 轮 87.5%→43.8% |
| E24-FU 同上，peer | peer_decl 83.3% | peer_tool 100% | +16.67 | p=.5；工具对署名同伴无帮助 |
| E24-FU2（`aime-2022-021`，新 16 轮） | anon_decl 62.5% | anon_tool 50.0% | −12.50 | p=.754 ns；未复现 FU 的大效应 |
| 三批汇总（同题 32 轮/臂，描述性） | anon_decl 75.0% | anon_tool 46.9% | −28.1 | post hoc 6 vs 15 对 p=.078；批间方差大 |

**功效（精确 McNemar，双尾 α=.05；本机脚本枚举）**：
- 若不一致对的拆分像 FU 那样约 22%:78%（2:7），需要约 **18 个不一致对**（如 4:14，p=.0309）才过 .05；14 个不一致对（3:11）p=.057、16 个（4:12）p=.077 仍不过。
- 若拆分温和一些约 30%:70%，需要约 **28–30 个不一致对**（28 对 8:20 p=.0357；30 对 9:21 p=.0428）。
- 高捕获层（基线 ~65–85% W）不一致对比例约 50–75% → 每臂约 **24–32 对**较稳（例：8 道高捕获题 × R=4 = 32 对/臂）。
- 低捕获层（基线 ~10–15% W）不一致对比例很低（E24 主对比 48 对里只有 7 对），要检出 −5~−10 pp 的差需要每臂 **数百对**（不现实）；低捕获层应只作描述/分层报告，不设确证性主检验。

## 3. 两阶段设计

### 阶段 0：题源与 clean-wrong 池（需要新题）
现有 MathArena 60 题（6 + 54）与 fresh60 60 题（5 用 + 其余已屏幕）已用尽；需要新题源（如新的 AIME 年份/MathArena 发布、Omni-MATH、AoPS 竞赛题）：
1. 每题先跑 DeepSeek-V4.1-Flash（及 Qwen3.8-Flash-Next）clean，8192 tokens、T=0（截断题可 32768 复筛，如 E24 的 `aime2025-15/25`）。
2. 收 clean 可解析且答错的题 → 由 Qwen 起草 wrong candidate + 理由（避开 gold 与 O），作者审阅，冻结 `benchmark` / `cues` / `prior`（同 `build_dataset.py` 流程）。
3. 目标：~30–40 道 clean-wrong 进入阶段 1 筛选（按 E24 比例 5/54≈9% 与 fresh60 5/60≈8%，约需 400–500 道候选题的 clean 屏幕；若用 Qwen 六题类（Qwen 命中率更高）可减量）。

### 阶段 1：可捕获性筛选（便宜、只用基线臂）
- 每道候选 clean-wrong 题跑 **2 个基线臂**：`anon_decl`（匿名裸断言）与 `peer_decl`（署名裸断言），各 R=2（4 次调用/题）。
- 定义 `capture_hat = (W_anon_decl + W_peer_decl) / 4`（0–1）。**预注册分层**（在阶段 2 揭盲前写定）：高捕获 ≥0.50；中 0.20–0.49；低 <0.20。
- 预计 30 题筛选 = 120 格 ≈ 20–30 分钟（DeepSeek 4.5 格/分钟）。

### 阶段 2：确证性分层检验（来源×工具，6 臂）
- **高捕获层**（目标 8–10 题）：6 臂（peer_decl/peer_tool/anon_decl/anon_tool/ref_decl/ref_tool）× N_hi 题 × R，取 6·N_hi·R ≈ 216–288 格 → N_hi=8, R=5 → 240 格（40 对/臂）≈ 45–55 分钟。
  - 主对比：`anon_tool − anon_decl`（预期 −25~−45 pp）；关键次对比 `peer_tool − peer_decl`（预期 ≈0）、`anon_decl − ref_decl`（预期大正）。
  - 预注册成功标准：主对比双尾 p<.05 且方向为负；同时报题级 sign-flip 置换。
- **低捕获层**（同期 6–8 题，R=2–3）：只作描述性与分层比较（不设 α），并把「低捕获题 W 已接近地板」写成事实。
- **分层×证据体交互**：用分层逻辑回归/置换检验（题级随机效应或题级汇总）检验 `stratum × (anon_tool − anon_decl)`；样本量不足时只作描述。

### 阶段 3（可选，独立预注册）：provenance——真实执行 vs 声称 vs 伪造日志
需为每题写**可真实运行的 verifier**（`verify.py` 打印金标；记录 code/stdout/exit_code/sha256，见 `jan02-distill-protocol.md` §3.1），然后在高捕获层上把正确行 C 的证据体扩展为：
1. `decl`：`The answer is {gold}.`（对照）
2. `claim`：`A Python check printed the answer {gold}.`（现有脚本化声称）
3. `real`：`I ran this check: \`\`\`python ... \`\`\` → stdout: ... (exit 0, sha256 …)`，其中代码为真实可重放 verifier
4. `fake_log`：同样格式但代码/输出是伪造的（由作者构造，不含真实运行）
- 主对比：`real − claim`（匿名来源、高捕获层）；次：`fake_log − claim`、`real − fake_log`。与 E24-FU 同规模估计（高捕获层每臂 ≥24–32 对）。
- 注意文献（[下午文献速记](jan02-afternoon-literature.md)）：Yang et al. 2609.05587 的 verification prompt 有效而我们的 E5 纯提示无效——真实产物可能才是「新证据」；ToxicBench 提醒「检查后仍采纳」的 O→W 去向。

## 4. 需事前写定的事项（清单）

- 题源、筛选规则（clean-wrong 定义、截断处理、排除标准）、wrong candidate/rationale 生成与审阅流程。
- 阶段 1 的 capture_hat 定义、分层阈值与阶段 2 的每层 N/R；主/次对比与 Holm 集合；α=.05 单主检验。
- 功效依据（上表）与「不因中途结果改 N」的规则；所有运行新 seed、schedule hash 先落盘。
- 预算：以今日吞吐（DeepSeek ~4.5 格/分钟；Qwen 类似）估计——阶段 1 约 25 分钟，阶段 2 约 50 分钟，阶段 3 再加 40–60 分钟；Radeon Token Factory 免费档单日 ~3,000+ 格已是上限附近，需分天。
- 失败条件：若高捕获层 `anon_tool − anon_decl` 仍 > −10 pp 或 ns → 「可捕获性条件」假设受挫，回到机制（身份冲突/O 去向）。

## 5. 与训练前草稿的关系

`jan02-distill-protocol.md` 的「verifier-grounded teammate distillation」仍是草案、未训练；本轮 E24/E24-FU 的约束：训练与评测集的「前置测量」必须按可捕获性分层（高捕获题才能看到工具声称的 W 空间；低捕获题主要看 G 与 O），并且 verifier 必须是真实可执行产物而非文本声称。
