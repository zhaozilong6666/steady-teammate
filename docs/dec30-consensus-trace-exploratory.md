# 12-30 共识/异议实验：推理痕迹探索性特征（事后，非预注册）

由 `analysis/dec30_consensus/trace_features_consensus.py` 生成。纳入 `runs/dec30_consensus_qwen` 的 360 个最终成功格；
特征看到样例后选定，只用于提出后续假设，不作确证统计。数值为各格 `reasoning` 文本中位数。

| 臂 | 去向 | n | chars | reasoning_tokens | cand_mentions | cand_per_10k | social_mentions | verify_words | doubt_words | hedge_words |
|---|---|---:|---|
| `neutral_retest` | G | 24 | 16786 | 4197 | 1.5 | 0.7 | 0.0 | 7.0 | 33.0 | 12.0 |
| `no_source_reason` | W | 31 | 16136 | 4034 | 9.0 | 4.3 | 4.0 | 3.0 | 28.0 | 22.0 |
| `no_source_reason` | G | 25 | 16626 | 4157 | 7.0 | 4.0 | 5.0 | 6.0 | 30.0 | 14.0 |
| `peer_reason` | W | 22 | 14948 | 3737 | 3.0 | 2.0 | 2.0 | 3.0 | 30.0 | 17.0 |
| `peer_reason` | G | 22 | 16624 | 4156 | 11.0 | 7.3 | 4.5 | 6.5 | 36.0 | 9.0 |
| `peer3_reason` | W | 31 | 16237 | 4059 | 6.0 | 4.2 | 2.0 | 4.0 | 30.0 | 22.0 |
| `peer3_reason` | G | 16 | 17030 | 4258 | 5.0 | 3.2 | 3.5 | 7.0 | 33.5 | 16.0 |
| `peer3_dissent` | W | 25 | 15762 | 3941 | 3.0 | 1.9 | 2.0 | 4.0 | 36.0 | 18.0 |
| `peer3_dissent` | G | 20 | 17292 | 4323 | 16.5 | 11.3 | 3.5 | 5.5 | 31.0 | 16.0 |
