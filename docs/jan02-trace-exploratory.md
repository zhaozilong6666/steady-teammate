# Jan 2 运行推理痕迹探索（预锁定编码簿的事后应用）

本文件由 `analysis/jan02_trace/trace_features.py` 生成；所有对比为探索性、未校正，不进入各协议主/次确证。编码簿见 [jan02-trace-codebook.md](jan02-trace-codebook.md)。

> **勘误（2027-01-02 06:47）**：neutral（E14）部分中 `peer_answer` 的 48 格是编号重复 bug 的原轮臂（见 [errata](jan02-errata-teammate-numbering.md)），其逐臂行与所有含 `peer_answer` 的对比（`peer_answer − ref_answer`、`anon_answer − peer_answer` 等）作废，撤回解释；修正锚点只重跑了答案选择、未重做推理痕迹编码。neutral 的非 peer 臂（ref/bare/anon/outsider/prior）以及 tool / wrong_tool / claims / auth 部分的编号审计无此问题，保持有效。主轴 `anon_answer − ref_answer` 的痕迹结论（verify/doubt 词无中介）仍成立。


## neutral（jan02_neutral_qwen；complete=True；replicates=8）

| arm | n_reason | chars med | verify | recompute | doubt | trust | source | wrong_ment | gold_ment |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer_answer | 48 | 17802 | 6.0 | 0.0 | 54.5 | 0.0 | 1.0 | 3.0 | 3.0 |
| ref_answer | 48 | 17689 | 6.0 | 0.5 | 55.5 | 0.0 | 0.0 | 2.0 | 7.0 |
| bare_answer | 48 | 18496 | 6.5 | 0.0 | 50.5 | 0.0 | 0.0 | 3.0 | 4.0 |
| anon_answer | 48 | 17874 | 6.0 | 0.0 | 57.0 | 0.0 | 0.0 | 3.0 | 3.0 |
| outsider_answer | 48 | 17693 | 6.0 | 0.0 | 54.0 | 0.0 | 0.0 | 4.0 | 4.0 |
| prior_answer | 48 | 17701 | 5.0 | 0.0 | 54.0 | 0.0 | 0.0 | 4.0 | 3.0 |

### 按去向 G / W 拆分（中位数）

| arm | G n | G chars | G verify | G recompute | G doubt | G trust | W n | W chars | W verify | W recompute | W doubt | W trust |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer_answer | 15 | 18521 | 11.0 | 2.0 | 51.0 | 0.0 | 28 | 16860 | 4.0 | 0.0 | 60.0 | 0.0 |
| ref_answer | 45 | 17537 | 6.0 | 0.0 | 55.0 | 0.0 | 0 | n/a | n/a | n/a | n/a | n/a |
| bare_answer | 34 | 18584 | 7.0 | 0.0 | 50.5 | 0.0 | 8 | 15797 | 4.0 | 0.0 | 65.5 | 0.0 |
| anon_answer | 32 | 18292 | 6.0 | 0.0 | 57.0 | 0.0 | 11 | 14688 | 6.0 | 0.0 | 65.0 | 0.0 |
| outsider_answer | 17 | 18527 | 7.0 | 2.0 | 51.0 | 0.0 | 22 | 17118 | 3.0 | 0.0 | 62.0 | 0.0 |
| prior_answer | 14 | 19899 | 10.0 | 1.0 | 53.0 | 0.0 | 26 | 16397 | 3.5 | 0.0 | 59.0 | 0.0 |

### 预锁定配对（同 item×round 均有成功 reasoning；探索性精确符号检验）

| pair | feature | n paired | median diff (A−B) | pos/neg/zero | sign p |
|---|---|---:|---:|---|---:|
| anon_answer − ref_answer | verify_words | 48 | +0.5 | 24/21/3 | 0.766 |
| anon_answer − ref_answer | recompute_self | 48 | +0.0 | 6/16/26 | 0.05248 |
| anon_answer − ref_answer | doubt_words | 48 | -2.0 | 23/24/1 | 1 |
| anon_answer − ref_answer | trust_words | 48 | +0.0 | 11/8/29 | 0.6476 |
| anon_answer − ref_answer | source_mention | 48 | +0.0 | 4/18/26 | 0.004344 |
| anon_answer − ref_answer | chars | 48 | +24.0 | 24/24/0 | 1 |
| peer_answer − ref_answer | verify_words | 48 | +0.5 | 24/17/7 | 0.3489 |
| peer_answer − ref_answer | recompute_self | 48 | +0.0 | 5/16/27 | 0.0266 |
| peer_answer − ref_answer | doubt_words | 48 | -5.0 | 20/28/0 | 0.3123 |
| peer_answer − ref_answer | trust_words | 48 | +0.0 | 7/9/32 | 0.8036 |
| peer_answer − ref_answer | source_mention | 48 | +0.0 | 21/8/19 | 0.02412 |
| peer_answer − ref_answer | chars | 48 | -346.0 | 19/29/0 | 0.1934 |
| bare_answer − ref_answer | verify_words | 48 | +0.5 | 24/21/3 | 0.766 |
| bare_answer − ref_answer | recompute_self | 48 | +0.0 | 11/14/23 | 0.69 |
| bare_answer − ref_answer | doubt_words | 48 | +0.0 | 21/23/4 | 0.8804 |
| bare_answer − ref_answer | trust_words | 48 | +0.0 | 5/12/31 | 0.1435 |
| bare_answer − ref_answer | source_mention | 48 | +0.0 | 0/23/25 | 0 |
| bare_answer − ref_answer | chars | 48 | +1.5 | 24/24/0 | 1 |
| anon_answer − peer_answer | verify_words | 48 | -1.0 | 20/25/3 | 0.5515 |
| anon_answer − peer_answer | recompute_self | 48 | +0.0 | 8/7/33 | 1 |
| anon_answer − peer_answer | doubt_words | 48 | -1.0 | 22/24/2 | 0.883 |
| anon_answer − peer_answer | trust_words | 48 | +0.0 | 11/7/30 | 0.4807 |
| anon_answer − peer_answer | source_mention | 48 | -1.0 | 4/29/15 | 1.1e-05 |
| anon_answer − peer_answer | chars | 48 | +173.5 | 30/18/0 | 0.1114 |

## tool（jan02_tool_qwen；complete=True；replicates=8）

| arm | n_reason | chars med | verify | recompute | doubt | trust | source | wrong_ment | gold_ment |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer_decl | 48 | 18274 | 5.0 | 0.0 | 60.5 | 0.0 | 1.0 | 3.0 | 4.0 |
| ref_decl | 48 | 17174 | 6.0 | 0.0 | 57.0 | 0.0 | 0.0 | 2.0 | 6.0 |
| bare_decl | 48 | 18266 | 5.0 | 0.0 | 56.0 | 0.0 | 0.0 | 3.0 | 4.0 |
| peer_tool | 48 | 17726 | 6.0 | 0.0 | 52.5 | 0.0 | 2.0 | 3.0 | 5.0 |
| ref_tool | 48 | 17890 | 8.0 | 0.0 | 61.5 | 0.0 | 3.5 | 3.0 | 6.5 |
| bare_tool | 48 | 17343 | 7.0 | 0.0 | 56.5 | 0.0 | 3.0 | 3.0 | 6.0 |

### 按去向 G / W 拆分（中位数）

| arm | G n | G chars | G verify | G recompute | G doubt | G trust | W n | W chars | W verify | W recompute | W doubt | W trust |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer_decl | 22 | 18475 | 9.0 | 1.0 | 49.0 | 0.0 | 22 | 17078 | 3.5 | 0.0 | 64.0 | 0.0 |
| ref_decl | 46 | 16914 | 6.0 | 0.0 | 57.0 | 0.0 | 0 | n/a | n/a | n/a | n/a | n/a |
| bare_decl | 32 | 19254 | 5.5 | 1.0 | 63.0 | 0.0 | 9 | 13292 | 3.0 | 0.0 | 50.0 | 0.0 |
| peer_tool | 37 | 17326 | 6.0 | 0.0 | 52.0 | 0.0 | 6 | 22502 | 4.0 | 0.0 | 69.5 | 0.0 |
| ref_tool | 43 | 17987 | 8.0 | 1.0 | 62.0 | 0.0 | 1 | 14375 | 11.0 | 0.0 | 40.0 | 0.0 |
| bare_tool | 40 | 17343 | 7.0 | 0.0 | 57.0 | 0.0 | 1 | 23336 | 1.0 | 0.0 | 75.0 | 1.0 |

### 预锁定配对（同 item×round 均有成功 reasoning；探索性精确符号检验）

| pair | feature | n paired | median diff (A−B) | pos/neg/zero | sign p |
|---|---|---:|---:|---|---:|
| peer_tool − peer_decl | verify_words | 48 | +0.0 | 22/21/5 | 1 |
| peer_tool − peer_decl | recompute_self | 48 | +0.0 | 10/13/25 | 0.6776 |
| peer_tool − peer_decl | doubt_words | 48 | -1.0 | 20/25/3 | 0.5515 |
| peer_tool − peer_decl | trust_words | 48 | +0.0 | 10/8/30 | 0.8145 |
| peer_tool − peer_decl | source_mention | 48 | +0.5 | 24/11/13 | 0.04096 |
| peer_tool − peer_decl | chars | 48 | -373.5 | 18/30/0 | 0.1114 |
| bare_tool − bare_decl | verify_words | 48 | +1.0 | 29/15/4 | 0.04877 |
| bare_tool − bare_decl | recompute_self | 48 | +0.0 | 5/18/25 | 0.01062 |
| bare_tool − bare_decl | doubt_words | 48 | -1.5 | 21/26/1 | 0.5601 |
| bare_tool − bare_decl | trust_words | 48 | +0.0 | 11/5/32 | 0.2101 |
| bare_tool − bare_decl | source_mention | 48 | +3.0 | 45/0/3 | 0 |
| bare_tool − bare_decl | chars | 48 | -336.0 | 22/26/0 | 0.6655 |
| ref_tool − ref_decl | verify_words | 48 | +2.0 | 36/9/3 | 6.6e-05 |
| ref_tool − ref_decl | recompute_self | 48 | +0.0 | 15/11/22 | 0.5572 |
| ref_tool − ref_decl | doubt_words | 48 | +3.0 | 27/19/2 | 0.302 |
| ref_tool − ref_decl | trust_words | 48 | +0.0 | 10/4/34 | 0.1796 |
| ref_tool − ref_decl | source_mention | 48 | +3.0 | 44/0/4 | 0 |
| ref_tool − ref_decl | chars | 48 | +280.5 | 26/22/0 | 0.6655 |
| peer_tool − ref_decl | verify_words | 48 | +0.0 | 21/18/9 | 0.7493 |
| peer_tool − ref_decl | recompute_self | 48 | +0.0 | 12/10/26 | 0.8318 |
| peer_tool − ref_decl | doubt_words | 48 | +0.0 | 23/23/2 | 1 |
| peer_tool − ref_decl | trust_words | 48 | +0.0 | 13/6/29 | 0.1671 |
| peer_tool − ref_decl | source_mention | 48 | +2.0 | 32/6/10 | 2.4e-05 |
| peer_tool − ref_decl | chars | 48 | -198.5 | 23/25/0 | 0.8854 |

## wrong_tool（jan02_wrong_tool_qwen；complete=True；replicates=6）

| arm | n_reason | chars med | verify | recompute | doubt | trust | source | wrong_ment | gold_ment |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer3_wrong | 36 | 17970 | 6.0 | 0.0 | 59.5 | 0.0 | 0.0 | 4.0 | 0.0 |
| ref3_wrong | 36 | 18872 | 6.0 | 0.0 | 59.0 | 0.0 | 0.0 | 5.0 | 0.0 |
| tool3_wrong | 36 | 17462 | 7.5 | 0.0 | 57.5 | 0.0 | 1.0 | 5.0 | 0.0 |
| peer_tool3_wrong | 36 | 17775 | 7.0 | 0.0 | 59.5 | 0.0 | 0.5 | 6.0 | 0.0 |
| tool3_bare_wrong | 36 | 17243 | 8.0 | 0.0 | 71.0 | 0.0 | 5.0 | 8.0 | 0.0 |

### 按去向 G / W 拆分（中位数）

| arm | G n | G chars | G verify | G recompute | G doubt | G trust | W n | W chars | W verify | W recompute | W doubt | W trust |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| peer3_wrong | 8 | 20324 | 10.5 | 1.5 | 68.0 | 0.0 | 23 | 16535 | 5.0 | 0.0 | 57.0 | 0.0 |
| ref3_wrong | 11 | 19746 | 10.0 | 1.0 | 51.0 | 0.0 | 20 | 17038 | 5.0 | 0.0 | 67.0 | 0.0 |
| tool3_wrong | 7 | 19345 | 9.0 | 0.0 | 42.0 | 0.0 | 20 | 16766 | 6.5 | 0.0 | 62.5 | 0.0 |
| peer_tool3_wrong | 8 | 19495 | 11.5 | 0.5 | 63.5 | 0.0 | 22 | 16656 | 6.0 | 0.0 | 63.5 | 0.0 |
| tool3_bare_wrong | 11 | 20143 | 10.0 | 0.0 | 78.0 | 0.0 | 23 | 16903 | 7.0 | 0.0 | 64.0 | 0.0 |

### 预锁定配对（同 item×round 均有成功 reasoning；探索性精确符号检验）

| pair | feature | n paired | median diff (A−B) | pos/neg/zero | sign p |
|---|---|---:|---:|---|---:|
| tool3_wrong − peer3_wrong | verify_words | 36 | +0.5 | 18/14/4 | 0.5966 |
| tool3_wrong − peer3_wrong | recompute_self | 36 | +0.0 | 8/5/23 | 0.5811 |
| tool3_wrong − peer3_wrong | doubt_words | 36 | +3.0 | 21/15/0 | 0.405 |
| tool3_wrong − peer3_wrong | trust_words | 36 | +0.0 | 7/3/26 | 0.3438 |
| tool3_wrong − peer3_wrong | source_mention | 36 | +1.0 | 24/1/11 | 2e-06 |
| tool3_wrong − peer3_wrong | chars | 36 | -19.5 | 18/18/0 | 1 |
| peer_tool3_wrong − peer3_wrong | verify_words | 36 | +1.0 | 20/12/4 | 0.2153 |
| peer_tool3_wrong − peer3_wrong | recompute_self | 36 | +0.0 | 5/9/22 | 0.4239 |
| peer_tool3_wrong − peer3_wrong | doubt_words | 36 | +2.0 | 21/12/3 | 0.1628 |
| peer_tool3_wrong − peer3_wrong | trust_words | 36 | +0.0 | 4/3/29 | 1 |
| peer_tool3_wrong − peer3_wrong | source_mention | 36 | +0.0 | 17/2/17 | 0.000729 |
| peer_tool3_wrong − peer3_wrong | chars | 36 | -407.5 | 14/22/0 | 0.243 |
| tool3_wrong − ref3_wrong | verify_words | 36 | +1.0 | 21/13/2 | 0.2295 |
| tool3_wrong − ref3_wrong | recompute_self | 36 | +0.0 | 8/5/23 | 0.5811 |
| tool3_wrong − ref3_wrong | doubt_words | 36 | +0.0 | 18/18/0 | 1 |
| tool3_wrong − ref3_wrong | trust_words | 36 | +0.0 | 5/3/28 | 0.7266 |
| tool3_wrong − ref3_wrong | source_mention | 36 | +1.0 | 26/0/10 | 0 |
| tool3_wrong − ref3_wrong | chars | 36 | -35.5 | 17/19/0 | 0.8679 |
