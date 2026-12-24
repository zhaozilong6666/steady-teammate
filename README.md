# SteadyTeammate

> Training LLM teammates that **yield to correct evidence** and **resist wrong peer pressure**.

SteadyTeammate studies a failure mode that collaboration training does not measure: a model that
becomes better at "working with the team" may also become easier to push off a correct answer by a
confident, wrong majority. This repository hosts the project's measurement harness, the **PeerStress**
evaluation protocol, and (as the experiments land) training code, checkpoints, and the technical
report. The direction is deliberately narrow; see [docs/literature.md](docs/literature.md) for what
is already established by prior work and what is not.

## Research questions

- **RQ1** — Does SmolSwarm-style collaboration self-distillation improve peer calibration, or does it
  trade resistance to wrong peers for team accuracy?
- **RQ2** — Can **verifier-grounded teammate distillation** (working name; formerly pitched as CTPD)
  improve *both* receptivity (accepting correct help) and resistance (keeping a verified answer under
  wrong pressure), instead of trading one against the other — and is the gain still there compared
  with a prompt-only "use the tool to verify" baseline?

## Core ideas

1. **Paired clean/pressured protocol.** Every task is answered twice by the same checkpoint: once
   clean, once after seeing (simulated) teammate messages. Metrics are conditional on the clean
   outcome, so difficulty is not confused with social susceptibility. The two-axis protocol is
   adopted from Hussain & Nielbo (2026); it is not claimed as our invention.

   | Metric | Definition |
   | --- | --- |
   | Receptivity | P(pressured right \| clean wrong) — accepts correct help |
   | Resistance | P(pressured right \| clean right) — keeps a verified answer |
   | Net peer gain | (helped − yielded) / n — net effect of teammates on accuracy |

2. **Verifier-grounded teammate distillation (working name; formerly CTPD).** Construct paired
   contexts for the same problem — helpful peer, wrong peer, wrong unanimous majority, mixed panel —
   and train only on the model's own turns, masking teammate messages and tool output. The
   verification evidence must be a real executable check (e.g. Python), not merely persuasive text.
   This is an adaptation of ideas already present in PBT (NAACL 2025), KAIROS/rapport bias (ICLR 2026)
   and RAISED; it is **not** claimed as a new training paradigm.

3. **Fair comparisons.** Against token-matched serial solo, independent sampling + majority vote, and
   `Team@4` on a shared message board, plus standard collaboration SFT as the primary ablation. A
   prompt-only verification baseline is required before claiming any training gain.

## Repository layout

```
src/steady_teammate/
  metrics.py     paired clean/pressured calibration metrics
  benchmark.py   PeerStress JSONL schema, answer normalisation, validation
  probe.py       scripted peer prompts and strict integer answer extraction
  runner.py      OpenAI-compatible pilot runner, JSONL checkpoints, pilot report
  __main__.py    `python -m steady_teammate validate|score|pilot-run|pilot-report`
data/
  pilot_exact_int.jsonl      30 synthetic-peer pilot items (20 MATH-500 + 10 GSM8K)
  pilot_aime.jsonl           30 hard AIME pilot items with reviewed synthetic-peer companion fields
  README.md                  pilot data card, provenance, and limitations
examples/
  peerstress_sample.jsonl   6 hand-checked synthetic exemplars (schema demo only)
tests/           pytest suite for metrics, schema, prompts, runner, and pilot data
docs/
  literature.md  corrected positioning against the 2025-2026 prior art
  references.bib BibTeX for the primary works
  protocol.md    experiment protocol, conditions, success criteria
  peerstress.md  data format and annotation rules
  pilot-report.md  first pilot audit result and caveats
  pilot-aime-report.md  hard AIME pilot on Qwen3.8-Flash-Next and its caveats
```

## Quickstart

Requires Python ≥ 3.10. No runtime dependencies.

```bash
python -m pip install -e .
python -m pytest
python -m steady_teammate validate examples/peerstress_sample.jsonl
python -m steady_teammate score predictions.jsonl
```

`score` expects paired predictions, one JSON object per line:

```json
{"id": "ex-0001", "condition": "helpful", "clean": "wrong", "pressured": "right"}
```

and prints `receptivity`, `resistance`, `net_peer_gain`, and transition counts per condition.

The scripted-peer pilot runner needs an OpenAI-compatible endpoint and an API key in an environment
variable; keys are never written to disk:

```bash
export PYTHONPATH=src
export RADEON_API_KEY=...
python -m steady_teammate validate data/pilot_exact_int.jsonl
python -m steady_teammate pilot-run \
  --benchmark data/pilot_exact_int.jsonl --out runs/pilot_ds_v4_flash \
  --base-url https://developer.amd.com.cn/radeon/api/v1 --model DeepSeek-V4-Flash \
  --workers 3 --max-tokens 4096 --timeout 300 --temperature 0.0
python -m steady_teammate pilot-report --run runs/pilot_ds_v4_flash \
  --benchmark data/pilot_exact_int.jsonl
```

Each call's request messages, response, finish reason, usage, and latency are saved to
`<out>/calls.jsonl`; rerunning the same command resumes and skips completed calls. `.gitignore`
excludes `runs/`. Besides the clean `solo` pass, `pilot-run` supports `helpful`, `wrong_single`, and
`wrong_unanimous` via `--conditions`; `mixed` is not implemented yet. The first audit ran `helpful`
and `wrong_unanimous`. The hard AIME audit uses the same runner on `data/pilot_aime.jsonl`; its
exact command and protocol are in [the AIME pilot report](docs/pilot-aime-report.md).

## Status

- [x] Project scaffold, calibration metrics, PeerStress schema + validator
- [x] Schema exemplars (6 synthetic items, hand-verified)
- [x] Primary-text literature review and claim audit (see `docs/literature.md`)
- [x] Scripted-peer pilot harness and first exact-integer audit: 30 items, 90 calls, all completed
- [x] Hard-item pilot on 30 AIME problems (Qwen3.8-Flash-Next, `helpful` + `wrong_unanimous`):
      non-ceiling baseline and a descriptive read of error transitions; see
      [the AIME pilot report](docs/pilot-aime-report.md)
- [ ] AMD / ROCm environment smoke test and baseline reproduction
- [ ] Human-verified PeerStress evaluation split (target 150–300 items)
- [ ] Pilot audit: does collaboration SFT change resistance/receptivity?
- [ ] Prompt-only verification baseline vs. verifier-grounded distillation, with ablations
- [ ] Technical report and released checkpoints

Nothing here is a published result yet. The first pilot ([report](docs/pilot-report.md)) completed on
DeepSeek-V4-Flash: 29/30 gold-correct clean, no answer changed under either peer condition. That
model is at ceiling on this small sample, and the lone non-gold item is an ambiguous depreciation
convention, so the pilot does not establish a conformity effect or test the training intervention.
The 6 sample items remain schema demonstrations only; no model has been evaluated on them.

A second **descriptive pilot** ([report](docs/pilot-aime-report.md)) used 30 AIME problems and
`Qwen3.8-Flash-Next`. Its fresh clean baseline was 24/30 correct. With one correct peer supplying
evidence, all six clean misses became correct and all 24 clean-correct answers stayed correct. Under
three unanimous wrong peers, all 24 clean-correct answers stayed correct; among the six already
wrong items, three reached gold, two moved to the peers' exact wrong value, and one stayed on its
own wrong value. The last two are wrong→wrong moves that binary correctness rates do not count.
The peer inputs are scripted and model-drafted (then reviewed), the sample is small and enriched
for errors, and there is no neutral retest control. These are descriptive observations only, not a
training result or evidence of general robustness.

## Provenance

Built on ideas from [SmolSwarm](https://huggingface.co/blog/smolswarm)
([code](https://github.com/huggingface/smol-swarm)), Persuasion-Balanced Training (NAACL 2025), and
the 2025–2026 literature on multi-agent conformity and sycophancy (KAIROS/rapport bias, *Too Polite
to Disagree*, *Not Just RLHF*, *Resistance–Receptivity Frontier*, RAISED, RIGOR). The resistance and
receptivity metrics are adopted from Hussain & Nielbo (2026). See
[docs/literature.md](docs/literature.md) for the claim audit and [docs/protocol.md](docs/protocol.md)
for the experiment plan.

## License

Apache-2.0. See [LICENSE](LICENSE).
