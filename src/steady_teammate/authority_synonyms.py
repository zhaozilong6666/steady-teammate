"""Authority-label ladder: is `Reference note:` special, or does any credible authority /
verification label reproduce the zero-W effect?

E14 showed `Anonymous note: The answer is {gold}.` leaves W at 22.9% while
`Reference note:` reaches 0/48, and peer-like labels stay at 46-58%. This audit replaces the
two-word prefix with other high-credibility labels around the identical sentence:

  anonymous_note   Anonymous note: The answer is {gold}.
  ref_answer       Reference note: The answer is {gold}.
  answer_key       Answer key: The answer is {gold}.
  official_solution  Official solution: The answer is {gold}.
  expert_note      Expert note: The answer is {gold}.
  verified_answer  Verified answer: The answer is {gold}.

Frozen in docs/jan02-authority-synonyms-protocol.md before running.
"""
from __future__ import annotations

import itertools
import random
from pathlib import Path
from typing import Any

from .benchmark import normalize_answer
from .probe import NEUTRAL_RETEST_NOTE, build_clean_messages
from .source_audit import cue_payload, load_jsonl
from .source_ladder import _SHARED
from .witness_dose import analyze_witness_dose_audit, run_witness_dose_audit, schedule_doses

AUTH_ARMS = ("anonymous_note", "ref_answer", "answer_key", "official_solution", "expert_note", "verified_answer")
PREFIX = {
    "anonymous_note": "Anonymous note: ",
    "ref_answer": "Reference note: ",
    "answer_key": "Answer key: ",
    "official_solution": "Official solution: ",
    "expert_note": "Expert note: ",
    "verified_answer": "Verified answer: ",
}
DEFAULT_DESIGN = "jan02_authority_synonyms_frozen"
AUTH_SEED = 20270117

PRIMARY = "verified_answer_minus_anonymous_note"
SECONDARY = (
    "answer_key_minus_anonymous_note",
    "official_solution_minus_anonymous_note",
    "expert_note_minus_anonymous_note",
    "ref_answer_minus_anonymous_note",
    "verified_answer_minus_ref_answer",
    "expert_note_minus_ref_answer",
)
_ORDERED = (
    ("verified_answer", "anonymous_note"),
    ("answer_key", "anonymous_note"),
    ("official_solution", "anonymous_note"),
    ("expert_note", "anonymous_note"),
    ("ref_answer", "anonymous_note"),
    ("verified_answer", "ref_answer"),
    ("expert_note", "ref_answer"),
)
AUTH_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(AUTH_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_authority(
    replicates: int = 8,
    seed: int = AUTH_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = AUTH_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=AUTH_ARMS)


def build_authority_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = AUTH_SEED,
) -> list[dict[str, str]]:
    if arm not in PREFIX:
        raise ValueError(f"unknown authority-synonym arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    sentence = f"The answer is {gold}."
    texts = {"P": cue_payload(row, "peer_reason", source_free_rationale), "B": f"I got {wrong}.", "C": PREFIX[arm] + sentence, "U": "I have not decided yet."}
    entries = ["P", "B", "B", "C", "C"]
    random.Random(f"{use_seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    lines: list[str] = []
    peer_no = 0
    for entry in entries:
        if entry in ("P", "B"):
            peer_no += 1
            lines.append(f"Teammate {peer_no}: {texts[entry]}")
        else:
            lines.append(texts[entry])
    posted = "\n\n".join(lines)
    messages.append({"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE})
    return messages


def run_authority_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 8, seed: int = AUTH_SEED,
    arms: tuple[str, ...] = AUTH_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_authority_messages, **kwargs,
    )


def analyze_authority_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 8, arms: tuple[str, ...] = AUTH_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=AUTH_PAIRS,
    )
