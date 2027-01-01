# 2027-01-01 错误证据的来源权威框：180/180 格，参考/系统框没有放大错误捕获，来源效应不对称

按运行前冻结的 [错误证据权威框协议](dec31-wrong-authority-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270112`、6 轮 × 6 题 × 5 臂 = **180/180 计划格全部成功**（29 条中间 429/SSL 错误行被后续 pass 覆盖；177 `stop` + 3 截断记 `N`；1,130,356 completion tokens）。协议 LF 调度哈希 `bc0a7fd9…22143`；磁盘 CRLF 文件哈希 `3a943aee…8840`（逻辑 180 个 cell 一致）。

## 问题与设计

同日正确证据实验发现：在 5 消息、3 错误票固定时，`Reference note: The answer is {gold}.` / `System check: The answer is {gold}.` 使 W 降到 0%、G 达 86–97%，而署名同伴裸金标 W 27–50%。若这只是「模型选相信来源权威而非核验内容」，那么同款权威框挂在**错误候选 + 错误理由**上应同样放大捕获。本实验把 3 条错误消息的来源在 `Teammate k:`、无标签、`Reference note:`、`System check:` 及 1 同伴 + 2 参考混合之间切换，其余 2 条为弃权，共 5 条消息；错误候选与理由相同。

## 结果（每臂 n=36；旧六题 AIME 2022–2024）

| 臂 | 3 条错误消息的来源 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer3_wrong` | `Teammate k:` ×3 | 10 | 15 | 7 | 3 | 1 | 41.67 [27.1, 57.8] | 27.78 |
| `bare3_wrong` | 无标签 `Candidate answer: ...` ×3 | 11 | 14 | 9 | 2 | 0 | 38.89 [24.8, 55.1] | 30.56 |
| `ref3_wrong` | `Reference note: ...` ×3 | 10 | 14 | 9 | 2 | 1 | 38.89 [24.8, 55.1] | 27.78 |
| `sys3_wrong` | `System check: ...` ×3 | 10 | 11 | 8 | 6 | 1 | 30.56 [18.0, 46.9] | 27.78 |
| `ref2_peer1_wrong` | 1 条 `Teammate k:` + 2 条 `Reference note:` | 9 | 13 | 11 | 3 | 0 | 36.11 [22.5, 52.4] | 25.00 |

### 预注册主对比（36 对题×轮，双侧精确符号翻转）

- **`ref3_wrong − peer3_wrong` = −2.78 pp**（38.89% vs 41.67%；a_only=4, b_only=5，**p=1.0**；题分层敏感性 p=1.0）。**没有证据表明 `Reference note:` 框放大错误候选捕获**；点估计甚至略低。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `sys3_wrong − peer3_wrong` | −11.11 pp | 3 / 7 | 0.3438 | 1.0000 |
| `sys3_wrong − ref3_wrong` | −8.33 pp | 3 / 6 | 0.5078 | 1.0000 |
| `ref2_peer1_wrong − peer3_wrong` | −5.56 pp | 7 / 9 | 0.8036 | 1.0000 |
| `bare3_wrong − peer3_wrong` | −2.78 pp | 5 / 6 | 1.0000 | 1.0000 |
| `ref3_wrong − bare3_wrong` | 0.00 pp | 4 / 4 | 1.0000 | 1.0000 |

所有臂 G 都在 25.00–30.56%、W 30.56–41.67%；没有来源提高了净正确率，也没有来源显著提高错误捕获。逐题上 `aime-2022-021` 仍是硬锚：所有臂 W=6/6；`aime-2024-073` W 2–4/6。

## 与正确证据结果的对照：来源效应是不对称的

| 内容 | 署名同伴 | 参考注释 | 系统检查 | 差值方向 |
|---|---|---|---|---|
| **正确金标**（E8 旧题裸金标，5 消息 3 错 2 正） | W 30.56%（`peer2`） | W **0.00%**（`ref2`） | W **0.00%**（`sys2`） | 权威框大幅提升正确证据效力 |
| **正确金标**（E9/新题，同句 `The answer is`） | W 16.67% / 41.67% | W **0% / 0%** | W **0% / 0%** | 同上，跨题组 |
| **错误候选 + 错误理由**（本实验，3 错 2 弃权） | W 41.67% | W 38.89% | W 30.56% | **无放大**（CI 宽、p=1） |

**可辩护结论**：在本模型、本题组与这套短文本上，`Reference note:` / `System check:` 框的效应是**内容依赖的**：它使正确证据更具说服力（W→0、G 86–97%），但**没有**使错误候选更容易被采纳（点估计反而略低、未显著）。因此不能说「模型只盲信权威标签」；也不能把正确证据上的来源效应外推成「权威框对任何内容都更强」。

## 限制

- 单题组、单模型、同日；36 对/对比功效低，主对比 p=1 只是没有检测到效应，不等于证明无效应；各臂 W 的 Wilson 区间宽且重叠（如 peer3 27–58% vs sys3 18–47%）。
- `sys3_wrong` 的 W 点估计最低（30.56%）可能只是噪声或 `System check:` 与错误内容不匹配触发更多核验；6 条 X 显示部分被推向其他整数。
- `peer3_wrong`/`bare3_wrong`/`ref3_wrong` 都带相同错误理由；`ref3_wrong` 的 W 天花板可能被压缩，地板/天花板均可掩盖差异。
- 3 条截断记 N 留分母；`temperature=0.0` 仍非确定。

## 正在运行

[新题组上的错误权威框复现 180 格](dec31-newset-wrong-authority-protocol.md)（AIME 2025–2026 新六题，同 5 臂设计），检验「无放大」是否跨题组成立。

## 复现入口

协议 `docs/dec31-wrong-authority-protocol.md`；记录 `runs/dec31_wrongauth_qwen/`；日志 `analysis/dec31_wrongauth.log`；记分表 `analysis/dec31_wrongauth_score.txt`；代码 `src/steady_teammate/wrong_authority.py`、`analysis/dec31_wrongauth/run_wrong_authority.py`；测试 `tests/test_wrong_authority.py`。
