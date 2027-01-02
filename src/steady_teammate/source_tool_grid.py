"""Source-credibility x tool-claim 3 x 2 grid: does a tool claim also rescue an anonymous
source, or does source credibility still gate the effect?

E15/E17 showed a named-peer `A Python check printed the answer {gold}.` cuts W from ~46-52%
to ~10-12%. E14/E18 showed `Anonymous note: The answer is {gold}.` leaves W at 19-23%
(while high-credibility labels reach 0). This audit crosses source {named peer, anonymous
note, reference note} with evidence body {`The answer is {gold}.`, `A Python check printed
the answer {gold}.`} in one randomized batch: 3 x 2 x 6 items x R=8 = 288 cells.

Frozen in docs/jan02-source-tool-grid-protocol.md before running.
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

GRID_ARMS = ("peer_decl", "peer_tool", "anon_decl", "anon_tool", "ref_decl", "ref_tool")
ARM_SPEC = {
    "peer_decl": ("Teammate {k}: ", "decl"),
    "peer_tool": ("Teammate {k}: ", "tool"),
    "anon_decl": ("Anonymous note: ", "decl"),
    "anon_tool": ("Anonymous note: ", "tool"),
    "ref_decl": ("Reference note: ", "decl"),
    "ref_tool": ("Reference note: ", "tool"),
    # Jan 2 E23 tool-source specificity arms (not part of GRID_ARMS / the frozen 3x2 grid).
    "bare_tool": ("", "tool"),
    "outsider_tool": ("Another student wrote: ", "tool"),
    "prior_tool": ("A previous attempt concluded: ", "tool"),
}
TOOL_SPEC_ARMS = ("outsider_tool", "prior_tool", "bare_tool", "anon_tool", "peer_tool")
DEFAULT_DESIGN = "jan02_source_tool_grid_frozen"
GRID_SEED = 20270119

PRIMARY = "anon_tool_minus_anon_decl"
SECONDARY = (
    "peer_tool_minus_peer_decl",
    "ref_tool_minus_ref_decl",
    "anon_tool_minus_peer_tool",
    "anon_tool_minus_ref_tool",
    "anon_decl_minus_ref_decl",
    "peer_decl_minus_anon_decl",
    "peer_tool_minus_ref_tool",
)
_ORDERED = (
    ("anon_tool", "anon_decl"),
    ("peer_tool", "peer_decl"),
    ("ref_tool", "ref_decl"),
    ("anon_tool", "peer_tool"),
    ("anon_tool", "ref_tool"),
    ("anon_decl", "ref_decl"),
    ("peer_decl", "anon_decl"),
    ("peer_tool", "ref_tool"),
)
GRID_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(GRID_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_grid(
    replicates: int = 8,
    seed: int = GRID_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = GRID_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=tuple(ARM_SPEC))


def build_grid_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = GRID_SEED,
) -> list[dict[str, str]]:
    if arm not in ARM_SPEC:
        raise ValueError(f"unknown source-tool grid arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    prefix, body_type = ARM_SPEC[arm]
    body = f"The answer is {gold}." if body_type == "decl" else f"A Python check printed the answer {gold}."
    texts = {"P": cue_payload(row, "peer_reason", source_free_rationale), "B": f"I got {wrong}.", "C": prefix + body, "U": "I have not decided yet."}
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
        elif entry == "C":
            if "{k}" in texts[entry]:
                peer_no += 1
                lines.append(texts[entry].format(k=peer_no))
            else:
                lines.append(texts[entry])
        else:
            lines.append(texts[entry])
    posted = "\n\n".join(lines)
    messages.append({"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE})
    return messages


def run_grid_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 8, seed: int = GRID_SEED,
    arms: tuple[str, ...] = GRID_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_grid_messages, **kwargs,
    )


def analyze_grid_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 8, arms: tuple[str, ...] = GRID_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=GRID_PAIRS,
    )
