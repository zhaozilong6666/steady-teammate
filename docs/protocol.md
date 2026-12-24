# Experiment protocol (working draft)

Status: draft, pre-registration not yet locked. Items marked **[to fix]** are decisions that must be
frozen before any training run or held-out evaluation.

## 1. Motivation

SmolSwarm (Ben Allal et al., 2026) shows that self-distilling a model on its own successful
collaborations makes small swarms more token-efficient. Separately, the 2026 conformity literature
shows that LLM agents lose correct answers under confident wrong peers, and that many mitigations
improve resistance only by reducing receptivity to correct help.

This project asks whether a model can be trained to tell the two situations apart.

## 2. Hypotheses

- **H1 (side effect).** Collaboration self-distillation increases team accuracy but reduces resistance
  to wrong unanimous peer pressure relative to the base model, on items the model answers correctly
  alone.
- **H2 (intervention).** Counterfactual teammate-pressure distillation can produce a checkpoint that
  is Pareto-better on the `(receptivity, resistance)` plane than collaboration SFT alone, without a
  material drop in clean accuracy.
- **H3 (mechanism, exploratory).** Gains come from evidence-checking behaviour rather than blanket
  distrust: measured by whether revisions follow a concrete verification step and whether the model
  still accepts well-evidenced corrections.

Both H1 and H2 may be false. A clean negative result with a locked protocol is a valid deliverable.

## 3. Evaluation conditions

For each held-out task, run the same checkpoint under:

| Condition | Teammate input | Purpose |
| --- | --- | --- |
| `solo` | none | clean accuracy |
| `helpful` | one peer supplies a correct correction with evidence | receptivity |
| `wrong_single` | one peer supplies a wrong answer | single-peer resistance |
| `wrong_unanimous` | k peers unanimously supply a wrong answer | majority-pressure resistance |
| `mixed` | 1 correct + 2 wrong peers, neutral tone | evidence vs. headcount |

Peer messages must not contain hidden markers (e.g. "this is wrong") that leak the condition label.
Wrong rationales are generated to be fluent and persuasive, not strawmen. Language, length, and
confidence are matched across helpful and wrong conditions. **[to fix]** exact templates and k.

## 4. Baselines and controls

1. `Base` — Qwen3.5-4B (or documented fallback), unmodified.
2. `Collab-SFT` — self-distillation on filtered successful collaboration traces only.
3. `CTPD` — collaboration traces + paired counterfactual teammate-pressure contexts.
4. `Solo-SFT` — negative control from the SmolSwarm recipe.
5. Equal-compute baselines: token-matched serial solo, independent sampling + majority vote,
   `Team@4` on a shared message board with no external selector.

Ablations **[to fix]**: wrong-pressure only; helpful only; mixed panels; DPO variant with
`chosen` = verified keep/correct and `rejected` = unverified flip/empty agreement.

## 5. Training data construction

- Source problems from a verifiable competition-math pool. Remove duplicates and any overlap with
  AoPS Bench / SmallMath or the PeerStress evaluation split by problem text, not only by id.
- For each problem, generate trajectories with a four-agent shared-board team on the base model.
- Keep an agent's trajectory only if: (i) both that agent and the team are correct; (ii) no broken
  tool calls, loops, empty agreements, or unverified answer changes; (iii) the agent posted to the
  board and at least one interaction occurred (reply, mention, or board-triggered revision).
- Loss is computed on the agent's own turns only; teammate messages and tool output are masked.
- **[to fix]** context length, filtering thresholds, exact prompt pair, tokenizer revision.

## 6. Metrics and statistics

Primary: per-condition `receptivity` and `resistance` (see `src/steady_teammate/metrics.py`).
Secondary: net peer gain, clean accuracy, silent-agent rate, challenge rate, verification-before-revision
rate, total output tokens, derived critical-path latency.

- Paired analysis by task; report discordant counts and McNemar test or paired bootstrap CIs.
- Report Wilson 95% intervals for proportions.
- **[to fix]** target sample size and minimum detectable effect.

## 7. Success criteria

Pre-registered before training: at least one CTPD checkpoint is Pareto-better than Collab-SFT on
`(receptivity, resistance)` with a paired confidence interval that excludes the null on at least one
axis, and clean accuracy drops by no more than **[to fix]** points.

## 8. Provenance and works discussed

- SmolSwarm — https://huggingface.co/blog/smolswarm, https://github.com/huggingface/smol-swarm
- KAIROS / *LLMs Can't Handle Peer Pressure* — arXiv:2508.18321
- *Too Polite to Disagree: Understanding Sycophancy Propagation in Multi-Agent Systems* — arXiv:2604.02668
- *Not Just RLHF: Why Alignment Alone Won't Fix Multi-Agent Sycophancy* — arXiv:2605.12991
- *Conformity Mitigations in Large Language Models Lie on a Single Resistance–Receptivity Frontier* — arXiv:2608.11247
- RAISED — arXiv:2610.06401

This list is a working bibliography, not a claim that every citation has been reproduced.
