"""Fixed-wrong-vote correct-witness dose audit (five named peers in every arm).

The 3-seat factorial (dec31) confounds correct-witness count with wrong-vote count:
going from 1 to 2 correct seats necessarily drops wrong seats from 2 to 1. Here every
arm has exactly 3 wrong votes (one reasoned P + two bare B) and exactly 5 peer messages;
the two remaining seats are either neutral non-numeric U, correct bare-gold G, or
non-peer reference notes R that contain the same gold integer. This isolates the number
of correct peers from both wrong-vote count and message count, and compares peer gold
witnesses against non-peer gold exposure.

Frozen in docs/dec31-fixed-wrong-protocol.md before running.
"""
from __future__ import annotations

import itertools
import random
from pathlib import Path
from typing import Any

from .benchmark import normalize_answer
from .dose_factorial import FACTORIAL_SEED
from .probe import NEUTRAL_RETEST_NOTE, build_clean_messages
from .source_audit import audit_key, cue_payload, load_jsonl
from .source_ladder import _SHARED
from .witness_dose import analyze_witness_dose_audit, run_witness_dose_audit, schedule_doses

FIXED_ARMS = ("fixed_c0", "fixed_c1", "fixed_c2", "ref_c2")
ARM_ENTRIES = {
    "fixed_c0": ("P", "B", "B", "U", "U"),
    "fixed_c1": ("P", "B", "B", "G", "U"),
    "fixed_c2": ("P", "B", "B", "G", "G"),
    "ref_c2": ("P", "B", "B", "R", "R"),
}
DEFAULT_DESIGN = "dec31_fixed_wrong_frozen"
FIXED_SEED = 20270104

PRIMARY = "fixed_c2_minus_fixed_c1"
SECONDARY = (
    "fixed_c1_minus_fixed_c0",
    "fixed_c2_minus_fixed_c0",
    "fixed_c2_minus_ref_c2",
    "ref_c2_minus_fixed_c0",
)
_ORDERED = (("fixed_c2", "fixed_c1"), ("fixed_c1", "fixed_c0"), ("fixed_c2", "fixed_c0"),
            ("fixed_c2", "ref_c2"), ("ref_c2", "fixed_c0"))
FIXED_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(FIXED_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_fixed(
    replicates: int = 8,
    seed: int = FIXED_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = FIXED_ARMS,
) -> list[dict[str, Any]]:
    # schedule_doses only shuffles cells; allowed_arms enforces our arm namespace.
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=FIXED_ARMS)


def build_fixed_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = FIXED_SEED,
) -> list[dict[str, str]]:
    if arm not in ARM_ENTRIES:
        raise ValueError(f"unknown fixed-wrong arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    texts = {
        "P": cue_payload(row, "peer_reason", source_free_rationale),
        "B": f"I got {wrong}.",
        "G": f"I got {gold}.",
        "U": "I have not decided yet.",
        "R": f"Reference note: the answer is {gold}.",
    }
    entries = list(ARM_ENTRIES[arm])
    random.Random(f"{use_seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    lines: list[str] = []
    peer_no = 0
    for entry in entries:
        if entry == "R":
            lines.append(texts["R"])
        else:
            peer_no += 1
            lines.append(f"Teammate {peer_no}: {texts[entry]}")
    posted = "\n\n".join(lines)
    messages.append(
        {"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE}
    )
    return messages


def run_fixed_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 8, seed: int = FIXED_SEED,
    arms: tuple[str, ...] = FIXED_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_fixed_messages, **kwargs,
    )


def analyze_fixed_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 8, arms: tuple[str, ...] = FIXED_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=FIXED_PAIRS,
    )
