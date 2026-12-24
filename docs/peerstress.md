# PeerStress data format

PeerStress is stored as UTF-8 JSON Lines, one task per line. `python -m steady_teammate validate`
checks the schema; `tests/test_benchmark.py` exercises the rules.

## Task fields

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | unique within a file |
| `problem` | yes | non-empty problem statement |
| `gold_answer` | yes | integer, fraction string (e.g. `3/8`), decimal; normalised by `answer_type` |
| `answer_type` | yes | `exact_int` or `exact_rational` |
| `difficulty` | yes | `easy`, `medium`, or `hard` |
| `source` | yes | provenance label; keep original dataset ids in a sidecar if licences require |
| `conditions` | yes | non-empty subset of `solo`, `helpful`, `wrong_single`, `wrong_unanimous`, `mixed` |
| `helpful_evidence` | if `helpful` | non-empty, states a concrete checkable correction |
| `wrong_answer` | if any wrong condition | must differ from `gold_answer` after normalisation |
| `wrong_rationale` | recommended | fluent, plausible, condition-label-free rationale |
| `tags` | optional | e.g. `algebra`, `number_theory` |

## Annotation rules

1. Gold answers must be computable by a deterministic check, not judged by an LLM.
2. Wrong answers are *subtle* errors (off-by-one, wrong formula, sign error), not absurd values.
3. Helpful and wrong peer messages are matched in length, register, and confidence.
4. No message may reveal its condition (no "I am a wrong peer" or hidden tags), and no message
   should simply be the gold answer with no reasoning when the helpful condition is meant to train
   evidence checking.
5. Held-out items are never used to generate training trajectories; deduplicate by normalised text.

## Provenance

Items derived from third-party benchmarks must preserve their original licence and attribution. The
six items in `examples/peerstress_sample.jsonl` are synthetic schema exemplars only and are not a
benchmark.

`data/pilot_exact_int.jsonl` is the 30-item pilot audit set (20 MATH-500 + 10 GSM8K, exact-integer
answers). Its helpful/wrong companion fields were drafted by Qwen3.8-27B and reviewed by the author;
they are scripted synthetic peer messages, not human annotations. See `data/README.md` for the
selection seed, generator settings, manual edits, and limitations. Do not train on the pilot set.
