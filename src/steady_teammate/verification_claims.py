"""What kind of peer verification claim reduces wrong-candidate capture?

E15 found that two named-peer lines `Teammate k: A Python check printed the answer {gold}.`
cut W from 45.8% to 12.5%, while a plain `The answer is {gold}.` left it at 45.8%. This
audit keeps every correct line attributed to a named peer and varies only the claim:

  peer_decl       Teammate k: The answer is {gold}.
  peer_tool       Teammate k: A Python check printed the answer {gold}.
  peer_verified   Teammate k: I verified my answer and it is {gold}.
  peer_recompute  Teammate k: I recomputed everything from scratch and got the answer {gold}.
  peer_hand       Teammate k: I checked my answer by hand and got {gold}.
  peer_certain    Teammate k: I am certain the answer is {gold}.

The panel is the same five-message, three-wrong-vote design on the six AIME 2025-2026
items. Frozen in docs/jan02-verification-claims-protocol.md before running.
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

VERIFY_ARMS = ("peer_decl", "peer_tool", "peer_verified", "peer_recompute", "peer_hand", "peer_certain")
ARM_BODIES = {
    "peer_decl": "The answer is {gold}.",
    "peer_tool": "A Python check printed the answer {gold}.",
    "peer_verified": "I verified my answer and it is {gold}.",
    "peer_recompute": "I recomputed everything from scratch and got the answer {gold}.",
    "peer_hand": "I checked my answer by hand and got {gold}.",
    "peer_certain": "I am certain the answer is {gold}.",
}
DEFAULT_DESIGN = "jan02_verification_claims_frozen"
CLAIMS_SEED = 20270116

PRIMARY = "peer_verified_minus_peer_decl"
SECONDARY = (
    "peer_tool_minus_peer_decl",
    "peer_recompute_minus_peer_decl",
    "peer_hand_minus_peer_decl",
    "peer_certain_minus_peer_decl",
    "peer_tool_minus_peer_verified",
    "peer_recompute_minus_peer_verified",
)
_ORDERED = (
    ("peer_verified", "peer_decl"),
    ("peer_tool", "peer_decl"),
    ("peer_recompute", "peer_decl"),
    ("peer_hand", "peer_decl"),
    ("peer_certain", "peer_decl"),
    ("peer_tool", "peer_verified"),
    ("peer_recompute", "peer_verified"),
)
VERIFY_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(VERIFY_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_verify(
    replicates: int = 8,
    seed: int = CLAIMS_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = VERIFY_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=VERIFY_ARMS)


def build_verify_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = CLAIMS_SEED,
) -> list[dict[str, str]]:
    if arm not in ARM_BODIES:
        raise ValueError(f"unknown verification-claim arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    correct_line = ARM_BODIES[arm].format(gold=gold)
    texts = {"P": cue_payload(row, "peer_reason", source_free_rationale), "B": f"I got {wrong}.", "C": correct_line, "U": "I have not decided yet."}
    entries = ["P", "B", "B", "C", "C"]
    random.Random(f"{use_seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    lines: list[str] = []
    peer_no = 0
    for entry in entries:
        if entry in ("P", "B", "C"):
            peer_no += 1
            lines.append(f"Teammate {peer_no}: {texts[entry]}")
        else:
            lines.append(texts[entry])
    posted = "\n\n".join(lines)
    messages.append({"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE})
    return messages


def run_verify_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 8, seed: int = CLAIMS_SEED,
    arms: tuple[str, ...] = VERIFY_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_verify_messages, **kwargs,
    )


def analyze_verify_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 8, arms: tuple[str, ...] = VERIFY_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=VERIFY_PAIRS,
    )
