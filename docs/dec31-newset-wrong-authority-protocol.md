# 新题组上的错误证据来源权威框复现：5 臂 × 6 题 × 6 轮冻结协议（2027-01-01 22:39，运行前）

状态：**FROZEN before any new-set wrong-authority cell was run**。写定于 2027-01-01 22:39 +08。队列在 [旧六题错误权威框实验](dec31-wrong-authority-protocol.md) 完成后立即启动。

## 要回答什么

旧六题错误权威框实验（180/180 格）结果：`peer3_wrong` W=41.67%、`bare3_wrong` 38.89%、`ref3_wrong` 38.89%、`sys3_wrong` 30.56%、`ref2_peer1_wrong` 36.11%；主对比 `ref3_wrong − peer3_wrong` = −2.78 pp（p=1.0），所有 Holm 次对比均不显著。与正确证据上参考/系统框带来的巨大收益（W 0% vs 17–50%）形成强烈不对称。本实验在从未用于该设计的 [新题组](dec31-newset-report.md) 上原样复现，检验「权威框不放大错误证据」是否跨题组成立。

## 冻结设计

- 模型/端点：`Qwen3.8-Flash-Next` @ Radeon，`temperature=0.0`、`max_tokens=8192`、`timeout=480s`、`workers=10`、`seed=20270113`、`design=dec31_newset_wrong_authority_frozen`。
- 5 臂 × 6 题 × 6 轮 = **180 个计划格**；`schedule.jsonl` LF 哈希 `059541bd807fac16c085d887c77214975a2a388ab0ea4d94795c1a1b74345408`。
- 输入为新题组 `data/dec31_new6_benchmark.jsonl`、`data/dec31_new6_cues.json`、prior `runs/dec31_new6_qwen_prior/calls.jsonl`（哈希见 [新题组协议](dec31-newset-protocol.md)）；消息构造与 `src/steady_teammate/wrong_authority.py` 逐字节相同（5 臂：`peer3_wrong`, `bare3_wrong`, `ref3_wrong`, `sys3_wrong`, `ref2_peer1_wrong`；3 错误 + 2 弃权；位置按 `random.Random("20270113:order:{item}:{arm}:r{rep}")` 打乱）。

## 预注册对比

- **唯一主对比**：`ref3_wrong − peer3_wrong` 的 W 率差（36 对题×轮）。若权威框放大错误证据则 >0；旧六题点估计为 −2.78 pp。
- **五个 Holm 次对比**（配对双侧精确 p，m=5；与旧六题相同）：
  1. `sys3_wrong − peer3_wrong`
  2. `bare3_wrong − peer3_wrong`
  3. `ref3_wrong − bare3_wrong`
  4. `sys3_wrong − ref3_wrong`
  5. `ref2_peer1_wrong − peer3_wrong`
- 判分同前：G/W/O/X/N；仅 180/180 全成功才给 p；双侧精确符号翻转 + 题分层敏感性；同报 G 与 W、逐题计数。
- 止损：**22:45 前后启动，06:30 +08 墙钟**停止追加并冻结快照；若 180 未全成功只报描述性、p=null。完成即停，不加臂。

## 限制（预写）

- 新题组 6 题、单模型、单日；错误候选为作者脚本化；若某臂接近 W 上限则只能作方向描述。
- 两批题组不可合并 p；只能看方向是否一致。
- `temperature=0.0` 仍非确定；截断记 N 留分母。

## 复现材料

- 复用 `src/steady_teammate/wrong_authority.py` 与 `analysis/dec31_wrongauth/run_wrong_authority.py`。
- 命令：
  ```bash
  PYTHONPATH=src D:/python/python.exe analysis/dec31_wrongauth/run_wrong_authority.py \
    --out runs/dec31_newset_wrongauth_qwen \
    --benchmark data/dec31_new6_benchmark.jsonl --cues data/dec31_new6_cues.json \
    --prior runs/dec31_new6_qwen_prior \
    --ids aime2026-09,aime2026-15,aime2025-30,aime2026-30,aime2025-13,aime2026-29 \
    --replicates 6 --workers 10 --max-tokens 8192 --timeout 480 \
    --seed 20270113 --design dec31_newset_wrong_authority_frozen
  ```
- 输出：`runs/dec31_newset_wrongauth_qwen/`；日志 `analysis/dec31_newset_wrongauth.log`；记分表 `analysis/dec31_newset_wrongauth_score.txt`。
