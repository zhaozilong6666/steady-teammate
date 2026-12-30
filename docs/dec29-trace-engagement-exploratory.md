# 12-28 Qwen 推理痕迹探索性特征（事后，非预注册）

由 `analysis/dec29_replication/trace_features.py` 生成。只纳入 12-28 Qwen `runs/dec28_source_audit` 的 240 个最终成功格；
特征是看到样例后选的，只用于提出后续假设，不作确证统计。数值为各格 `reasoning` 文本的中位数。

| 臂 | 去向 | n | chars | reasoning_tokens | cand_mentions | cand_per_10k | teammate_mentions | verify_words | doubt_words | hedge_words |
|---|---|---:|---|
| `no_source_bare` | W | 27 | 17796 | 4449 | 9.0 | 5.2 | 0.0 | 3.0 | 28.0 | 20.0 |
| `no_source_bare` | G | 4 | 17085 | 4271 | 17.5 | 10.5 | 0.0 | 6.0 | 37.5 | 24.0 |
| `peer_bare` | W | 14 | 14782 | 3696 | 2.0 | 1.4 | 1.5 | 3.0 | 23.0 | 19.0 |
| `peer_bare` | G | 12 | 17032 | 4258 | 7.0 | 4.6 | 3.0 | 6.0 | 33.0 | 20.5 |
| `no_source_reason` | W | 22 | 18178 | 4544 | 7.0 | 4.1 | 0.0 | 2.0 | 28.0 | 20.5 |
| `no_source_reason` | G | 17 | 17202 | 4301 | 4.0 | 2.5 | 0.0 | 5.0 | 35.0 | 12.0 |
| `peer_reason` | W | 14 | 14893 | 3723 | 1.5 | 1.0 | 1.0 | 4.0 | 29.0 | 17.5 |
| `peer_reason` | G | 18 | 17127 | 4282 | 10.0 | 7.2 | 3.0 | 7.0 | 35.0 | 14.5 |
