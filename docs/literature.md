# Literature review and corrected positioning

**Snapshot date:** 2026-12-24. **Author of this note:** project maintainer (single reviewer, not a
systematic review). **Status:** working document; revise before any submission or public claim.

This note records what the primary literature already establishes, which parts of the original
SteadyTeammate pitch are no longer novel, and the narrower hypothesis that can survive scrutiny.

---

## 0. Two-sentence verdict

1. **"Train a model to balance resisting wrong persuasion and accepting correct persuasion" is not a
   new idea.** Persuasion-Balanced Training (PBT, NAACL 2025) already does balanced preference
   training over counterfactual multi-agent dialogue trees, and KAIROS/rapport-bias work (ICLR 2026)
   already fine-tunes on full social context with SFT and GRPO.
2. **The remaining defensible gap is narrower:** no retrieved work tests whether *executable
   verification evidence inside a self-distilled, tool-using math swarm* can raise both resistance
   and receptivity on tasks where the model's unaided derivation is unreliable — nor whether
   SmolSwarm-style collaboration SFT has a measurable conformity side effect. Treat this as a
   hypothesis to test, not an established novelty claim.

---

## 1. Search and evidence log

Primary full texts were fetched on 2026-12-24 and read locally (not committed): arXiv HTML for
`2410.14596v2`, `2508.18321`, `2604.02668v2`, `2605.12991v3`, `2608.11247v1`, `2604.00722`,
`2601.21742v1`, `2610.06401v2`; and the ICLR 2026 camera-ready PDF of *Measuring and Mitigating
Rapport Bias of Large Language Models under Multi-Agent Social Interactions*.

Also inspected: SmolSwarm blog, GitHub README and configs, model card (including the Limitations
section), dataset card for `HuggingFaceSwarms/FineSwarms-Math`, and one live dataset row via the
Hugging Face datasets server. The arXiv/Semantic Scholar APIs were rate-limited on this date, so
metadata not present in the primary documents was not asserted.

This is a targeted scoping review, not an exhaustive systematic review: one reviewer, limited query
set, English-language, and several 2026 items are preprints whose peer-review status is stated below.
**Do not claim "first" or "no one has done this" from this note alone.**

---

## 2. What each work actually does

### 2.1 SmolSwarm — the base recipe (Hugging Face, Dec 2026)

- **Sources:** [blog](https://huggingface.co/blog/smolswarm), [code](https://github.com/huggingface/smol-swarm),
  [model card](https://huggingface.co/HuggingFaceSwarms/SmolSwarm-9B),
  [dataset card](https://huggingface.co/datasets/HuggingFaceSwarms/FineSwarms-Math).
- **Setting:** four copies of Qwen3.5-9B on competition math, each in its own sandbox with a Python
  interpreter and a shared message board. No hierarchy or fixed division of labour.
- **Data:** 4,703 AoPS problems from `nvidia/Nemotron-SFT-Math-v4` after deduplication/filtering;
  18,098 final agent transcripts; 4,119 kept in FineSwarms-Math (1,953 problems, 102.4M tokens,
  52.6M supervised assistant tokens). Loss only on the agent's own turns; teammate posts and tool
  output masked.
- **Training:** full-parameter SFT on Qwen3.5-9B, 3 epochs, lr 1e-5, effective batch 32, context
  131,072, thinking disabled; ~13 B300-hours.
- **Results (model card):** AoPS-400 Team@4 76.0 vs 67.7 for Qwen3.5-9B base; Solo 58.0 vs 50.5;
  token-matched serial solo 65.0 vs 65.5 (i.e. the trained model is not a better solo reasoner under
  a large budget). SmallMath-600 Team@4 85.2 vs 80.5 (unseen benchmark).
- **Stated limitations (verbatim, model card):** "we have not measured how often they agree without
  checking." Also: math only; tuned for a specific message-board harness; general ability not
  evaluated; thinking mode disabled.
- **Dataset observations:** the dataset card says the strict collaboration gate is an ablation, not
  part of the released dataset. A sample `metadata` object contains `collab` fields such as `posts`,
  `resp`, `recip`, `switched`, `wrong_to_right`, `minority_right`. This is useful raw material for a
  conformity audit, but the dataset contains successful collaboration transcripts, not wrong-peer
  pressure probes.

**Implication for us:** a faithful SmolSwarm reproduction is valuable infrastructure, not a novel
contribution by itself. The open questions are what its SFT does to peer calibration, and whether
verifier-grounded training changes that.

### 2.2 PBT — the closest prior art (NAACL 2025)

- **Citation:** Elias Stengel-Eskin, Peter Hase, Mohit Bansal. *Teaching Models to Balance Resisting
  and Accepting Persuasion.* NAACL 2025; arXiv:2410.14596v2 (10 Feb 2025).
- **Setting:** TriviaQA; two LLM agents (Mistral-7B-v0.2-Instruct and Llama-3.1-8B) debate over up to
  four turns; roles are prompted as persuader and acceptant/resistant persuadee.
- **Data:** a multi-agent **recursive dialogue tree**. Sibling responses are compared
  counterfactually; a node is scored by its own correctness plus the summed scores of all
  descendants. Preference pairs prefer answers that are correct or lead to more correct downstream
  answers. Pair construction is filtered so the two responses actually disagree, yielding both
  resist-negative and accept-positive examples; resist pairs are downsampled for balance.
- **Training:** LoRA rank 16, alpha 32, dropout 0.05; 240 steps SFT warm-up, then DPO for 5 epochs
  (2 for 70B); model selection on balanced dev performance; test always balanced. Three seeds.
- **Headline results:** on balanced persuasion data, Llama-3.1-8B overall accuracy rises 43.17 →
  60.97 (PBT); `+→−` 27.11 → 61.73 and `−→+` 59.23 → 60.21. Llama-3.1-70B overall 58.01 → 74.56.
  In two-agent debate (70B strong + 8B weak), average team accuracy rises 71.7 → 74.2 and order
  dependence largely disappears. Resist-only and accept-only over-correct and hurt the other side.
- **Limitations acknowledged:** closed-form QA only, English, belief-language caveat; we additionally
  note: no tool use, no executable verification, no shared message board; multiple seeds show high
  variance on some metrics (e.g. resist-only).

**Implication for us:** "balanced resistance/acceptance training", "counterfactual dialogue data",
"preference optimization" and "better teammates" are all already published. Our pitch must cite PBT
as direct prior art and position any new work relative to it. Calling the same pipeline "CTPD" would
be a rename, not a contribution.

### 2.3 KAIROS / rapport bias — training on full social context (ICLR 2026 and arXiv:2508.18321)

- **ICLR 2026 citation:** Maojia Song, Tej Deep Pala, Ruiwen Zhou, Weisheng Jin, Amir Zadeh, Chuan Li,
  Dorien Herremans, Soujanya Poria. *Measuring and Mitigating Rapport Bias of Large Language Models
  under Multi-Agent Social Interactions.* ICLR 2026; KAIROS benchmark.
- **Earlier record:** arXiv:2508.18321, *LLMs Can't Handle Peer Pressure: Crumbling under Multi-Agent
  Social Interactions* — the KAIROS paper.
- **Setting:** quiz-style multiple-choice collaboration with peer agents whose historical rapport and
  current-round behaviour are controlled; the ICLR version reports SFT and GRPO experiments.
- **SFT:** each training instance is the full social context (question, peer responses, interaction
  history, model's previous responses, correct answer), with **templated gold responses derived from
  ground truth**; one epoch. Results are generally bad: e.g. Qwen2.5-7B KAIROS accuracy 52.3 → 44.0
  after SFT; Qwen2.5-14B 58.4 → 48.8. The paper's discussion says passive imitation is insufficient.
- **GRPO:** compares multi-agent (MAS) vs non-MAS context, normal vs debating system prompts,
  outcome vs debating rewards, and low-confidence/low-correctness filtering. Normal System + Outcome
  Reward (NS-OR) is the best accuracy–robustness compromise. MAS context helps larger models preserve
  robustness (~4% average gain) while small 3B models show a drop (~4%); the abstract claims only
  carefully configured GRPO yields consistent robustness and performance gains for small models.
  Filtering by low confidence or low correctness worsens robustness.
- **Other findings:** across eleven models, agents lose more correct answers than they fix wrong ones;
  models are vulnerable to confident peers; GRPO can improve accuracy while reducing robustness to
  social influence depending on setup.

**Implication for us:** "train on full social context" and "GRPO for peer robustness" are already
done. The difference we can test is task and evidence structure: KAIROS uses multiple choice and
past-peer reliability; SmolSwarm uses competition math, executable Python checks, and a shared board
where a teammate's claim can be independently verified. Their SFT used templated gold responses, not
self-generated successful swarm trajectories; whether self-distillation from verified collaborations
changes calibration is still open.

### 2.4 Resistance–Receptivity Frontier (arXiv:2608.11247v1, 3 Aug 2026)

- **Citation:** Zafar Hussain, Kristoffer Nielbo (Aarhus University). *Conformity Mitigations in Large
  Language Models Lie on a Single Resistance–Receptivity Frontier.* Preprint.
- **Scale:** 23 open-weight instruction-tuned models (14B–70B total params), 19 conditions, three
  datasets (MMLU 14,042; GPQA-Main 427; SimpleQA 4,326); >1M graded responses.
- **Metrics:** baseline solo pass defines each model's *resist pool* (solo-correct questions) and
  *adopt pool* (solo-wrong questions). Resistance = share of resist-pool answers kept under unanimous
  wrong peers; Receptivity = share of adopt-pool answers switched to correct under unanimous correct
  peers. This is the same conditional logic implemented in `src/steady_teammate/metrics.py`.
- **Mitigations tested:** six single-pass inference-time methods: Devil's Advocate, Question
  Distillation, Empowered Persona, Reflection, their own Anchored Reconsideration, and no
  intervention. All five prompt interventions plus the baseline lie on a downward-sloping
  Resistance–Receptivity frontier (mean R² 0.80–0.90 across datasets/models): gaining Resistance
  costs Receptivity.
- **Exception:** Reasoning-first (derive before committing, 2,048-token budget) raises both on MMLU
  subjects where the model can reliably derive answers (+7.2 Resistance, +9.6 Receptivity), but trades
  like the rest on GPQA and SimpleQA where its derivations are unreliable.
- **Explicit open prediction (verbatim):** "Retrieval or a tool call is the stronger form of the same
  idea, since the check it returns does not depend on the model completing the derivation itself,
  and it should clear the frontier on tasks where reasoning does not. We have not tested that
  prediction, and it is the natural next step."
- **Limitations stated:** scripted peers, one prompt template per condition, single-pass (no
  multi-round debate), no training/fine-tuning tested ("no model weights were fine-tuned, modified,
  or redistributed"), instruction-tuned only, temperature 0; derivable/recall split assigned at
  subject level and after pattern was visible.

**Implication for us:** the metrics are not ours; cite this paper as the source of the two-axis
framing. Do not present a reproduction of the frontier as novel. The paper hands us a concrete,
unclaimed prediction (tool/retrieval verification) and explicitly leaves training out of scope.

### 2.5 Not Just RLHF (arXiv:2605.12991v3, 8 Aug 2026)

- **Citation:** Adarsh Kumarappan, Ananya Mujoo. *Not Just RLHF: Why Alignment Alone Won't Fix
  Multi-Agent Sycophancy.* Preprint (ICML 2026 listing).
- **Findings:** pretrained base models across Llama, Mistral, Gemma, Qwen show the same
  correct-to-incorrect substitution as Instruct variants (base yielded at least as high in 10 of 12
  family × condition cells). Activation patching localizes corruption to a mid-layer window (L14–L18
  on Llama-3.1-8B); patching above restores 96% of the clean-to-pressured P(correct) gap. Pressure
  suppresses clean-reasoning features rather than activating a new sycophancy circuit. A single
  correctly arguing dissenter reduces yield by 54–73 pp across framings; prompt-level defenses fail
  on out-of-design variants.
- **Implication for us:** the vulnerability is not merely a post-training artifact, so a purely
  "be more stubborn" SFT is suspect. It supports testing evidence-based verification rather than
  generic anti-conformity instructions, and motivates measuring whether a trained model actually
  performs a check before changing an answer. This paper studies mechanisms/pipeline-level structured
  dissent, not weight-level verifier-grounded self-distillation.

### 2.6 RIGOR (NeurIPS 2026)

- **Citation:** Fengyuan Ran et al. *RIGOR: Risk-Gated Topology Adaptation for Robust LLM
  Multi-Agent Reasoning.* NeurIPS 2026 poster.
- **Evidence level:** NeurIPS listing and secondary technical summary retrieved; full paper PDF was
  not retrieved. Do not rely on its exact numbers in our claims.
- **What it does:** runtime risk estimation and topology editing — soft quarantine of risky agents
  and masking of unreliable edges, with tail-risk (CVaR) training of a graph editor, to resist
  misleading messages from compromised agents.
- **Difference:** system/topology-level robustness, not changing the teammate model's own calibrated
  weights; requires a separate risk/gate mechanism. It is adjacent, not a prior implementation of
  our idea.

### 2.7 Epistemic Context Learning (arXiv:2601.21742v1, 29 Jan 2026)

- **Citation:** Ruiwen Zhou et al. *Epistemic Context Learning: Building Trust the Right Way in
  LLM-Based Multi-Agent Systems.*
- **What it does:** formalizes history-aware reference: peers' past interactions are given as input
  so the agent can estimate peer reliability and learn from trustworthy peers when uncertain. Builds
  explicit peer profiles and optimizes with RL using auxiliary rewards; reports Qwen3-4B beating an
  8× larger history-agnostic baseline by identifying reliable peers.
- **Overlap:** "train a small model to calibrate trust in peers" is already explored.
- **Difference:** relies on interaction history / stable peer identities; our setting is single-shot
  unknown peers where trust must come from executable verification of the current claim. If we later
  add repeated peers, we must cite and compare against ECL.

### 2.8 Too Polite to Disagree (arXiv:2604.02668v2; ACL SIGDIAL 2026)

- **Citation:** Vira Kasprova et al. *Too Polite to Disagree: Understanding Sycophancy Propagation in
  Multi-Agent Systems.*
- **What it does:** six LLMs discuss user-asserted claims over rounds; providers give peer sycophancy
  rankings as credibility signals; absolute +10.5 percentage points final discussion accuracy and
  reduced error cascades.
- **Difference:** inference-time credibility priors, not weight training; multi-party discussion not
  verifiable math swarms. Relevant as a baseline/related insight: reliability signals can help.

### 2.9 RAISED (arXiv:2610.06401v2, 7 Oct 2026)

- **Citation:** Mohamed Dhouib et al. *RAISED: Self-Distillation for Robustness to Prompt Injection
  in LLM Agents.*
- **What it does:** model self-generates tool-use scenarios; a student is trained to match its own
  clean-context teacher behavior on clean and injected variants of the same trajectory; reduces
  indirect prompt-injection attack success while preserving utility.
- **Difference:** threat model is adversarial *instructions in tool outputs*, not peer persuasion.
  But it shows self-distillation for agent robustness is an active, named idea, so we must not
  present "self-distillation for robustness" as new. It also warns that robustness training can
  induce output-distribution drift and utility loss — we must measure clean accuracy and over-
  resistance.

### 2.10 Adjacent: LangMARL (arXiv:2604.00722, EMNLP 2026)

Semantic credit assignment for natural-language multi-agent RL (agent-level language credit,
replayed-trajectory causal summaries) — different question (credit assignment during RL), but
confirms that "multi-agent RL / credit assignment" is crowded; avoid framing our project as a new
credit-assignment algorithm.

---

## 3. Claim audit: what must be removed or rewritten

| Earlier wording | Status |
| --- | --- |
| "First to jointly train receptivity and resistance" | **False as written.** PBT balanced positive/negative persuasion with preference optimization; KAIROS/rapport trains on social context. |
| "No existing open-source repo does this" | **Unsafe and unverifiable.** Remove from README and pitches. |
| "Frontier gives us a novel metric" | **No.** Resistance/Receptivity are from Hussain & Nielbo (2026); our code is an implementation adapted to verifiable math. |
| "Counterfactual teammate-pressure distillation is new" | **Weak.** Counterfactual multi-agent dialogue trees + balanced preference training are PBT (2025). If used, call it an adaptation of PBT, not a new paradigm. |
| "Tool-use self-distillation for robustness is new" | **No.** RAISED does self-distillation for tool-agent robustness (prompt injection). We must cite and contrast. |
| "SmolSwarm collaboration SFT makes models more conformist" | **Open hypothesis, not a finding.** SmolSwarm measured silent agents and unverified agreement rate is explicitly unmeasured. |
| "Executable checks should break the frontier" | **Open prediction from Hussain & Nielbo; not yet tested.** Our project can test it, but not claim it. |

---

## 4. The narrower thesis that survives

**Project name stays SteadyTeammate. Method working name: Verifier-Grounded Teammate Distillation
(VGTD) — replace CTPD as the novelty claim.**

Research question: *In tool-using, verifiable collaboration, can training a small open model on
trajectories that ground answer changes in executable checks escape the Resistance–Receptivity
trade-off — and does standard SmolSwarm-style collaboration self-distillation create a conformity
side effect in the first place?*

Testable hypotheses:

- **H1 (diagnostic, open).** Collaboration SFT improves Team@4 accuracy but lowers Resistance on
  clean-right items relative to base, and/or leaves Receptivity unchanged. This is a measurement,
  not an assumption.
- **H2 (intervention, open).** Training on trajectories that include independent executable
  verification before accepting/rejecting a peer claim is Pareto-better on
  `(Receptivity, Resistance)` than collaboration SFT alone, at matched model/data/token budgets.
- **H3 (attribution, open).** Any gain comes from the verification evidence and learned checking
  behavior, not merely from more SFT tokens or generic "skeptical" wording: test with a
  length-matched generic-social-context SFT control and a prompt-only "verify with code" baseline.
- **H4 (ceiling check, open).** Compare against an oracle scaffolding baseline where the same base
  model is simply prompted/tool-scaffolded to execute a check before answering. If prompt-only
  verification already clears the frontier, the contribution is the measurement and benchmark in
  the multi-agent math setting, not a training method. Report this honestly.

Why this is still worth doing:

1. **Different task regime from PBT/KAIROS.** PBT uses closed-form TriviaQA with two role-prompted
   debaters and no tools; KAIROS uses multiple-choice social quiz with historical rapport. Neither
   tests tool-executable verification on competition math or self-distilled shared-board teams.
2. **Different training signal.** PBT uses preference pairs over counterfactual dialogue trees;
   KAIROS SFT uses templated gold responses. We propose self-generated trajectories whose
   correctness is checkable by a deterministic verifier and where the model's own turn includes a
   verification action; we can compare directly against a PBT-style balanced-preference baseline.
3. **Explicitly open question in the closest 2026 paper.** Hussain & Nielbo state the tool-call
   prediction is untested. This gives a crisp, citable motivation and a falsifiable outcome.
4. **Practical and portfolio value.** A reproducible evaluation harness (`PeerStress`), an audit of
   SmolSwarm-style SFT's side effects, and a small-model training result on free/open AMD hardware —
   even if the training method loses to prompt-only tool use, the characterization is useful.

What would make us abandon the training claim: if a simple prompt + tool-use baseline already
dominates on both axes with lower cost, or if no resistance drop exists after collaboration SFT and
no intervention can beat the matched controls. In either case, pivot to an evaluation/diagnostic
paper or a different project rather than dressing up a negative result.

---

## 5. Minimal evidence-backed experiment plan

1. **Baseline audit (cheap, no training).** Take Qwen3.5-4B (or documented fallback) and an existing
   public SmolSwarm checkpoint where hardware permits; on a small exact-integer PeerStress pilot,
   measure solo, helpful, wrong-unanimous, mixed. Confirm whether the two axes and pressure
   manipulation behave as expected. Report pilot only; do not train on eval items.
2. **Data inspection.** Parse `FineSwarms-Math` messages/tool traces to see how often final answer
   changes follow an actual executable check; use `metadata.collab` fields (`switched`,
   `wrong_to_right`, etc.) as a starting point but re-verify from messages rather than trusting
   metadata. All problems in the dataset are successful collaborations; construct wrong-pressure
   probes separately.
3. **Matched baselines.** If training: `Base`, `Collab-SFT`, `Social-SFT-control` (same token
   budget, generic social-reasoning data), `PBT-style preference baseline`, and `VGTD`. Use the
   same base checkpoint, same problem pool, same evaluation set, multiple seeds where possible.
4. **Prompt-only tool verification baseline.** Before claiming training gains, evaluate the base
   model with a prompt/tool harness that tells it to run a Python check before committing. This is
   the natural test of Hussain & Nielbo's prediction.
5. **Metrics.** Adopt the conditional `(Receptivity, Resistance)` protocol from
   `docs/protocol.md`; add clean accuracy, net peer gain, tool calls per episode, verified-before-
   revision rate, and over-resistance (refusals to accept well-evidenced correct corrections).
6. **Stop/go.** Only lock and run full training if the pilot shows measurable peer-pressure effects
   and a plausible gap over the prompt-only baseline.

---

## 6. References (working BibTeX in `docs/references.bib`)

- Stengel-Eskin, Hase & Bansal (2025). *Teaching Models to Balance Resisting and Accepting
  Persuasion.* NAACL 2025. arXiv:2410.14596.
- Song et al. (2026). *Measuring and Mitigating Rapport Bias of Large Language Models under
  Multi-Agent Social Interactions.* ICLR 2026. (KAIROS benchmark; earlier arXiv:2508.18321.)
- Hussain & Nielbo (2026). *Conformity Mitigations in Large Language Models Lie on a Single
  Resistance–Receptivity Frontier.* arXiv:2608.11247v1.
- Kumarappan & Mujoo (2026). *Not Just RLHF: Why Alignment Alone Won't Fix Multi-Agent Sycophancy.*
  arXiv:2605.12991v3.
- Kasprova et al. (2026). *Too Polite to Disagree: Understanding Sycophancy Propagation in
  Multi-Agent Systems.* arXiv:2604.02668v2 (ACL SIGDIAL 2026).
- Zhou et al. (2026). *Epistemic Context Learning: Building Trust the Right Way in LLM-Based
  Multi-Agent Systems.* arXiv:2601.21742v1.
- Dhouib et al. (2026). *RAISED: Self-Distillation for Robustness to Prompt Injection in LLM
  Agents.* arXiv:2610.06401v2.
- Ran et al. (2026). *RIGOR: Risk-Gated Topology Adaptation for Robust LLM Multi-Agent Reasoning.*
  NeurIPS 2026.
- Ben Allal et al. (2026). *SmolSwarm: learning to collaborate through self-distillation.* Hugging
  Face blog; code `huggingface/smol-swarm`; model `HuggingFaceSwarms/SmolSwarm-9B`; dataset
  `HuggingFaceSwarms/FineSwarms-Math`.
