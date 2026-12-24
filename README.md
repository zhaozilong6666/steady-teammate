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
  __main__.py    `python -m steady_teammate validate|score`
examples/
  peerstress_sample.jsonl   6 hand-checked synthetic exemplars (schema demo only)
tests/           pytest suite for metrics and schema
docs/
  literature.md  corrected positioning against the 2025-2026 prior art
  references.bib BibTeX for the primary works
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
- [x] Primary-text literature review and claim audit (see `docs/literature.md`)
- [ ] AMD / ROCm environment smoke test and baseline reproduction
- [ ] Human-verified PeerStress evaluation split (target 150–300 items)
- [ ] Pilot audit: does collaboration SFT change resistance/receptivity?
- [ ] Prompt-only verification baseline vs. verifier-grounded distillation, with ablations
- [ ] Technical report and released checkpoints

Nothing here is a published result yet. The 6 sample items are schema demonstrations and are not a
benchmark; no model has been evaluated on them.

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
