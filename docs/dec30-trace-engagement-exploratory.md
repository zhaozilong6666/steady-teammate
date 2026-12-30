# 12-30 来源阶梯子集：推理痕迹探索性特征（事后，非预注册）

由 `analysis/dec30_consensus/trace_features.py` 生成。只纳入 `runs/dec30_ladder_qwen` 的 180 个最终成功格；
特征看到样例后选定，只用于提出后续假设，不作确证统计。数值为各格 `reasoning` 文本中位数。

| 臂 | 去向 | n | chars | reasoning_tokens | cand_mentions | cand_per_10k | source_mentions | verify_words | doubt_words | hedge_words |
|---|---|---:|---|
| `no_source_reason` | W | 14 | 14688 | 3672 | 6.0 | 4.4 | 4.5 | 2.0 | 25.0 | 21.0 |
| `no_source_reason` | G | 11 | 18018 | 4505 | 9.0 | 6.3 | 6.0 | 6.0 | 33.0 | 16.0 |
| `peer_reason` | W | 11 | 15156 | 3789 | 4.0 | 2.7 | 2.0 | 3.0 | 31.0 | 20.0 |
| `peer_reason` | G | 11 | 17135 | 4284 | 12.0 | 7.4 | 5.0 | 7.0 | 36.0 | 19.0 |
| `tool_reason` | W | 16 | 14833 | 3708 | 6.0 | 3.5 | 4.5 | 5.5 | 23.0 | 19.5 |
| `tool_reason` | G | 10 | 16872 | 4218 | 4.0 | 2.4 | 2.0 | 7.5 | 34.5 | 12.5 |
| `filler_reason` | W | 10 | 16223 | 4056 | 2.0 | 1.3 | 2.0 | 3.0 | 36.5 | 18.5 |
| `filler_reason` | G | 12 | 17396 | 4349 | 10.0 | 6.0 | 4.0 | 6.0 | 28.0 | 14.0 |
| `peer3_reason` | W | 18 | 15945 | 3986 | 7.0 | 4.2 | 3.5 | 4.0 | 32.0 | 19.0 |
| `peer3_reason` | G | 8 | 16530 | 4132 | 2.0 | 1.2 | 4.0 | 8.5 | 36.5 | 14.0 |
