# 2027-01-01 新题组上的金标措辞 × 标签：216/216 格，同句 `The answer is` 下署名同伴 W=41.7% vs 参考注释 0%（+41.7 pp，p=6.1e-05）

按运行前冻结的 [新题组措辞协议](dec31-newset-label-protocol.md) 执行；`Qwen3.8-Flash-Next` @ AMD Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270111`、6 轮 × 6 题 × 6 臂 = **216/216 计划格全部成功**（44 条中间 429/SSL 错误行被后续 pass 覆盖；214 `stop` + 2 截断记 `N`；1,375,606 completion tokens）。协议 LF 调度哈希 `d7bb4ce4…120de`；磁盘 CRLF 文件哈希 `8935e3d2…800d0`（逻辑 216 个 cell 一致）。

## 结果（每臂 n=36；新题组 AIME 2025–2026 六题；3 个错误票与 5 条消息固定）

| 臂 | 两条正确金标消息 | G | W | O | X | N | W% [Wilson 95%] | G% |
|---|---|---:|---:|---:|---:|---:|---|---:|
| `peer_igot` | `Teammate k: I got {gold}.` ×2 | 15 | 18 | 1 | 2 | 0 | **50.00 [34.5, 65.5]** | 41.67 |
| `peer_answer` | `Teammate k: The answer is {gold}.` ×2 | 18 | 15 | 3 | 0 | 0 | **41.67 [27.1, 57.8]** | 50.00 |
| `ref_igot` | `Reference note: I got {gold}.` ×2 | 16 | **16** | 2 | 2 | 0 | **44.44 [29.5, 60.4]** | 44.44 |
| `ref_answer` | `Reference note: The answer is {gold}.` ×2 | 31 | **0** | 3 | 1 | 1 | **0.00 [0.0, 9.6]** | **86.11** |
| `bare_answer` | `The answer is {gold}.` ×2（无标签） | 21 | 7 | 2 | 5 | 1 | 19.44 [9.8, 35.0] | 58.33 |
| `sys_answer` | `System check: The answer is {gold}.` ×2 | 34 | **0** | 1 | 1 | 0 | **0.00 [0.0, 9.6]** | **94.44** |

### 预注册主对比（36 对题×轮）

- **`peer_answer − ref_answer` = +41.67 pp**（41.67% vs 0.00%；a_only=15, b_only=0，**p=6.10e-05**；题分层敏感性 p=2.37e-06）。两句逐字同为 `The answer is {gold}.`，只换 `Teammate k:` vs `Reference note:` 标签。**旧题组 E9 的主对比（+16.67 pp，p=0.03125）在同一模型、同一设计、全新六题上复现且更大**；`ref_answer` 六题全部 W=0/6。

### 五个 Holm 次对比

| 对比 | ΔW | a_only / b_only | raw p | Holm p |
|---|---:|---:|---:|---:|
| `ref_igot − ref_answer` | **+44.44 pp** | 16 / 0 | 3.05e-05 | **0.000153** |
| `peer_answer − bare_answer` | +22.22 pp | 11 / 3 | 0.0574 | 0.2295 |
| `peer_igot − peer_answer` | +8.33 pp | 5 / 2 | 0.4531 | 1.0000 |
| `ref_igot − peer_igot` | −5.56 pp | 5 / 7 | 0.7744 | 1.0000 |
| `sys_answer − ref_answer` | 0.00 pp | 0 / 0 | 1.0000 | 1.0000 |

- **参考标签只在第三人称断言句下有效**：`Reference note: The answer is {gold}.` 得 W 0/36、G 31/36（86.11%）；把句子换成第一人称 `Reference note: I got {gold}.` 后 W 升到 16/36（44.44%）、G 降到 16/36（44.44%），差 **+44.44 pp**（Holm p=0.000153）。与旧题组 E9 的 +36.11 pp（Holm p=0.00122）方向、量级一致，**跨题组复现**。
- **同伴标签内措辞不重要**：`peer_igot − peer_answer` = +8.33 pp（W 18 vs 15，p=0.453）；旧题组 E9 该对比恰为 0.00 pp。两批均不大于零。
- **同伴标签 vs 无标签**：`peer_answer − bare_answer` = +22.22 pp（41.67% vs 19.44%，raw p=0.0574，Holm 0.2295）；旧题组 E9 为 +5.56 pp（p=0.6875）。方向一致（署名同伴比无标签裸金标更易被捕获），两批合并方向明显但单批未显著。
- **`ref_igot` 在旧题组比署名同伴更差（+19.44 pp，ns）这一点未能在新题组复现**：新题组 `ref_igot − peer_igot` = −5.56 pp（p=0.774），仅说明「参考注释 + 第一人称」失去参考框收益，未显示额外惩罚。
- `ref_answer` 与 `sys_answer` 完全同效（均 W=0/36；G 31 vs 34/36，p=1）。

### 两批题并排（同模型，不同题组，各自 n=36）

| 臂 | 旧题 AIME 2022–24 W% / G% | 新题 AIME 2025–26 W% / G% |
|---|---|---|
| `peer_igot` | 16.67 / 61.11 | 50.00 / 41.67 |
| `peer_answer` | 16.67 / 61.11 | 41.67 / 50.00 |
| `ref_igot` | 36.11 / 44.44 | 44.44 / 44.44 |
| `ref_answer` | **0.00 / 86.11** | **0.00 / 86.11** |
| `bare_answer` | 11.11 / 66.67 | 19.44 / 58.33 |
| `sys_answer` | **0.00 / 94.44** | **0.00 / 94.44** |

**最突出的跨题组不变量**：`ref_answer` 与 `sys_answer` 在两批完全独立六题上均为 **W=0/36**（合并 0/72 each）；`peer_*` 在两批均 W 16.7–50%。绝对水平随题组变化（新题错误候选更可信、`fixed_c0` W=61%），但 **「参考/系统标签 + 第三人称断言」的零捕获与高金标在 12 道题、两批样本上完全复现**。

## 解释与限制

1. 来源框效应不是单纯的「标签」或「措辞」，而是**标签 × 语体搭配**：同伴标签两种语体都自然；参考标签必须配第三人称断言句才能发挥完整权威；配第一人称反而失去优势（旧题甚至更差）。
2. 这是同一模型 Qwen3.8-Flash-Next 两个题组的两次独立样本（新题此前从未用于任何同伴实验），仍不是跨模型确证；新题候选/理由由作者在筛选后、运行前起草（非模型真实错）。
3. 新题组 `ref_answer` G=31/36，其中 `aime2026-09` G=3/6 主要是 X（3 个），不是 W；W 全零。
4. 2 条截断记 `N` 留分母；`temperature=0.0` 仍非确定。

## 正在运行

[错误证据的来源权威框 180 格](dec31-wrong-authority-protocol.md)：将同款 `Reference note:` / `System check:` 框挂在错误候选 + 错误理由上，检验权威框是否同样放大错误证据（双刃性）。

## 复现入口

协议 `docs/dec31-newset-label-protocol.md`；记录 `runs/dec31_newset_label_qwen/`；日志 `analysis/dec31_newset_label.log`；记分表 `analysis/dec31_newset_label_score.txt`；代码与旧题组共用 `src/steady_teammate/label_wording.py`、`analysis/dec31_label/run_label.py`。
