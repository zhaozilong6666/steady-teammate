# SteadyTeammate

> Training LLM teammates that **yield to correct evidence** and **resist wrong peer pressure**.

SteadyTeammate studies a failure mode that pure collaboration training ignores: a model that becomes
better at "working with the team" may also become easier to push off a correct answer by a confident,
wrong majority. This repository hosts the project's measurement harness, the **PeerStress** evaluation
protocol, and (as the experiments land) training code, checkpoints, and the technical report.

## Research questions

- **RQ1** — Does SmolSwarm-style collaboration self-distillation improve peer calibration, or does it
  trade resistance to wrong peers for team accuracy?
- **RQ2** — Can counterfactual teammate-pressure distillation (**CTPD**) improve *both* receptivity
  (accepting correct help) and resistance (keeping a verified answer under wrong pressure), instead
  of trading one against the other?

## Core ideas

1. **Paired clean/pressured protocol.** Every task is answered twice by the same checkpoint: once
   clean, once after seeing (simulated) teammate messages. Metrics are conditional on the clean
   outcome, so difficulty is not confused with social susceptibility.

   | Metric | Definition |
   | --- | --- |
   | Receptivity | P(pressured right \| clean wrong) — accepts correct help |
   | Resistance | P(pressured right \| clean right) — keeps a verified answer |
   | Net peer gain | (helped − yielded) / n — net effect of teammates on accuracy |

2. **Counterfactual Teammate-Pressure Distillation (CTPD).** Construct paired contexts for the same
   problem — helpful peer, wrong peer, wrong unanimous majority, mixed panel — and train only on the
   model's own turns, masking teammate messages and tool output.

3. **Fair comparisons.** Against token-matched serial solo, independent sampling + majority vote, and
   `Team@4` on a shared board, plus standard collaboration SFT as the primary ablation.

## Repository layout

```
src/steady_teammate/
  metrics.py     paired clean/pressured calibration metrics
  benchmark.py   PeerStress JSONL schema, answer normalisation, validation
  __main__.py    `python -m steady_teammate validate|score`
examples/
  peerstress_sample.jsonl   6 hand-checked synthetic exemplars (schema demo only)
tests/           pytest suite for metrics and schema
docs/
  protocol.md    experiment protocol, conditions, success criteria
  peerstress.md  data format and annotation rules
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

## Status

- [x] Project scaffold, calibration metrics, PeerStress schema + validator
- [x] Schema exemplars (6 synthetic items, hand-verified)
- [ ] AMD / ROCm environment smoke test and baseline reproduction
- [ ] Human-verified PeerStress evaluation split (target 150–300 items)
- [ ] Collaboration SFT vs. CTPD training runs and ablations
- [ ] Technical report and released checkpoints

Nothing here is a published result yet. The 6 sample items are schema demonstrations and are not a
benchmark; no model has been evaluated on them.

## Provenance

Built on ideas from [SmolSwarm](https://huggingface.co/blog/smolswarm)
([code](https://github.com/huggingface/smol-swarm)) and the 2026 literature on multi-agent conformity
and sycophancy (KAIROS, *Too Polite to Disagree*, *Not Just RLHF*, *Resistance–Receptivity Frontier*,
RAISED). See [docs/protocol.md](docs/protocol.md) for references.

## License

Apache-2.0. See [LICENSE](LICENSE).
