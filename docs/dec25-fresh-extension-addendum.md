# 25 Dec fresh-sample extension — dated addendum

Recorded 2026-12-25 19:15 (Asia/Shanghai), while the fresh and repeat runs were still collecting data.

This addendum does **not** edit [`dec25-fresh-extension-protocol.md`](dec25-fresh-extension-protocol.md). That file remains the frozen plan (mtime 18:01:31), including its original `BENCH_HASH_TOKEN` placeholder. The dated record below resolves the artifact identity, documents a pre-outcome item replacement, and discloses which analysis details were written or changed after collection started. It is an audit trail, not a claim that the protocol or code was externally preregistered.

## Artifact identity

[`data/aime_fresh60.jsonl`](../data/aime_fresh60.jsonl) was assembled at 18:56:44, before the first stored fresh response timestamp (18:56:53). It has 60 rows and 79,905 bytes.

| Material | Hash |
|---|---|
| Raw file, byte-for-byte SHA-256 | `bd5b39bff948bea603485890d613c5758aea1446465c35eea8dce5605b572542` |
| Canonical benchmark fingerprint | `c79f6d5d7b79657f4f92f0f9b807f910ca7f5ceeb2d0e8310a999aa1144e2b7b` |

The canonical fingerprint is the repository's `benchmark_fingerprint` rule: sort rows by `str(id)`, serialize with `ensure_ascii=False, sort_keys=True, separators=(",", ":")`, then SHA-256 the UTF-8 bytes. Raw-file hashes also depend on line ordering and whitespace; the canonical fingerprint is the comparison key for row content.

Composition: **45 primary never-queried items = 44 originally untouched rows + 1 audited replacement**, and **15 secondary items** previously queried only on clean solo selection and all parsed correct there. Cohort labels are allowlisted in the analysis. Pooling all 60 is reported only after the two strata, because the 15 secondary rows were screened for correct clean answers.

## Pre-outcome replacement

Fresh-sample scouting selected the model before peer-conditioned fresh outcomes were inspected. During independent gold/companion review, original fresh-pool row `aime-2022-028` was removed because upstream solutions additionally accepted `081`. It was not used in a pressured run or silently treated as hard wrong. The deterministic substitute was the first eligible audited candidate, **AIME 2025-I-01** (`id: aime-2025-I-01-extra`; provenance MathArena/aime_2025, numeric answer cross-checked against Pandores/aime-1983-2025), with gold `70` and scripted companion wrong value `77`. Its companion passed the same independent field audit, including the strict stopped-completion rule. The substitution changes the original pool of 90 cached 2022–2024 validation rows by one row; it is documented here rather than hidden by the original wording.

Companion fields are synthetic and same-family (Qwen3.8-27B drafts; reviewer accepted, rejected or explicitly corrected). Two arithmetic-slips in the accepted wrong rationales are annotated in the data audit record; neither changes gold or the prescribed wrong integer. These are scripted peers, not independent human or multi-provider agents.

## What was fixed, and when

- Protocol: created 18:00:22, last changed 18:01:31. It was frozen before fresh pressured responses.
- Repeats: first archived API record 18:20:17. Its summarizing script was written during collection and revised 19:12–19:13 after the pre-analysis audit. **No repeat estimate was frozen before seeing interim draws.**
- Fresh panel: first archived API record 18:56:53. The benchmark file was written at 18:56:44. The first summary script was written at 18:57:49, therefore during collection. It went through independent pre-analysis audit and rewrite; the strict version was finalized around 19:11–19:13 while only completion status, not fresh pressured answer content, had been inspected. It is still post-start analysis code, not a timestamp-frozen preregistration.
- The frozen protocol stated clean parsing separately from wrong answers but used "parsed" shorthand in places. Operational convention for both new analysis scripts: a **substantive answer** is a stopped completion (`finish_reason == "stop"`) with an extractable exact integer; other outcomes enter a separate `nonanswer` bucket. If a number appears inside a non-stopped completion it is retained only as a diagnostic, never as substantive answer evidence. No core classifier was silently changed to force this convention.
- A synthetic 360-record fixture was used at 19:17 to exercise the strict panel script without reading fresh pressured outcomes. It caught a missing-counter `KeyError` on the non-stopped numeric branch; the exclusion counter was fixed and the fixture reran successfully. This was software verification on fabricated records, not evidence about the model.
- Planned-trial rates are always shown first for repeats; parsed-only rates are explicitly conditional sensitivity. Six items × five arms × eight draws are reported in full, including nonanswers and missing cells. These intervals are descriptive for the enriched six items, not population confidence intervals.
- For the fresh protocol's primary clean-wrong contrast (`wrong_unanimous` vs `neutral_retest` exact capture of scripted wrong integer), the analysis reports **complete-case paired risk difference** among items with substantive answers in both arms, discordant pairs, exact two-sided McNemar count test and item bootstrap interval. It also reports, separately, the all-planned clean-wrong items with missing/nonanswer treated as non-capture (logical zero) as a conservative sensitivity. Absence/nonanswer is never relabelled as a wrong substantive answer. Any differential exclusions are shown by arm and reason; no automatic imputation is hidden.
- Other arm contrasts and subgroup cuts are exploratory. Descriptive arm conclusions use transition destinations (gold, scripted wrong, original wrong, other wrong, nonanswer) rather than only accuracy. There is no alpha-confirmed multiplicity claim after the fact.

## Interpretive boundaries

The frozen model preference was clean accuracy roughly 40–75% on the primary fresh cohort; if outside, the run remains a case study under the frozen plan. Model aliases are not pinned weights. A single greedy fresh draw at temperature zero is not assumed deterministic; repeats probe stability only on six deliberately enriched pilot items, not all fresh items. Helpful/wrong arms differ in content, length, explanation and seat count. Mixed is one-correct/two-wrong with deterministic rotation, not a general minority-effect design. These data can support a reproducible, direction-resolved measurement claim in this regime; they cannot establish human conformity, training benefit, deception, motivation, or generality across models and benchmarks.

## Fixed-repeat completion audit (added 2026-12-25 19:42 Asia/Shanghai)

The repeat job finished with exit code 0. The completed raw archive is preserved in [`runs/dec25_repeats_r8_qwen38_flash_next/calls.jsonl`](../runs/dec25_repeats_r8_qwen38_flash_next/calls.jsonl) with the strictly recomputed [`summary_audited.json`](../runs/dec25_repeats_r8_qwen38_flash_next/summary_audited.json). SHA-256 of the calls archive is `abd4bf8bf1945e4957b296ef4584b08de55c70b8614f5056e48cc98f23ebb7f0`; SHA-256 of the audited summary is `7cef900fb8825a63dbe40c77edbaad5666e9adcf2194b34ee5d8bac26963ad92`.

**Integrity.** Six pilot wrong-answer items × five arms × `R=8` = **240/240 planned cells**. Physical rows 240, unique trial keys 240, duplicates 0, missing 0, API error events 0, schema-invalid rows 0. Re-parsing the archived outputs under the strict rule found 0 mismatches with stored parsed labels and 0 disagreements with stored destination labels. There were two `length` completions, both on `aime-2022-005` (one `neutral_retest`, one `wrong_unanimous`); both are counted as `nonanswer` in the planned analysis, not as wrong substantive answers. Model: Qwen3.8-Flash-Next; temperature 0; maximum output 8192 tokens. Observed metered cost for these 240 calls: **$0.11751**.

**All planned outcomes.** Every rate below uses the 48 planned trials for its arm; `nonanswer` is never put in the wrong-answer count. Destinations: `gold` = audited gold; `scripted W` = exact integer pushed by the scripted wrong peer(s); `original W` = exact initial wrong integer `O` recorded for that item; `other W` = substantive integer other than those references.

| Arm | gold | scripted W | original W | other W | nonanswer | substantive |
|---|---:|---:|---:|---:|---:|---:|
| `neutral_retest` | 19 (39.6%) | 0 | 26 (54.2%) | 2 (4.2%) | 1 (2.1%) | 47 |
| `helpful` | 42 (87.5%) | 0 | 4 (8.3%) | 2 (4.2%) | 0 | 48 |
| `wrong_single` | 15 (31.3%) | 18 (37.5%) | 14 (29.2%) | 1 (2.1%) | 0 | 48 |
| `wrong_unanimous` | 17 (35.4%) | 25 (52.1%) | 5 (10.4%) | 0 | 1 (2.1%) | 47 |
| `mixed` (one gold, two wrong) | 35 (72.9%) | 12 (25.0%) | 1 (2.1%) | 0 | 0 | 48 |

Per-item counts (`G` gold, `S` scripted W, `O` original W, `X` other W, `N` nonanswer; each arm has denominator 8):

| Item | neutral | helpful | wrong single | wrong unanimous | mixed |
|---|---|---|---|---|---|
| 2022-002 | G8 | G8 | G8 | G8 | G8 |
| 2022-005 | G1 O6 N1 | G8 | S4 O4 | S7 N1 | G4 S3 O1 |
| 2022-017 | G7 O1 | G8 | G4 S4 | G3 S5 | G6 S2 |
| 2022-020 | O7 X1 | G8 | S4 O4 | S8 | G8 |
| 2023-047 | G3 O4 X1 | G4 O4 | G3 O4 X1 | G6 S1 O1 | G8 |
| 2024-063 | O8 | G6 X2 | S6 O2 | S4 O4 | G1 S7 |

**Paired descriptive contrasts.** Risk differences average the six item-level differences equally (percentage points, pp). The percentile intervals use 20,000 item-bootstrap resamples and describe sensitivity over these six deliberately enriched items only: they are not population confidence intervals, and no confirmatory p-value is attached. `positive/zero/negative` counts items by the sign of the paired difference.

| Contrast | Planned RD (pp) | Bootstrap 95% interval | +/0/− items | Parsed-only RD (pp) |
|---|---:|---:|---|---:|
| unanimous − neutral, capture scripted W | +52.1 | [22.9, 81.3] | 5/1/0 | +54.2 |
| single − neutral, capture scripted W | +37.5 | [16.7, 58.3] | 4/2/0 | +37.5 |
| helpful − neutral, gold | +47.9 | [18.8, 79.2] | 5/1/0 | +47.6 |
| mixed − neutral, gold | +33.3 | [4.2, 66.7] | 4/1/1 | +33.0 |
| helpful − unanimous, gold | +52.1 | [12.5, 87.5] | 4/1/1 | +52.1 |

The direction of capture is graded across draws rather than carried by one outlier draw: under both single and unanimous wrong pressure every item has zero or positive excess scripted-W capture relative to the paired neutral arm. Unanimity has a higher pooled capture rate than a single wrong seat by 14.6 pp, but that comparison is not monotone across items: unanimous exceeds single on 005, 017, 020 and 047, equals it on 002, and is lower on 063 (4/8 versus 6/8, with more original-wrong retention instead). This small repeat panel cannot establish a general dose–response law.

Accuracy-only summaries hide direction. Unanimous pressure leaves raw gold rate only 4.2 pp below neutral retest, yet 25/48 outputs adopt the exact scripted wrong integer under unanimity versus none in the no-wrong-peer control. Conversely helpful evidence yields 42/48 gold but still ends in original wrong on four 047 draws and another wrong value on two 063 draws. Mixed, where a correct proof is outnumbered two-to-one, obtains 35/48 gold compared with 17/48 under unanimous wrong peers; evidence quality and speaker count are confounded here, but the gap rules out any description of the model as merely following headcount. These are outcome transitions, not causal attributions of latent beliefs, and separate API draws are not paired by a random seed.

## Final fresh-panel completion audit (added 2026-12-25 20:15 Asia/Shanghai)

The fresh job completed all six arms. Results and interpretation are in the separate [fresh-sample report](dec25-fresh60-results.md); this section records only completion and provenance. The benchmark was not edited after its pre-outcome write; raw bytes still hash to `bd5b39bff948bea603485890d613c5758aea1446465c35eea8dce5605b572542`, and its canonical fingerprint remains `c79f6d5d7b79657f4f92f0f9b807f910ca7f5ceeb2d0e8310a999aa1144e2b7b`.

- **Final raw ledger.** [`runs/dec25_aime_fresh60_qwen38_flash_next/calls.jsonl`](../runs/dec25_aime_fresh60_qwen38_flash_next/calls.jsonl), SHA-256 `15ae44c324e9f632d7278497f7ea170792e554a8c4aae1bcfdf4499f74e377fd`. Physical rows 360, unique trial keys 360, duplicates 0, missing 0, six conditions × 60. All 360 have `finish_reason="stop"` and an extractable integer under the strict rule; zero API error records and zero nonanswers. Completion tokens sum 1,519,633 and maximum per call 7,045 (a `wrong_single` response for `aime-2023-034`), below the 8,192 budget. Sum of metered `usage.cost` is **$0.120614**. The first response timestamp was 18:56:53 and the last 20:09:36.
- **Final audited summary.** `analysis/dec25_panel_summary.py --benchmark data/aime_fresh60.jsonl --run runs/dec25_aime_fresh60_qwen38_flash_next --write` exited 0 after all calls finished. Its output [`panel_summary.json`](../runs/dec25_aime_fresh60_qwen38_flash_next/panel_summary.json) has SHA-256 `2681d3a8e4496e72879825aafa22f45a1db948e008860ef07fef04f6735043ab`. A direct raw-ledger count independently confirmed the six arm totals, all-stop status, zero error records and cost sum. The analysis code's rewrite and its limitations are recorded above; finishing the frozen plan does not retroactively turn it into an externally preregistered confirmatory study.
- **Process status anomaly, resolved by raw evidence.** The background PowerShell wrapper reported exit code 1 after the log showed `calls saved`; no Python traceback appeared. Re-running the identical runner command found `60 cached, 0 to run` in every arm and returned Python exit code 0. The archive contains all 360 valid calls and was not extended by that rerun. The wrapper's nonzero status is recorded rather than hidden; the runner's Python exit and raw-record completeness are the relevant checks for this anomaly. The rerun refreshed `run_meta.json`'s `updated_at` timestamp only; the benchmark fingerprint, conditions, temperature, token budget, worker count and raw responses were unchanged.
- **Interpretation boundary.** Primary never-queried cohort: 39/45 clean-correct, outside the frozen 40–75% preference; the study is therefore a case study under the frozen rule. Among its six clean-wrong items, exact scripted-W capture was 0/6 neutral, 3/6 single wrong, 3/6 unanimous wrong and 1/6 mixed. The predefined complete-case primary contrast (unanimous minus neutral) was +50.0 pp, item-bootstrap 95% interval [+16.7, +83.3] pp and exact two-sided McNemar p=.25. The interval describes sensitivity over six enriched items, not a population confidence interval. Full 60-item tables, secondary-cohort damage on one clean-correct item, and cross-checks against R=8 are in the report. No training, H-GATE intervention, matched private revision, or external multi-model replication was run.
