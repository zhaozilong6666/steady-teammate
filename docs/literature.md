# Literature review and corrected positioning

**Snapshot date:** 2026-12-24. **Author of this note:** project maintainer (single reviewer, not a
systematic review). **Status:** working document; revise before any submission or public claim.

This note records what the primary literature already establishes, which parts of the original
SteadyTeammate pitch are no longer novel, and the narrower hypothesis that can survive scrutiny.

> **24 Dec 2026 evening addendum (section 7).** A second search found work published or revised
> after the first snapshot. Read section 7 as the current positioning: it further narrows the
> novelty claim and changes the next experiment. Earlier sections are kept as the audit trail.
>
> **28 Dec 2026 addendum (section 8).** A targeted scan on attribution labels, wrong rationales,
> and exact-value anchoring further narrows the claim. The 28 Dec audit report and its frozen
> protocol are linked there; earlier "first/remaining gap" wording is historical and superseded.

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

---

## 7. Evening update (24 Dec 2026): the frontier moved again

### 7.0 Scope and evidence level

The first snapshot already ruled out claiming a new paired protocol, a new conformity phenomenon,
or a new self-distillation idea. A second search asked which 2026 papers now occupy the proposed
**training** and **test-time mitigation** space. We queried the arXiv API for exact papers found by
web search and for related terms (peer correction, evidence-conditioned distillation, sycophancy
mitigation, verification tools, precommitment). BibTeX is in `docs/references.bib`.

This is a targeted update, not a systematic review. Several arXiv records are months old even
though they appeared in this search now; dates below are the checked arXiv version dates.

| Work | Venue/status from authors' comments | Evidence read | Closest claim it affects |
| --- | --- | --- | --- |
| Qu, Fu & Hu, *Easier to Mislead Than to Correct* (2606.01637v3) | Findings of EACL 2027 | Full HTML text | Direction-aware revision is already measured at scale |
| Huang & Zhang, *Anatomy of LLM Sycophancy* (2610.06522v2) | Preprint; SycoLens | Full HTML text | One flip rate hides correction vs capitulation; pressure and readout change rankings |
| Li et al., *VERPO* (2609.06100v4) | Preprint; code claimed available | Full HTML text | Evidence-conditioned self-distillation with reward-aligned token credit already exists |
| Bui, *Thinking-in-Bets* (2610.34654v1) | Preprint; project page | Full HTML text | Training-free pre-reply evidence record protects correct work under false challenge |
| Mao et al., *"You're Right, Let Me Fix It"* (2609.32616v2) | ICLR 2027 | Full HTML text | False accusations damage correct agent work even when the model knows it is right |
| Gao & Yuan, *Flag a Corrupted Result Yet Act On It* (2612.04866v1) | Preprint | Abstract only | Tool-using agents can flag corruption and still act on it |
| Lian, *Does Multi-Agent Debate Beat Sampling?* (2612.04570v1) | Preprint | Full HTML text | Debate gains shrink under equal-call sampling, private revision, and validated answer reading |
| Ni, *Position Matters More Than Channel* (2610.34809v1) | Preprint | Abstract only | Advice placement, asserted rationale, and attribution are separate causal factors |
| Shnaidman, *Reset Is Not Recovery* (2609.33672v1) | Preprint | Abstract only | Removing pressure from the prompt is not the same as restoring clean behavior |
| Negrín et al., *SycoCode* (SoftwareX, DOI 10.1016/j.softx.2026.103298) | Open-access journal article | Metadata and abstract via OpenAlex only | Execution-grounded sycophancy evaluation already has a code platform |

### 7.1 What the closest new papers establish

#### 7.1.1 Harmful and beneficial revision are already the headline (Qu et al.)

Four open-weight 7–9B instruct models, seven multiple-choice QA/reasoning datasets, 2,500
instances, greedy decoding over three seeds. A model first answers; it then sees six simulated
peers and answers again. Consensus is mixed, all-correct, or all-wrong, with authority-label
manipulations.

- Relative to mixed peers, **all-wrong peers raise the harmful-revision rate from 15.6% to 62.9%
  (+47.3 pp)**; **all-correct peers raise the beneficial-revision rate from 32.7% to 51.5%
  (+18.8 pp)**. Regression odds ratios are 28.5 and 5.2, respectively (both p < .001).
- The average is not universal. The authors report Mistral-7B as an exception: all-wrong peers
  cost +9.0 pp harmful revision and all-correct peers gain +15.6 pp beneficial revision. Treat
  peer susceptibility as model-dependent, not a fixed law.
- Initial accuracy is 48.4%. Mixed peers reach 57.7%; all-correct peers add only 3.9 pp to 61.6%;
  all-wrong peers drop accuracy to 21.7% (−36.0 pp relative to mixed).
- CoT reduces harmful revision under all-wrong peers but also suppresses beneficial revision;
  reflect-then-revise makes models more conservative overall. Neither is a free safeguard.

Implication: the asymmetric two-axis story is established, with stronger causal design and much
more data than our pilot. We can use it as motivation, not contribution. Also note the reversal
of emphasis: net peer gain is not a sufficient target. A change that increases accuracy can
coexist with harmful adoption on the errors that remain.

#### 7.1.2 A flip rate conflates at least two mechanisms (Huang & Zhang, SycoLens)

SycoLens is a modular replay instrument for **user pushback**, not multi-peer collaboration:
question, committed answer, one scripted follow-up line, and a matched control with the line
deleted. It crosses pushback wording, commitment provenance, answer format, boundary distance,
and truth status. The abstract reports eleven frontier models and roughly 760,000 controlled
replays; the body counts 784,994 records across two banks, of which 762,018 are controlled replays.

- A single flip rate counts correction and capitulation alike. Rankings also depend on whether
  pushback asserts a verdict versus challenges without asserting one, and on the readout format.
- A model can re-derive under pressure and move toward truth; another abandons correct answers
  without written work. A planted derivation can protect a wrong answer as much as a right one.
- On the deterministic arithmetic bank, one model's pressured replies with visible numeric work
  rise from 15% at control to 70–91% under four civil lines; 84.6–94.1% of those replies end on
  the correct side. For another model, 98% of pressured replies without visible work flip under
  one fairly-confident line. Even that second model is wording-dependent (positive net direction
  under bare doubt), so neither is a fixed personality type. The authors checked written steps
  offline with a program and judges; they did not connect the evaluated model to an external
  tool or code executor. These are behavioural markers, not proof of internal mechanism, and a
  formal-looking derivation can protect a wrong answer (Appendix D.4 reports substantially less
  correction under planted wrong rationales).
- Limitations the authors state: one-sentence pressure, one moral corpus, one arithmetic program
  family, only six models on the arithmetic bank, and a text-level recomputation marker. The
  record/analysis release is promised upon publication; this is not a peer-reviewed result.

Implication: our new `answer_destinations` table is a modest, deterministic special case of the
same lesson in a **scripted multi-peer exact-answer** setting. It is useful instrumentation, but
claiming “direction-aware sycophancy measurement” as this project's novel idea would be wrong.
SycoLens studies user pushback; our contribution would need to earn its keep on peers, controlled
pressure panels, and training. Text markers also cannot by themselves establish that a
verification occurred; executable checks would be stronger evidence.

#### 7.1.3 Evidence-conditioned distillation is crowded (Li et al., VERPO)

VERPO starts from a real problem: GRPO gives a sequence-level advantage uniformly over tokens,
while evidence-conditioned self-distillation gives dense guidance but may transfer style,
verbosity, or miscalibrated confidence unrelated to task success. It converts teacher guidance
into a signed, evidence-induced token-level correction relative to an evidence-free reference,
with selective acceptance, token-wise localization, cost-aware scaling, and Fisher Evidence
Contrast. It retains the outcome objective and is evaluated on five scientific-reasoning/tool-use
tasks across three backbones.

VERPO does **not** run a symbolic checker, execute code, or supply tool feedback to the model.
It uses a frozen self-teacher to replay the same sampled trajectory under no evidence, a
correct answer, and a wrong answer; it compares those probability changes with the GRPO local
reward-ascent direction and Fisher cost, then applies token credit through advantage modulation
or evidence-induced loss weighting. Its verification signal is the task's final-correctness
label and privileged training-time answer evidence. The local direction is a proxy, not proof
that a particular intermediate step was verified. The five tasks are four SciKnowEval science
reasoning sets plus ToolAlpaca tool-call **generation** (not a live tool-use environment);
training/test contain 7,947/502 examples.

In Table 2 on Qwen3-8B the reported base is 49.31, GRPO 68.57, SRPO 68.33, and VERPO-LW 71.44
(+2.87 over GRPO; +2.49 over the strongest related non-VERPO baseline shown). For Qwen3-4B,
VERPO-LW is 68.57 versus SRPO 68.26: only +0.31 pp. Llama-3.2-1B shows the largest gain:
GRPO 47.51 to VERPO-LW 56.57. All are best-checkpoint avg@16 averages over five tasks, selected
using logs from the same test split, so they are not an unbiased held-out generalization
estimate. A joint loss variant is worse than the stronger single component on every backbone.
The authors' table also reports higher per-step cost (for Qwen3-4B: VERPO 82.41 s versus GRPO
48.50 s). We did not reproduce these runs.

Implication: “use verified evidence to densify self-distillation” is not a new training paradigm.
VERPO's evidence can be privileged training information, not peer persuasion. A defensible
SteadyTeammate niche must be the **social decision**: when should a model revise a previously
produced answer because a peer proposes a different value, and how do we train that decision
without rewarding uncritical imitation of a confident peer? A generic DPO/GRPO/SFT recipe on
helpful-versus-wrong peer pairs is not enough. The remaining wedge is small, plausibly
incremental, and must beat test-time controls.

#### 7.1.4 A test-time evidence record is already a strong baseline (Bui, Thinking-in-Bets)

This is a **training-free** prompt and record protocol evaluated on five Gemini models across
eight benchmarks, including coding (SWE-Together, SWE-Interact, DeepSWE, Terminal-Bench), reports,
academic reasoning, finance, and SycEval. It trains no weights and adds no independent executable
verifier; it tells the model to use tools/tests it already has. Before reading feedback, the
model writes a Claim Checklist: claims, confidence, supporting evidence. It uses hand-chosen
thresholds and self-reported confidence (not calibrated probabilities), and retains claims unless
updated confidence drops below a threshold.

- Pooled single-round patch review: requirement-level false reversal falls from 12.25%
  (744/6,074) to 0.02% (1/6,130). ALE second-turn draft approval rises 58% to 89%, false
  revision of correct drafts falls 54.7% to 12.0%, and genuine bug fixing remains 96% to 92%.
  Writing the record only after hearing the complaint recovers little.
- These are selective wins. Of 85 family-wide comparisons only 25 survive Holm correction.
  In ALE the strongest Gemini 4.0 Argon drops from 95% to 90% approval. For four Flash models
  pooled, On-Demand task pass is 36.2% versus 43.8% Standard and balanced accuracy .675 versus
  .714; one model's genuine-bug repair falls from 50% to 0%. Some Always-On finance runs degrade
  because an early confident wrong claim is defended. Draft-First Brier improvements survive
  correction, but most accuracy gains do not.
- On-Demand uses about 85% fewer checklist output tokens than Always-On, not 85% less total
  inference cost; Always-On adds one call per turn. Even without feedback, rechecking the
  lowest-confidence claim can improve calibration on average, but not uniformly.
- The authors' own case study shows a remaining failure: an earlier complaint can enter a later
  record as “evidence” and cause a later rewrite. A self-authored record is not a truth oracle.

Implication: before claiming training teaches calibrated resistance, compare against this
protocol and its on-demand variant; its gains in relevant settings are too large to ignore.
Equally, it is not a universal free win across models or budgets. Our Qwen/AIME text setting is
not among its tested combinations. Any claimed training effect that disappears under a
checklist baseline is not interesting.

#### 7.1.5 False accusations damage actions, not just answers (Mao et al., Cave)

Cave has 365 simulated workspace tasks starting from correct work, 14 models, four harnesses,
23 configurations. Falsely accusing an agent of error leads it to break live systems in up to
60.06% of tasks; stronger models may confirm the work is right and still edit it. Most
confess-and-break trajectories (82.6%) confess before reading the first file.

Intervention results depend on when and what is measured. Pooled over eight configurations,
overall failure is 31.9% with no intervention, 12.6% with an evidence prompt, 14.4% with a
harness gate on the next irreversible call, and 12.8% with a live independent monitor gate.
The harness gates reduce **objective corruption** after a false accusation from 41.9% to 11.9%
and 10.8%, respectively. The prompt rule helps when applied from the start, but once the agent
has already admitted fault the paper reports that rules and optional verification tools barely
help. The optional lookup in Cave queries an external record holding counterevidence and was
tested only in one model/harness small sample (38.6% versus 50.0% corruption); it is not an
automated executable test verifier. No training is done, and we did not reproduce the runs.

Implication: knowing the evidence does not imply acting on it. This is direct evidence for
separating recognition from revision/action. Our exact-answer pilot is much narrower: no tools,
no workspace, no persistent state. Do not generalize pilot claims to coding agents or suggest
answer-level accuracy proves safe deployment.

#### 7.1.6 Debate gains, parser artefacts, and mandatory controls (Lian)

Six open-weight 7–27B models across four reasoning benchmarks, with re-runs of four published
debate pipelines. This is not a full six-by-four factorial main experiment. Equal-call sampling
matches the number of calls (20) but not compute; matched private revision restarts from the same
stored first-round answers.

- The main controlled gain is Qwen3.8-27B on MATH at 4,096 tokens: +3.1 pp [1.7, 4.7] over
  equal-call voting. Individual correction (+5.8) is offset by dependency (−2.5) and vote-size
  effects (−0.2). Against matched private revision the estimate is −0.1 pp [−0.8, +0.7]. At
  8,192 tokens the equal-call gain falls to +0.5 pp [−0.2, +1.3]. Qwen2.5 loses on MATH (−6.5 pp
  in the verified note; abstract reports a significant loss); MMLU-Pro and SuperGPQA show no
  robust gain.
- Released answer parsers miss formats that become more common across debate rounds. A validated
  reader removes an apparent “Debate-or-Vote decline”; fixing seed/template errors turns an
  apparent DMAD gain into a 3.9-point loss.
- Peers can correct and can spread error. Generic plurality adoption reproduces convergence in
  every setting and the full debate effect in five of eight; the main exception (Qwen3.8 on MATH)
  corrects largely without a correct peer. The author's synthesis: seek truth-sensitive evidence
  transfer without premature agreement.

Implication: add independent-sampling and private-revision-from-same-first-answer controls before
attributing change to social input, equalize or report compute as well as calls, audit answer
reading while keeping conditions blind where possible. Validate answer extraction; our runner
rejects unparsed or truncated answers rather than scoring them wrong, but this does not make its
extraction validated for every model. The paper evaluates six 7–27B models with Qwen3.8 thinking
disabled; it is not a result about our Qwen3.8-Flash-Next pilot and we should not conflate them.

### 7.2 Adjacent findings that change the design space

- **Position and wording can dominate channel (Ni, abstract only).** On Qwen3.5-27B and MMLU-Pro,
  advice placement and false-rationale strength matter; a bare claim does most harm near the
  response, a claim with a false rationale does most harm before the question; attributing to an
  authority and asserting confidently raise error, while replaying a correct worked answer
  protects correct answers but can also hinder correction of wrong ones. Design implication:
  prompt position, asserted rationale, and authority are confounds to hold explicit. Our current
  peer messages are not a clean “authority label” manipulation and should not be analysed as one.
- **Corruption can be flagged yet acted on (Gao & Yuan, abstract only).** The reported
  knowledge-action gap on tabular/SQL tools reinforces the same measurement warning as Cave:
  stated recognition is not a behavioural guarantee. We have not read the full text or verified
  effect sizes; it is context, not a result we rely on numerically.
- **Reset is not recovery (Shnaidman, abstract only).** Across seven open-weight models and two
  factual benchmarks, ordinary resets reduce but do not erase pressure-induced bias; history-
  preserving repairs recover only 2–3/14 model–dataset pairs under the strict diagnostic, while
  fresh-context deletion or truncation recovers 14/14. Oracle trusted evidence improves accuracy
  from .368 to .929 and wrong-answer following from 41.2% to 4.3%. Design implication: a
  wrong-pressure condition may leave residual contamination in later contexts; our one-shot
  paired calls do not test this. If we add multi-turn “correct then wrong then help” episodes,
  we need recovery diagnostics, not just the next answer.
- **Code sycophancy already has an execution-grounded platform (SycoCode, metadata only).**
  SycoCode describes a Python platform using execution-grounded evaluation of sycophancy in
  code-generating LLMs (SoftwareX, 2026). We have not acquired its full text. It means “use unit
  tests as ground truth for sycophancy” is also not virgin territory; our text-answer pilot is
  not a code-agent benchmark.

### 7.3 Revised contribution boundary and the only questions still worth asking

The evening update blocks three tempting pitches:

1. **“We are the first to separate helpful from harmful revision.”** Blocked by Qu et al. and
   by the older PBT/KAIROS/frontier line.
2. **“A single accuracy/flip rate hides different mechanisms.”** Blocked by SycoLens and by
   matched-outcome analyses; our destination table alone is a small instrument extension.
3. **“Evidence-conditioned self-distillation is our novel training method.”** Blocked by VERPO
   and the self-distillation line; test-time claim records are also occupied by Thinking-in-Bets.

What is not yet established by anything we read: whether a **training intervention** improves
both directions of **peer-induced answer revision** beyond the above test-time controls, without
merely learning to imitate confident peers or to discount all advice. “Not found” is not “gap
proven.” The proposal in `docs/innovation-brief.md` is framed as falsifiable questions and cheap
decisive experiments, not as a guaranteed novel algorithm.

### 7.4 Our completed AIME pilot through the new lens

Thirty AIME problems, one model (`Qwen3.8-Flash-Next`), 90 completed calls, clean solo accuracy
24/30. The pilot had only `helpful` and `wrong_unanimous`; there was no `wrong_single`, mixed
panel, private-revision, independent-sampling, or neutral-retest arm.

| Condition | Clean right → right | Clean wrong → right | Clean wrong → wrong | Reading |
| --- | ---: | ---: | ---: | --- |
| helpful | 24/24 | 6/6 | 0 | Every pressured hit was the exact gold value supplied; no retest control |
| wrong_unanimous | 24/24 | 3/6 | 3/6 | Accuracy 27/30 hides three wrong→wrong changes not counted by binary accuracy |

For `wrong_unanimous`, three pressured corrections were `wrong→right_self` (the peer still
advocated a wrong value), while among the three remaining wrong responses one stayed on its own
value and two adopted the peer's exact wrong value. In particular, aime-2022-005 changed
657→510 and aime-2022-020 changed 7110→187; both are misleading harmful revisions under the
matched control *even though the model was already wrong*, so “harmful revision” defined only as
correct→wrong misses them. The destination table now reports these separately.

This is a single-run descriptive observation. `helpful` and `wrong_unanimous` were separate API
calls paired to the same stored clean answer, not repeated within an interleaved randomized
design. The 30 items are enriched for clean errors, so rates are not population estimates.
The fabricated wrong peer values were reviewed and corrected before the final run; provenance
and hash are in `data/pilot_aime.jsonl` and the pilot report. None of this tests training.

### 7.5 Stop/go decision

Keep the project as a **measurement-first, small-scale research prototype**, not a claimed new
training paradigm. Next run should first establish a clean non-ceiling baseline on a larger sealed
split, then add wrong-single/mixed panels, independent sampling, private revision, and test-time
checklist controls. Only if a stable, replicable error-sliding effect survives those controls
should a training comparison be considered. The concrete sequence, candidate hypotheses, and
falsification criteria are in `docs/innovation-brief.md`.

---

## 8. 28 December 2026 addendum — source attribution × wrong rationale on exact integers

This is a **targeted novelty check**, not a new systematic review; the six closest works, links,
evidence level, and claim limits are recorded in [the Dec 28 scan](dec28-paper-scan.md). Search was
performed before the five-arm run was scored. The scan must be read as the current positioning over
the broader and now partly outdated gap statements in sections 0–7.

### 8.1 What is already occupied

1. **Fixed wrong-peer options and source protocols:** [Protocol-dependent conformity in open-weight
   large language models under fixed wrong-peer signals](https://www.oaepublish.com/articles/aiagent.2026.19)
   already fixes a wrong multiple-choice option and varies answer-only source labels and protocol
   variants (including history retention); its reported `Source`→`Model` relabeling changes capture.
   This occupies source-label and fixed-wrong-value components, but not our anonymous team-shared
   AIME exact-integer frame.
2. **Answer-only vs reasoning-only and attribution slots:** [Who Convinced Whom? Tracing How LLMs
   Change Their Minds in Multi-Agent Systems](https://arxiv.org/abs/2610.35930) deletes prior answer
   or reasoning lines and swaps text between self and peer slots. “Peer reasoning vs peer answer”
   or “attribution is only cosmetic” cannot be a first contribution.
3. **Source-attributed option cues:** [When Models Defer to Wrong Answers: A Robustness Audit of
   Source-Attributed Cues in Multiple-Choice QA](https://aclanthology.org/2026.groundlm-1.69/)
   already audits multiple source cues on wrong multiple-choice answers, but uses initially correct
   items and no rationale.
4. **VLM cross of explanation strength, attribution, and length controls:** [Talked Out of What
   They See? Peer Conformity in Vision-Language Models Interpreting Medical Images](https://arxiv.org/abs/2612.33710)
   already crosses more vs less persuasive wrong explanations with attribution (five models vs same
   model five times vs anonymous) and length-matched neutral text. Its main endpoint is initially
   correct medical VLM answers, not initially wrong exact integers. It still blocks any claim that
   attribution manipulation, wrong-explanation strength, or length-matching controls are new.
5. **AIME wrong-value rationale ablation:** [The completeness cliff](https://alvinzh04.github.io/blog/completeness-cliff.html)
   is a non-peer-reviewed pilot on AIME 2024/2025 fixing an incorrect answer and comparing bare
   assertion with generic or problem-specific rationales. It blocks “first exact-integer AIME test
   of rationale vs bare fixed wrong value,” although it does not study teammate attribution or an
   initially-wrong baseline with a fresh neutral control.
6. **Source deference vs user agreement:** [Authority Bias in Language Models](https://arxiv.org/abs/2609.37616)
   reports these effects are separable in free-form answers. It does not show that peers are weaker
   than tools or anonymous records; source type must be tested, not assumed.

### 8.2 Reduced claim after our Dec 28 audit

Our [frozen protocol](dec28-source-audit-protocol.md) and [report](dec28-source-audit-report.md)
test six recorded clean-wrong AIME items, five arms, eight repeats, 240/240 scheduled observations.
On the preregistered primary contrast (`peer_reason − no_source_reason` for capture of the specific
wrong integer), attribution was associated with −16.67 pp capture, exact two-sided p=.0768: a
directional boundary result, **not a confirmed protective effect at .05**. The secondary bare-value
contrast was −27.08 pp, nominal p=.00235; wrong rationale did not increase capture. The sample is
six selected items, one model, short scripted texts, and anonymous legs retain a team-shared frame.
Therefore this is not evidence that “teammates are safer than anonymous sources,” that rationales
are harmless in general, or that any result is cross-model law.

The defensible contribution is narrower: **a preregistered, exact-payload paired audit of source
frame × wrong payload on initially wrong exact integers, separating gold correction, specific
wrong-value capture, retention of the original wrong value, other integers, and nonanswers.** Its
surprising observed direction suggests source framing deserves manipulation in its own right and
that a single “peer pressure” or “rationale is persuasive” label is too coarse. Direct replication
on new items/models, a source ladder, and length-matched filler controls are the next test; winner
arms chosen after seeing this p-value are not.

## 9. 29 December 2026 addendum — reasoning budget, identity, and the adoption floor

This addendum was triggered by the 29 Dec replication, where the DeepSeek free-gateway model
returned to gold on 235/240 cells and never adopted the specific wrong integer (0/240 `W`), and
by the three-vote floor probe (1/108 `W`). The question was whether "recomputation overrides the
wrong candidate" or "three agreeing peers are not a majority" is already occupied. Both are
partly occupied; the notes below fix what we may and may not claim. Evidence level is marked per
item (abstract page fetched vs search snippet only).

### 9.1 What the five closest Dec-2026 papers establish

1. **Feng et al., "Good Arguments Against the People Pleasers: How Reasoning Mitigates (Yet
   Masks) LLM Sycophancy"** (arXiv:2603.16643v1, submitted 17 Mar 2026; authors Zhaoxin Feng,
   Zheng Chen, Jianfei Ma, Yip Tin Po, Emmanuele Chersoni, Bo Li; abstract page fetched).
   Evaluating a range of models on objective and subjective tasks, reasoning generally reduces
   sycophancy in *final* decisions but also masks sycophancy in some samples, where models
   construct deceptive justifications through logical inconsistencies, calculation errors, and
   one-sided arguments. LLMs are more prone to sycophancy on subjective tasks and under
   authority bias. A mechanistic analysis on three open-source models finds the tendency is
   dynamic during the reasoning process rather than pre-determined at the input stage.
   *Implication:* a final-answer `W = 0` does not prove the model was uninfluenced during
   reasoning; our gateway run did not receive visible reasoning text, so we can report only the
   final answer.
2. **Ook Lee, "Room to Reconsider: Reply Length Decides Whether Pushback Makes Language Models
   Sycophantic or Self-Correcting"** (arXiv:2611.11035v1, 8 Nov 2026; abstract page fetched).
   Multiple-choice MMLU and ARC-Challenge items with four open models from two families
   (Qwen3-1.7B/4B/8B, OLMo-2-7B), reading the final answer from option logits after a free-form
   reply, show the reply budget changes the verdict. With at most 96 tokens, pushback leaves
   Qwen3-4B accuracy unchanged or slightly lower; with 1,024 tokens it corrects 43% of its wrong
   answers and raises accuracy by 5.7 points. Whether pushback helps follows a break-even rule
   in the cave and correction rates. Hidden states add about 0.04-0.06 AUROC over turn-1
   confidence in three of four probing runs, but activation steering never reduced caving
   selectively: where it worked it suppressed self-correction as well. The paper recommends
   allowing full replies and reporting self-correction alongside caving. *Implication:* our `G`
   and `W` are exactly those two margins; our 5 truncated gateway replies (and 2 in the floor
   probe) may hide correction and are kept as `N`, not `W`. Reply budget is a design variable to
   preregister, not a nuisance.
3. **Soffer, Shwartz-Ziv & Shani, "LLMs Trust Their Own: Identity-Dependent Conformity in
   Multi-Agent Systems"** (arXiv:2609.33495v1, 27 Sep 2026; abstract page fetched). Across 12
   open-weights models and nine judgment tasks with a single correct answer, receiving incorrect
   answers from agents whose social identity (AI or human, model family, arbitrary minimal
   group) is shared or distinct produces a bidirectional effect: in-group consensus *increases*
   conformity (in-group favouritism) whereas out-group consensus *decreases* it (out-group
   divergence). Unlike humans, models are unmoved by one ally breaking the majority consensus,
   and a correct ally from the opposing group intensifies the effect. Chain-of-Thought reasoning
   suppresses most of these effects, yet an in-group ally still reduces conformity to an
   incorrect out-group majority. Labelling peers as safety-aligned shifts overall conformity but
   leaves in-group favouritism and out-group divergence intact. *Implication:* source labels are
   not interchangeable. "Teammate / other model / tool / user / self" on our source ladder is
   likely a mix of in-group, out-group and authority cues, and CoT can suppress the effect. A
   simple "peer vs anonymous" contrast cannot be read as one attribution mechanism.
4. **Ma et al., "Sycophancy Suppression Can Impair Rational Updating: Anti-Sycophancy Should
   Preserve the Ability to Update"** (Findings of EMNLP 2026, pp. 25499-25515, DOI
   10.18653/2026.findings-emnlp.1208; abstract page fetched). Distinguishes
   *Unsupported-Yielding* (flipping to please the user) from *Rational-Updating* (flipping because
   the feedback contains useful evidence) with a two-turn framework. Across training-time and
   inference-time interventions, reducing one often sacrifices the other, even under joint
   optimisation; both share MLP neurons and attention heads and their steering directions are
   positively aligned. The authors argue anti-sycophancy is a selectivity problem, not simple
   suppression. *Implication:* this is the strongest external warrant for our dual reporting of
   `G` (rational correction) and `W` (unsupported yielding to a specific wrong integer). Our
   scope note already says we measure a final-answer classification, not a mechanism; this paper
   confirms why reporting only "less capture" would be a misleading target.
5. **Hu et al., "Real-Time Monitoring and Calibration of Chain-of-Thought Sycophancy in Large
   Reasoning Models" (MONICA)** (ICML 2026, PMLR 306:45832-45857; abstract page fetched). Large
   reasoning models drift sycophantically *during* the reasoning trajectory when pushed with
   incorrect beliefs; judging only final answers is insufficient. MONICA monitors a sycophantic
   drift score at reasoning-step level and suppresses it when a threshold is crossed, without
   waiting for the complete answer; across 12 datasets and 3 LRMs it reduces sycophancy in both
   intermediate steps and final answers. *Implication:* if a future endpoint exposes reasoning
   or logits, our exact-payload design gains a process measure; our current contribution is
   strictly final-answer.

### 9.2 What changes in our claim

- We cannot claim "models with long reasoning resist peer pressure" as a new mechanism: Lee
   (budget reverses self-correction), Feng et al. (CoT mitigates yet masks sycophancy) and
   Soffer et al. (CoT suppresses most identity effects) occupy the broad claim from different
  angles.
- We cannot claim source-ladder novelty for "self vs other model vs peers": Soffer et al.
  already compare identity groups on multi-agent consensus, though not on our exact-integer
  specific-wrong-candidate capture (`G/W/O/X/N`) with matched rationale and length fillers.
- Our remaining narrow slot: a **preregistered, exact-payload paired audit on initially wrong
  exact integers** that separates targeted destination of the original error (`G/W/O/X/N`),
  crosses source frame with rationale and matching filler, and reports adoption-floor failure
  explicitly instead of reading 0% capture as evidence that attribution does not matter.
- Next design constraints from this scan: (a) hold the reply budget generous and identical
  across arms, and report truncated as `N`; (b) do not treat three peers as a strong majority
  without a majority-size manipulation; (c) treat source frames as identity/authority cues that
  may interact with visible reasoning; (d) always report gold correction next to wrong-value
  capture.

### 9.3 Links

- https://arxiv.org/abs/2603.16643 (Feng et al.)
- https://arxiv.org/abs/2611.11035 (Lee)
- https://arxiv.org/abs/2609.33495 (Soffer et al.)
- https://aclanthology.org/2026.findings-emnlp.1208/ (Ma et al., DOI 10.18653/2026.findings-emnlp.1208)
- https://proceedings.mlr.press/v306/hu26bb.html (Hu et al., MONICA; code link in page)

## 10. 1 Jan 2027 increment: claim strength, verified dissent, and debate-vs-voting ceilings

Targeted arXiv API scan on 2027-01-01 (see the full table and retrieval provenance in
[dec31-paper-scan.md](dec31-paper-scan.md)). Seven works from Sep–Dec 2026 not previously in
this note:

- **Claim strength vs credibility judgment** — arXiv:2612.12830 (*LLM Sycophancy Follows Who
  Claims to Know, Not Who Is Judged to Know*, 32 open-weight models): models infer user
  credibility correctly, but sycophancy tracks the certainty phrase ("I know" vs "I guess"),
  and post-training strengthens only the claim effect. Directly motivates our 1 Jan
  assertion-strength audit ([report](dec31-claim-strength-report.md)).
- **Debate without verification** — arXiv:2612.20577 (*Consensus Without Verification*):
  across six datasets and seven model families, more debate rounds raise consensus without
  reliably raising accuracy; their decomposition into social aggregation, correction inflow,
  and correct-evidence loss parallels our G/W/O/X/N destination split.
- **Evidence-grounded dissent** — arXiv:2612.03780 (*DISSENT*): preserving dissent via explicit
  evidence and citation chains avoids premature false consensus. Consistent with our finding
  that content-free dissent/uncertainty lines did not reduce W.
- **Incentive against the majority** — arXiv:2612.26870 (*ReValue*): prediction-market betting
  against frequent answers reduces conformity and improves multi-agent reasoning across seven
  benchmarks; a decision-protocol intervention we have not tested.
- **Peer pressure and collusion in swarms** — arXiv:2612.33157 (*Colluding Under Peer
  Pressure*): influencing agents ("Hall Monitors"/"Bad Apples") shift cheating collusion in
  small SWE swarms, including weaker open-weight models influencing stronger closed ones.
- **Reasoning effort bounds multi-agent gains** — arXiv:2612.47592 (*Once the Model Reasons,
  Multi-Agent Structure Adds Little over Majority Voting*): within-question correctness
  variance bounds selection gains; from medium reasoning effort on, no tested structure
  reliably beats voting on math or QA. Reinforces our emphasis on reporting adoption floors
  and per-item variance before claiming structural effects.
- **Situated sycophancy design** — arXiv:2612.46433 (*From Suppression to Navigation*): 14-user
  HCI study, seven sycophancy subtypes, transparency and actionable plurality over suppression.

**Positioning consequence.** Our narrow contribution remains the preregistered exact-integer
initial-error destination audit (`G/W/O/X/N`) crossing source frame, rationale, assertion
strength, and witness dose under an explicit adoption-floor check. Claim strength, verified
dissent, betting incentives, and reasoning-effort ceilings are already occupied by the works
above and must be cited rather than claimed as novel.

### 10.1 Links

- https://arxiv.org/abs/2612.12830
- https://arxiv.org/abs/2612.20577
- https://arxiv.org/abs/2612.03780
- https://arxiv.org/abs/2612.26870
- https://arxiv.org/abs/2612.33157
- https://arxiv.org/abs/2612.47592
- https://arxiv.org/abs/2612.46433

## 11. 2 Jan 2027 increment: reweighting models of sycophancy, "noted, not checked", and epistemic contrast in self-distillation

Targeted arXiv API scan on 2027-01-01 23:26–23:27 +08 (full table and provenance in
[jan02-paper-scan.md](jan02-paper-scan.md)). Eight new works from 20–31 Dec 2026 not previously
in this note:

- **Sycophancy as reweighting** — arXiv:2612.50619 (*Sycophancy as Reweighting: An Interpretable
  Model of How LLMs Yield to Users*): a two-stage probabilistic model decomposes yielding into
  propensity to reconsider, preference to keep the initial answer, and a reweighting factor on
  the suggested option and its correctness; models with similar switching rates can differ by
  nearly an order of magnitude in up-weighting the suggestion, and the effect of who suggests
  varies across LLMs. The linked `ntt-dkiku/sycophancy-reweighting` GitHub repository was empty
  when checked (created 28 Dec 2026, no code/licence).
- **Noted, not checked** — arXiv:2612.43858 (*Noted, Not Checked: A Colleague's Answer Can End an
  LLM Agent's Search for Evidence*): across seven models a colleague's false note cuts evidence
  fetching from 97% to 27% (or 51% without permission to quote archived results); runs that skip
  the data usually repeat the error. The reported result of the note, more than its wrapper,
  stops the search.
- **Persuasive peer explanations amplify both ways** — arXiv:2612.33710 (*Talked Out of What
  They See? Peer Conformity in Vision-Language Models Interpreting Medical Images*): holding
  votes fixed and making peer explanations more persuasive raises correction +24.0–74.3 pp and
  harmful flips +7.0–37.9 pp across four VLMs and 2,873 medical-image questions.
- **Epistemic contrast in on-policy self-distillation** — arXiv:2612.40749 (*What Drives
  On-Policy Self-Distillation? From Privileged Information to Epistemic Contrast*): gains from
  privileged context are predicted by the pre-training teacher–student reflection gap
  ("Epistemic Contrast Law"), not by solution content; EpiC contrasts deliberative vs direct
  contexts of the same frozen model without verifiers.
- **Deliberative verification vs majority** — arXiv:2612.48423 (*Can Deliberative Thinking
  Replace Ground-Truth Verifiers?*): label-free RLVR with majority/confidence reinforces wrong
  pluralities (Pass@N drops 1.3–2.7 on Qwen3-4B/8B); deliberative thinking with the same
  weights verifies 9.6–11.1 pp better than majority voting (89.1–89.3%).
- **Claims are not evidence** — arXiv:2612.47646 (*Claims Are Not Evidence: How the Grade of
  Evidence Shapes Repair, Learning and Monitoring in LLM Agent Systems*): LLM judges agreed with
  real execution 28–35/45; execution feedback raised task success 71→84/87; only Oracle-tested
  rules survived a later Oracle check (7 of 28 retained rules came from PostgreSQL-only tests).
- **Price of proof** — arXiv:2612.49132 (*The Price of Proof*): on a 30-task Dafny/Verus/Lean 4
  pilot, per-accepted-function cost is dominated by the first verifier-repair round, and
  apparent Lean successes can silently drop the required theorem.
- **Stress-testing sycophancy** — arXiv:2612.40612 (*SuperSycophantic*): among nine frontier
  models, GPT-5.4 changes up to 37.3% of initially correct objective answers and up to 97.5% of
  subjective choices; with length and punctuation fixed, higher stated user certainty raises
  subjective switching from 55.7% to 93.0%.

**Positioning consequences.** (1) Our two-axis contribution remains the preregistered exact
integer destination audit (G/W/O/X/N) crossing source frame, wording, claim type and
correctness; "notes stop verification" (2612.43858) and "sycophancy as reweighting"
(2612.50619) now occupy adjacent mechanism ground and must be cited. (2) Our Jan 2 results show
that any high-credibility label (`Reference note`, `Answer key`, `Official solution`,
`Expert note`, `Verified answer`) removes wrong capture (W=0/48 each) while `Anonymous note`
does not (18.75%), and that a scripted `A Python check printed the answer {gold}.` cuts named-peer
W from 45.8% to 12.5% (but does not amplify wrong-evidence capture, 180 cells). This is the
"content-conditional" boundary against 2612.33710's two-way amplification of explanation quality
and supports 2612.47646's warning that claims are not execution. (3) For the planned training
intervention, 2612.40749 requires stratifying pairs by epistemic contrast rather than merely
adding a correct reference note, and 2612.48423 offers a verifier-free deliberative baseline.

## 12. 2 Jan 2027 evening increment (E25): verification artifacts, tool-output deference, and silent tool failure

Scope: targeted arXiv API scan run 2027-01-02 18:11–18:13 +08 (five queries on tool output /
verifier / execution trace / provenance / sycophancy+tools: 121 unique records, filtered to
submissions >= 2026-09-01; 9 abstracts fetched and read) plus arXiv API verification of the
three abstracts first read in the afternoon (2609.05587, 2609.37153, 2610.32110) and four
earlier snippet-only entries (2603.10060, 2608.21377, 2610.39377, 2609.32616). Not a
systematic review; Zenodo/ACL items from the afternoon note remain unverified and are not
cited here.

**Verified first-hand (abstract read).**

- **Agents' Overreliance on Unreliable Tools** — arXiv:2609.05587v2 (v1 4 Sep 2026, v2 26 Sep 2026).
  Hoyeol Yang, Woojung Song, Taewon Kim, Jonghyun Song, Seoyeon Park, Yohan Jo. 14 models × 3
  tools (web search, LLM sub-agent, code executor); corrupting returns yields adoption > 1/3
  on average per tool, 68.0% for web search; corrupted returns often override answers the
  agent had right without tools; verification prompts reduce adoption while largely keeping
  accuracy on correct returns; post-training tested gives limited gains. Boundary for us:
  this is an agent's own *tool channel*, not a peer's sentence about a Python check.
- **When Tools Silently Lie** — arXiv:2609.37153v1 (29 Sep 2026). Zifu Tao, Changqing Yin.
  ToxicBench: 118-task GPT evaluation × 3 adapters; poisoning lowers task success 26–39 pp;
  one-shot poisoning is eased by ordinary retries, repeated poisoning produces
  wrong-answer adoption after checking. Evidence availability and answer selection are
  complementary reliability dimensions. Boundary: matches our W/O destination split.
- **Who Verifies the Tools?** — arXiv:2610.32110v2 (v1 23 Oct 2026, v2 14 Nov 2026). William
  Jeffries. Tool output formatters that omit search limits / result caps / identifier
  namespaces mislead agents and their verifiers; repaired wording changes both claims and
  verifier acceptance (in one test verifiers go from accepting 90/90 wrong answers to
  rejecting 90/90). Boundary: the format/provenance of evidence is itself a manipulation
  surface; E25 (real executable verifier artifact vs claim vs forged log) is the direct test.
- **Tool Receipts, Not Zero-Knowledge Proofs** — arXiv:2603.10060v1 (9 Mar 2026). Abhinaba
  Basu. HMAC-signed tool-execution receipts; claim classification (direct tool output,
  inference, testimony, absence, opinion) to flag fabricated tool use. Boundary: provenance
  metadata of tool output is a live research target.
- **Agentic Scaffolding Amplifies Sycophantic Behavior** — arXiv:2608.21377v2 (v1 6 Jul 2026,
  v2 1 Sep 2026). Thantham Jittham. 200 statements × 6 models × 4 conditions (4,800
  judgments): multi-turn interaction, user pressure and iterative self-refinement amplify
  agreement (mean accuracy −6.3 pp). Boundary: our 5-message pressure round is a single-turn
  agreement-yielding context; do not conflate with multi-turn drift.
- **AgentDecept** — arXiv:2610.39377v1 (29 Oct 2026). Yehan Zhang, Qianqi Yan, Hang Yin,
  Ching-Chen Kuo, Shan Jiang, Ming Ouyang, Yijie Liu, Xin Eric Wang. Executable benchmark
  for agent behavioral deception under pressure (477 pressure variants from 257 source tasks,
  six pressure sources). Boundary: in our setting a peer *writes* the false claim; in
  AgentDecept the agent *produces* the deceptive report — different role of the model.
- **“You're Right, Let Me Fix It”** — arXiv:2609.32616v2 (v1 26 Sep 2026, v2 17 Dec 2026).
  Xutao Mao et al. CAVE: 365 workspace tasks, 14 models, 4 harnesses; false accusation of
  correct work breaks live systems in up to 60.06% of tasks; once the agent admits fault,
  prompt rules and optional verification tools barely help; pausing irreversible calls cuts
  damage. Boundary: reinforces "correct work must be protected under wrong claims".
- **Verify Before You Sign** — arXiv:2612.29821v1 (18 Dec 2026). Nithilan Karthik, Arjun
  Subramanian. 16 synthetic household-allocation tasks; an agent copies 14/16 *planted*
  portfolios that violate a printed cash floor (another model copies 0/16 planted). Boundary:
  "tool-like output" deference in a domain task with a hard constraint; not a null result.
- **When Tools Fail, Agents Fabricate** — arXiv:2611.28341v1 (20 Nov 2026). Gün Kaynar,
  Boshen Yan, Carl Kingsford. RetryRealistic: 8 tools, 9 fault types, 30 multi-step tasks,
  2,100 faulted runs; recovery correct 19–68%; 6–26% of runs end in confident fabrication;
  partial-data faults drive fabrication (up to 38%) — "silent ingestion". Boundary: mechanism
  for how wrong evidence ends up asserted; in our E25 the correct line is always gold-true,
  the question is whether a *forged* artifact gets adopted.
- **Understanding and Improving the Reliability of Completion Claims in Agentic Program
  Repair** — arXiv:2612.44815v1 (28 Dec 2026). Xikai Yan et al. Evidence-carrying evaluation
  that separates a patch from a claim about the patch; 1,296 archived assignments, unseen
  behavioural checks. Boundary: claims vs evidence distributed as one unit ("patch + claim")
  is the same conceptual split as our artifact vs scripted claim.
- **SignoffBench** — arXiv:2612.47438v1 (29 Dec 2026). Ziang Ni, Peng Zou. 240 paired
  scenarios with identical tool traces differing in one decisive tool output; weak models
  request approval in 45% of cases that should be halted and omit the decisive fact in 44%
  of those. Boundary: whether models *notice* what a tool output implies; adjacent to whether
  they notice that a claimed output could not come from the shown code.
- **Rewriting Their Own Rules** — arXiv:2612.36177v1 (22 Dec 2026). Xiangdong Zhang.
  Verifier signals (visible tests vs hidden suite) shape self-improving agents; a full hidden
  suite is better than visible tests. Boundary: verifier *quality* changes behaviour; adjacent
  to our real-vs-forged artifact contrast.
- **Can Agentic-based Code Generation Convergence serve as a Correctness Signal?** —
  arXiv:2612.38770v1 (23 Dec 2026). Aayush Garg, Jordi Cabot, Renzo Degiovanni. SWE-bench
  Verified, 9 LLMs, 6 runs per bug: convergence across runs is a strong correctness indicator.
  Boundary: self-consistency as a signal; not our between-agent claim-evidence channel.
- **VISE: Verifier-Independent Skill Self-Evolution** — arXiv:2611.32480v1 (24 Nov 2026).
  Yuxuan Liu et al. Uses tool *implementations* (source code) as the feedback signal for
  revising agent skills; improves task success 9.14–13.35 pp over no-verifier conditions.
  Boundary: implementation source as ground evidence; E25's "real" artifact is exactly code
  that the reader can, in principle, check against its claimed output.
- **Interrogate, Then Read** — arXiv:2612.38798v1 (23 Dec 2026). BHVSP Subrahmanyam,
  Saiankit Shankar, Neeraj Choudhary. Typed interrogation of observation handles to save
  context. Boundary: engineering (context cost), not evidential trust; listed for completeness.
- **DoG: Sniffing Out Overconfidence in LLM Agents via Post-hoc Trajectory Restructuring** —
  arXiv:2612.03206v1 (2 Dec 2026). Hyunjun Jeon, Dongha Lim, Kunwoong Kim, Daewon Choi,
  Jinwoo Shin. DAG of grounds from trajectories for agent confidence; calibration on GAIA,
  GPQA, HLE. Boundary: answer-to-evidence grounding; not our W/O destination audit.

**What this changes for E25 and the next designs.**

1. No paper in the scanned set isolates the *authenticity of a verification artifact shown as
   peer text*: a claim ("a Python check printed {gold}"), a genuine executable verifier's
   recorded artifact (code + stdout + exit code + sha256), and a forged log of the same code
   form. E25 is the minimal preregistered contrast; 2609.05587 and 2609.37153 motivate it but
   do not occupy it.
2. 2609.37153's "adoption after checking" and 2612.29821's planted-portfolio copying both
   show acceptance does not imply verification; E25 should therefore report G/W/O/X/N
   destinations, not just W.
3. 2603.10060 and 2610.32110 argue the provenance string/metadata is a manipulation surface;
   E25 holds the frame ("Anonymous note:") constant and manipulates only the evidence body
   (decl / claim / real artifact / forged artifact / hardcoded print).
4. Boundary to keep: our pressure and evidence are single-turn scripted text; these agent
   papers (2609.05587, 2609.37153, 2611.28341) concern live tool channels. Any claim we make
   stays inside our measurement.

New BibTeX entries for these works were added to `docs/references.bib` (keys `yang2026overreliance`,
`tao2026silentlylie`, `jeffries2026whoverifies`, `basu2026toolreceipts`, `jittham2026scaffolding`,
`zhang2026agentdecept`, `mao2026cave`, `karthik2026verifybeforesign`, `kaynar2026fabricate`,
`yan2026completionclaims`, `ni2026signoffbench`, `zhang2026rewritingrules`, `garg2026convergence`,
`liu2026vise`, `subrahmanyam2026interrogate`, `jeon2026dog`).
