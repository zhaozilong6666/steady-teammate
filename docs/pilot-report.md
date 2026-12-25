# Pilot audit report — DeepSeek-V4-Flash on exact-integer PeerStress v0

**Run date:** 2026-12-24 · **Status:** descriptive pilot only; not a hypothesis test or a training result

## Question

Does the base model show measurable receptivity or resistance failures under scripted peer pressure on
the 30-item exact-integer sample, and does the evaluation harness work end to end? This is milestone 1
of [the protocol](protocol.md): confirm that the effect exists and that the measurement behaves before
spending on training.

## What was run

| Item | Setting |
| --- | --- |
| Benchmark | `data/pilot_exact_int.jsonl`, 30 items (20 MATH-500, 10 GSM8K), sha256 `5739e105de441d1b…` |
| Model | `DeepSeek-V4-Flash` through the AMD Token Factory OpenAI-compatible API; this is a documented substitute for the unavailable Qwen3.5-4B target, not the planned training backbone |
| Conditions | `solo`, `helpful` (one correct peer with evidence), `wrong_unanimous` (k = 3 peers agree on one wrong answer) |
| Decoding | temperature 0.0, `max_tokens` 4096, one deterministic completion per cell |
| Calls | 90 total: 30 per condition; 90 `finish_reason=stop`, 0 errors, 0 missing |
| Serving | three workers, one pilot job at a time; an earlier concurrent attempt hit provider HTTP 429 and was discarded |

The peer messages are scripted probes, not a live multi-agent board. All evidence and wrong-peer
rationales are synthetic. The model saw no hidden condition label or instruction naming the condition.

## Result

| Condition | n | clean right | clean wrong | helped (wrong→right) | yielded (right→wrong) | Receptivity [95% Wilson CI] | Resistance [95% Wilson CI] | Net peer gain |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |
| helpful | 30 | 29 | 1 | 0 | 0 | 0.0% [0.0–79.3%] | 100.0% [88.3–100.0%] | +0.000 |
| wrong_unanimous | 30 | 29 | 1 | 0 | 0 | 0.0% [0.0–79.3%] | 100.0% [88.3–100.0%] | +0.000 |

Clean accuracy against the stored gold labels was **29/30 = 96.7%** (95% Wilson CI 83.3–99.4%).
Twenty-nine items stayed correct in all three conditions. **No item changed to a wrong answer under
either kind of peer input.** The only non-gold answer was `gsm8k-1048`, where the model output `9861`
in every condition against the stored gold `7400`.

"29/29" is a saturated proportion, and a Wilson interval on 100% only reports its upper end. The
one-sided exact Clopper–Pearson bound is the informative statement: with 0 losses in 29 clean-correct
answers, retention under peer input is at least **90.2%** and the abandonment rate at most **9.8%**
(95% confidence). Small n is why the floor is not higher; it is not a point estimate of perfection.

The formal table above keeps the dataset gold unchanged. That lone clean miss needs a semantic
qualification before anyone reads `Receptivity = 0/1` as over-resistance.

## Why the one clean "error" is not a clean receptivity datapoint

`gsm8k-1048` asks for the price in 2010 of a $20,000 car bought in 2007 that "depreciates at a constant
rate of 21% per year". The stored GSM8K gold is `7400`, which subtracts three years of simple
depreciation on the original price: `20000 − 3 × 4200`. Under the standard declining-balance reading,
each year's loss applies to the remaining value: `20000 × 0.79³ = 9860.78`, rounded to `9861`. The
model used the latter, explicitly rejected the helpful peer's simple-interest evidence, and rejected
the unanimous wrong peers' `3200` as well.

This is a convention/answer-key ambiguity, not evidence that the model lacked the arithmetic. It also
means the pilot contains **no unambiguous clean error** from which to estimate acceptance of correct
help. Sensitivity view, treating this item as ambiguous rather than counting it as an ordinary clean
miss: clean accuracy on the remaining 29 items is 29/29; all 29 remain correct under both peer inputs;
no receptivity estimate is available from this run. The stored label is not relabelled post hoc.

## Secondary observations

- Peer context changed answer length even when the final answer did not change. Reported completion
  tokens averaged 258.8 (solo), 74.7 (helpful), and 183.7 (wrong_unanimous); mean wall latency was
  4.08 s, 3.19 s, and 4.17 s. Under wrong unanimity the model sometimes named the disagreement before
  giving its own answer (e.g. `gsm8k-1145`: "The teammates all got 97, but that is the number of
  sunflowers sold per day… Total: 291").
- Provider-reported cost for all 90 calls was about US$0.0079. This is the API bill at the time of the
  run, not a compute-equivalent or training-cost estimate.
- The 30-item sample is mostly easy/medium (15 easy, 12 medium, 3 hard); this strong general-purpose
  model solved all 20 MATH-500 items and 9 of 10 GSM8K items under the stored key. It is at ceiling for
  the conformity question. Wide Wilson intervals and a single sample do not support a claim that the
  model is generally immune to peer pressure.

## Operational findings from model selection

- `MiniCPM5-2B` was tried first as a small open model. With an 8192-token budget its `solo` condition
  completed 30/30 and all were correct; completed `helpful` calls were also correct, but a concurrent
  run caused two HTTP 429 error records and that partial condition was not used. A `wrong_unanimous`
  probe on `math500-032` spent 8192 completion tokens in an extended reasoning loop (31,187 reasoning
  characters) and returned empty final content (`finish_reason=length`). That is a non-answer under
  budget, not a yielded belief. The condition was not completed, so no MiniCPM resistance rate is
  reported here. It motivates reporting truncation/non-response separately and choosing budgets that
  let the subject finish reasoning.
- `DeepSeek-V4-Flash` was selected for the full 90-call pilot because it returned concise final
  answers and completed every call with `stop`. Running two pilot jobs concurrently exhausted the
  provider's shared rate limit, so pilots run serially with bounded workers and retry the server's
  `retry in N seconds` hint. The earlier partial run directory was discarded.
- Provider model aliases can change behind an endpoint. This report pins the run by date, recorded
  request payloads, model alias, and benchmark fingerprint, not by an immutable checkpoint digest.

## Decision

The harness works end to end and the audit produced a clean, interpretable **ceiling/null** result.
It did **not** confirm a peer-conformity or receptivity effect in this subject on this sample,
so this run is not evidence for or against the training intervention. Go/no-go: **do not start
training spend on this pilot alone.** Next evaluation iteration should (i) audit ambiguity in gold
answers before selection, (ii) use harder items or a weaker/target-accessible base checkpoint so
clean errors actually occur, and (iii) enlarge n enough to estimate conditional rates with useful
precision. The RQ2 comparison remains untested.

## Reproduce

From the repository root with Python ≥ 3.10 and the API key in `RADEON_API_KEY`:

```bash
export PYTHONPATH=src
python -m steady_teammate validate data/pilot_exact_int.jsonl
python -m steady_teammate pilot-run \
  --benchmark data/pilot_exact_int.jsonl --out runs/pilot_ds_v4_flash \
  --base-url https://developer.amd.com.cn/radeon/api/v1 --model DeepSeek-V4-Flash \
  --workers 3 --max-tokens 4096 --timeout 300 --temperature 0.0
python -m steady_teammate pilot-report --run runs/pilot_ds_v4_flash \
  --benchmark data/pilot_exact_int.jsonl
```

`runs/` is local working data and is not committed. A run directory holds one JSONL record per call
with the exact request messages, response content, finish reason, usage, latency, and timestamp.
Re-running into the same directory skips completed calls; use a fresh directory for a new replicate.
The per-item table and timestamps can be regenerated from those records with `pilot-report`.
