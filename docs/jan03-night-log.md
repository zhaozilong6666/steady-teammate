# 2027-01-02 夜间进度日志（20:00 →）

滚动记录；每条时间 +08。目标：持续推进到 2027-01-03 09:00，逐个 commit + push。

## 20:41 限流中断：Radeon key 当日额度用尽

- E26（pool2 六臂网格，`runs/jan03_pool2_grid`）20:00 启动，到 20:41 缓存 **121/288 成功格**，随后所有请求返回 `HTTP 429: Daily usage limit exceeded: at most 5 pts per day (Beijing time) for this key. It resets at 2027-01-02 16:00 UTC`（= 2027-01-03 00:00 +08）。进程已被停止；`calls.jsonl` 保留 121 成功格 + 若干 429 错误行。
- 恢复方式：00:00 +08 之后重跑 `python analysis/jan03_pool2/run_pool2.py --workers 10`（`run_witness_dose_audit` 会从 `calls.jsonl` 读回已完成格，只补缺的 167 格；`max_passes=4` 能覆盖 — 之前规划的 429 瞬态）。
- 待办队列（按顺序）：① E26 剩余 167 格 → summary + 报告 + commit；② E27（来源框×证据体 3×2，288 格，已预注册 `5e5a455`）→ 运行 → 报告 → commit。若新一天额度不够跑完 E27，如实报告当日成功的部分格/次日续跑，不擅改预注册 N。
- 21:00–00:00 窗口（不能调 API）：做 E25 事后轨迹探查（`docs/jan03-e25-trace-exploratory.md`）、整理文档；不再调 Radeon。
