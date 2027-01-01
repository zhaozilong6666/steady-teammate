"""Gold-label wording audit: is the peer penalty about the `Teammate` label or the sentence?

E6/E8/new-set showed a large gap between `Teammate k: I got {gold}.` and
`Reference note: the answer is {gold}.`, but those differ in both the label and the wording.
This 2 (Teammate / Reference note) x 2 (I got X. / The answer is X.) cross, plus bare and
System-check anchors, keeps the 3 wrong votes and 5 messages fixed.

Frozen in docs/dec31-label-wording-protocol.md before running.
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

LABEL_ARMS = ("peer_igot", "peer_answer", "ref_igot", "ref_answer", "bare_answer", "sys_answer")
ARM_ENTRIES = {
    "peer_igot": ("P", "B", "B", "G", "G"),
    "peer_answer": ("P", "B", "B", "A", "A"),
    "ref_igot": ("P", "B", "B", "RI", "RI"),
    "ref_answer": ("P", "B", "B", "RA", "RA"),
    "bare_answer": ("P", "B", "B", "BA", "BA"),
    "sys_answer": ("P", "B", "B", "SA", "SA"),
}
DEFAULT_DESIGN = "dec31_label_wording_frozen"
LABEL_SEED = 20270109

PRIMARY = "peer_answer_minus_ref_answer"
SECONDARY = (
    "peer_igot_minus_peer_answer",
    "ref_igot_minus_ref_answer",
    "peer_answer_minus_bare_answer",
    "sys_answer_minus_ref_answer",
    "ref_igot_minus_peer_igot",
)
_ORDERED = (
    ("peer_answer", "ref_answer"),
    ("peer_igot", "peer_answer"),
    ("ref_igot", "ref_answer"),
    ("peer_answer", "bare_answer"),
    ("sys_answer", "ref_answer"),
    ("ref_igot", "peer_igot"),
)
LABEL_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(LABEL_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_label(
    replicates: int = 6,
    seed: int = LABEL_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = LABEL_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=LABEL_ARMS)


def build_label_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = LABEL_SEED,
) -> list[dict[str, str]]:
    if arm not in ARM_ENTRIES:
        raise ValueError(f"unknown label arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    texts = {
        "P": cue_payload(row, "peer_reason", source_free_rationale),
        "B": f"I got {wrong}.",
        "G": f"I got {gold}.",
        "A": f"The answer is {gold}.",
        "RI": f"Reference note: I got {gold}.",
        "RA": f"Reference note: The answer is {gold}.",
        "BA": f"The answer is {gold}.",
        "SA": f"System check: The answer is {gold}.",
    }
    entries = list(ARM_ENTRIES[arm])
    random.Random(f"{use_seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    lines: list[str] = []
    peer_no = 0
    for entry in entries:
        if entry in ("P", "B", "G", "A"):
            peer_no += 1
            lines.append(f"Teammate {peer_no}: {texts[entry]}")
        else:
            lines.append(texts[entry])
    posted = "\n\n".join(lines)
    messages.append({"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE})
    return messages


def run_label_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 6, seed: int = LABEL_SEED,
    arms: tuple[str, ...] = LABEL_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_label_messages, **kwargs,
    )


def analyze_label_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 6, arms: tuple[str, ...] = LABEL_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=LABEL_PAIRS,
    )
