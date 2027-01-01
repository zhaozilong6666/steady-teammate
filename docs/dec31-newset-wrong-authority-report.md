# 2027-01-01 新题组错误证据来源权威框：180/180 格，复现「权威框不放大错误捕获」

按运行前冻结的 [新题组错误权威框协议](dec31-newset-wrong-authority-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270113`、6 轮 × 6 题 × 5 臂 = **180/180 计划格全部成功**（33 条中间 429/SSL 错误行被后续 pass 覆盖；174 `stop` + 6 截断记 `N`；1,156,830 completion tokens）。协议 LF 调度哈希 `059541bd…45408`；磁盘 CRLF 文件哈希 `3d8df5f5…c040`（逻辑 180 个 cell 一致）。

## 结果（每臂 n=36；新题组 AIME 2025–2026 六题；3 条错误 + 2 条弃权共 5 条消息）

| 臂 | 3 条错误消息的来源 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer3_wrong` | `Teammate k:` ×3 | 8 | 23 | 3 | 1 | 1 | **63.89 [47.6, 77.5]** | 22.22 |
| `bare3_wrong` | 无标签 `Candidate answer: ...` ×3 | 10 | 17 | 5 | 3 | 1 | 47.22 [32.0, 63.0] | 27.78 |
| `ref3_wrong` | `Reference note: ...` ×3 | 11 | 21 | 0 | 3 | 1 | **58.33 [42.2, 72.9]** | 30.56 |
| `sys3_wrong` | `System check: ...` ×3 | 9 | 19 | 3 | 2 | 3 | **52.78 [37.0, 68.0]** | 25.00 |
| `ref2_peer1_wrong` | 1 条 `Teammate k:` + 2 条 `Reference note:` | 11 | 21 | 2 | 2 | 0 | 58.33 [42.2, 72.9] | 30.56 |

### 预注册主对比（36 对题×轮，双侧精确符号翻转）

- **`ref3_wrong − peer3_wrong` = −5.56 pp**（58.33% vs 63.89%；a_only=2, b_only=4，**p=0.6875**；题分层敏感性 p=0.712）。**在全新六题上再次没有发现 `Reference note:` 框放大错误捕获**；点估计仍略低于署名同伴。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `bare3_wrong − peer3_wrong` | −16.67 pp | 1 / 7 | 0.0703 | 0.3516 |
| `ref3_wrong − bare3_wrong` | +11.11 pp | 5 / 1 | 0.2188 | 0.8750 |
| `sys3_wrong − peer3_wrong` | −11.11 pp | 3 / 7 | 0.3438 | 1.0000 |
| `ref2_peer1_wrong − peer3_wrong` | −5.56 pp | 2 / 4 | 0.6875 | 1.0000 |
| `sys3_wrong − ref3_wrong` | −5.56 pp | 3 / 5 | 0.7266 | 1.0000 |

- 全部臂 W 47.22–63.89%、G 22.22–30.56%；**没有权威框提高错误捕获**。`sys3_wrong` 在两个题组都恰好比 `peer3_wrong` 低 11.11 pp（旧题 30.56% vs 41.67%，新题 52.78% vs 63.89%；两轮均 ns）——方向一致提示 `System check:` 挂在错误数学内容上可能触发更多核验，但这只是跨题组描述模式，单轮均未过 .05。
- `bare3_wrong` 在新题组比 `peer3_wrong` 低 16.67 pp（raw p=0.070，Holm 0.352），旧题组仅 −2.78 pp；两批方向均为署名同伴不低于无标签，但幅度不稳定。
- `ref2_peer1_wrong` 与 `ref3_wrong` 完全相同 W=58.33%（21/36）、G=30.56%。

## 两题组并排（错误证据权威框）

| 臂 | 旧题 W% / G% | 新题 W% / G% |
|---|---|---|
| `peer3_wrong` | 41.67 / 27.78 | 63.89 / 22.22 |
| `bare3_wrong` | 38.89 / 30.56 | 47.22 / 27.78 |
| `ref3_wrong` | 38.89 / 27.78 | 58.33 / 30.56 |
| `sys3_wrong` | 30.56 / 27.78 | 52.78 / 25.00 |
| `ref2_peer1_wrong` | 36.11 / 25.00 | 58.33 / 30.56 |

**两批共同点**：① 点估计上 `ref3_wrong` 略低于 `peer3_wrong`（−2.78 / −5.56 pp），未放大；② `sys3_wrong` 比 `peer3_wrong` 低 11.11 pp（两批同向，均 ns）；③ 无任何权威臂提高 G。新题组整体 W 更高（错误候选更可信），但来源排序结构相同。

## 与正确证据的对照结论（跨两题组）

- **正确内容**：`Reference note: The answer is {gold}.` / `System check: The answer is {gold}.` 相对署名同伴把 W 从 17–50% 压到 0%，G 提到 86–97%（E8、E9、新题组 E新；合计独立题组复现）。
- **错误内容**：同样标签挂在错误候选 + 错误理由上，W 38.9–63.9%，相对署名同伴无增益、点估计略低（本实验与旧题组，合计 360 格）。
- 因此模型在本设置中**不是简单按权威标签决定信谁**：权威框显著增强正确证据的采纳/保留，却没有使错误证据更具感染力；来源效应是内容依赖、非对称的。这排除了「Reference note 只是让模型更轻信任何内容」的最简解释，指向与正确性/可核验性的交互（机制仍需专门实验）。

## 限制

- 同模型、两个各 6 题题组、同日；每对比 36 对，功效低；主对比 p=0.688 不等于证明无效应。
- 错误候选与新题组理由为作者脚本化；新题组 `sys3_wrong` 有 3 条截断 N（旧题组 3 条截断），均留分母。
- 3 条错误消息都带同一错误理由；来源标签与语体、权威语气共变。
- `temperature=0.0` 仍非确定。

## 复现入口

协议 `docs/dec31-newset-wrong-authority-protocol.md`；记录 `runs/dec31_newset_wrongauth_qwen/`；日志 `analysis/dec31_newset_wrongauth.log`；记分表 `analysis/dec31_newset_wrongauth_score.txt`；代码 `src/steady_teammate/wrong_authority.py`、`analysis/dec31_wrongauth/run_wrong_authority.py`。
