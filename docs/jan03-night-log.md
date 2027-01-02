# 2027-01-02 夜间进度日志（20:00 →）

滚动记录；每条时间 +08。目标：持续推进到 2027-01-03 09:00，逐个 commit + push。

## 20:41 限流中断：Radeon key 当日额度用尽

- E26（pool2 六臂网格，`runs/jan03_pool2_grid`）20:00 启动，到 20:41 缓存 **121/288 成功格**，随后所有请求返回 `HTTP 429: Daily usage limit exceeded: at most 5 pts per day (Beijing time) for this key. It resets at 2027-01-02 16:00 UTC`（= 2027-01-03 00:00 +08）。进程已被停止；`calls.jsonl` 保留 121 成功格 + 若干 429 错误行。
- 恢复方式：00:00 +08 之后重跑 `python analysis/jan03_pool2/run_pool2.py --workers 10`（`run_witness_dose_audit` 会从 `calls.jsonl` 读回已完成格，只补缺的 167 格；`max_passes=4` 能覆盖 — 之前规划的 429 瞬态）。
- 待办队列（按顺序）：① E26 剩余 167 格 → summary + 报告 + commit；② E27（来源框×证据体 3×2，288 格，已预注册 `5e5a455`）→ 运行 → 报告 → commit。若新一天额度不够跑完 E27，如实报告当日成功的部分格/次日续跑，不擅改预注册 N。
- 21:00–00:00 窗口（不能调 API）：做 E25 事后轨迹探查（`docs/jan03-e25-trace-exploratory.md`）、整理文档；不再调 Radeon。

## 20:45–20:50 等待窗口内的非 API 工作（已提交）

- E25 轨迹事后探查：`docs/jan03-e25-trace-exploratory.md`（commit `e5d6ba4`）——forged 臂 0/48 提到真跑值、hardcoded 少被指出、real 臂更短更信。
- `docs/jan03-e25-provenance-report.md` 补逐题不一致对 0:2 / 0:7 / 1:8（`6efb36c`）；`docs/innovation-brief.md` §20（`49cd4da`）。
- E28 预注册（`0be9627`）：Qwen 上的 provenance 复制（3 道 Qwen clean-wrong 题 `aime-2022-005`/`aime-2022-029`/`aime-2023-047`，各自写了真可执行 verifier 459/244/81；forged 真跑 1095/196/5），5 臂 × R=16 = 240 格，seed 20270201，模型 `Qwen3.8-Flash-Next`，调度哈希 `71a132d6…f24588`。
- 队列：00:00 后 ① E26 剩余 167 格（自动续跑）→ 报告；② E27（288 格）；③ E28（240 格，视额度）。

## 00:54–00:55 E26 完成 + E27 启动

- E26 于 00:54:13 跑完 **288/288**（00:00:20 续跑成功；此前缓存 121，本轮补 167；464 行 ledger = 288 成功 + 176 瞬态错误行）。结果：W% `peer_decl` 27.08、`peer_tool` 18.75、`anon_decl` 10.42、`anon_tool` 16.67、`ref_decl` 16.67、`ref_tool` 14.58；**主对比 `anon_tool − anon_decl` = +6.25 pp（3:0），p=.25，ns**；`peer_decl − anon_decl` +16.67 pp（Holm .0547 边缘）；capture_hat 高 1（`aime-2022-017` 0.917，参考臂也 W 5/6）、中 1（`aime-2022-005` .333）、低 6；N=89/288（30.9% 截断）。报告 `docs/jan03-pool2-report.md`、分 `analysis/jan03_pool2_score.txt`。
- 00:54:45 启动 **E27**（来源框 × 证据体 3×2，288 格，seed 20270132，`run_e27_frame.py --workers 10` → `analysis/jan03_e27_frame.log`）。
- 队列：① E27 → 计分 → 报告 → commit；② E28（Qwen provenance，240 格，`run_e28.py`）；③ 视额度决定其它；④ 早晨总结（`docs/jan03-morning-snapshot.md`）+ README/创新简报/日志收尾，全部 push。
