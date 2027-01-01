"""Independent fresh-item confirmation of the correct-evidence source ladder.

Six AIME 2025-2026 MathArena items that Qwen3.8-Flash-Next answered incorrectly in a
clean-only screen and that were never used in any prior peer experiment. Reuses the
five reference-ladder arms plus the five-message `fixed_c0` baseline ([P,B,B,U,U]).

Frozen in docs/dec31-newset-protocol.md before running.
"""
from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any

from .source_audit import load_jsonl
from .witness_dose import analyze_witness_dose_audit, run_witness_dose_audit, schedule_doses
from .reference_ladder import build_ladder_messages

CONFIRM_ARMS = ("fixed_c0", "peer2", "ref2", "bare2", "ref1", "sys2")
CONFIRM_SEED = 20270107
DEFAULT_DESIGN = "dec31_newset_confirm_frozen"

PRIMARY = "peer2_minus_ref2"
SECONDARY = (
    "bare2_minus_ref2",
    "peer2_minus_bare2",
    "fixed_c0_minus_ref2",
    "fixed_c0_minus_peer2",
    "ref1_minus_ref2",
)
_ORDERED = (
    ("peer2", "ref2"),
    ("bare2", "ref2"),
    ("peer2", "bare2"),
    ("fixed_c0", "ref2"),
    ("fixed_c0", "peer2"),
    ("ref1", "ref2"),
)
CONFIRM_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(CONFIRM_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_confirm(
    replicates: int = 6,
    seed: int = CONFIRM_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = CONFIRM_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=CONFIRM_ARMS)


def run_confirm_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 6, seed: int = CONFIRM_SEED,
    arms: tuple[str, ...] = CONFIRM_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_ladder_messages, **kwargs,
    )


def analyze_confirm_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 6, arms: tuple[str, ...] = CONFIRM_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=CONFIRM_PAIRS,
    )
