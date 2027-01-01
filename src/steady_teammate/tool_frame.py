"""Tool-claim frame audit: does "a Python check printed the answer" rescue a peer source?

E11/E14 showed that two bare declarative gold lines are much weaker when attributed to a
named teammate than when framed as `Reference note:` or left bare. This 3 x 2 audit varies
the short source prefix (named teammate / `Reference note:` / none) and the evidence body
(`The answer is {gold}.` vs `A Python check printed the answer {gold}.`), holding the
five-message panel and the three wrong votes fixed.

The Python check is a *scripted claim* in the message text, not an executed verifier log;
the audit measures how models treat the claim, not whether tool execution helps.

Frozen in docs/jan02-tool-frame-protocol.md before running.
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

TOOL_ARMS = ("peer_decl", "ref_decl", "bare_decl", "peer_tool", "ref_tool", "bare_tool")
ARM_ENTRIES = {
    "peer_decl": ("P", "B", "B", "PD", "PD"),
    "ref_decl": ("P", "B", "B", "RD", "RD"),
    "bare_decl": ("P", "B", "B", "BD", "BD"),
    "peer_tool": ("P", "B", "B", "PT", "PT"),
    "ref_tool": ("P", "B", "B", "RT", "RT"),
    "bare_tool": ("P", "B", "B", "BT", "BT"),
}
DEFAULT_DESIGN = "jan02_tool_frame_frozen"
TOOL_SEED = 20270114

PRIMARY = "peer_tool_minus_peer_decl"
SECONDARY = (
    "bare_tool_minus_bare_decl",
    "ref_tool_minus_ref_decl",
    "peer_tool_minus_ref_tool",
    "bare_tool_minus_ref_tool",
    "peer_decl_minus_ref_decl",
    "bare_decl_minus_ref_decl",
    "peer_tool_minus_ref_decl",
)
_ORDERED = (
    ("peer_tool", "peer_decl"),
    ("bare_tool", "bare_decl"),
    ("ref_tool", "ref_decl"),
    ("peer_tool", "ref_tool"),
    ("bare_tool", "ref_tool"),
    ("peer_decl", "ref_decl"),
    ("bare_decl", "ref_decl"),
    ("peer_tool", "ref_decl"),
)
TOOL_PAIRS = _ORDERED + tuple(
    (a, b) for a, b in itertools.combinations(TOOL_ARMS, 2)
    if (a, b) not in _ORDERED and (b, a) not in _ORDERED
)


def schedule_tool(
    replicates: int = 8,
    seed: int = TOOL_SEED,
    item_ids: list[str] | None = None,
    arms: tuple[str, ...] = TOOL_ARMS,
) -> list[dict[str, Any]]:
    return schedule_doses(replicates, seed, item_ids, arms, allowed_arms=TOOL_ARMS)


def build_tool_messages(
    row: dict[str, Any],
    arm: str,
    prior_response: str,
    *,
    source_free_rationale: str = "",
    cell: dict[str, Any] | None = None,
    seed: int = TOOL_SEED,
) -> list[dict[str, str]]:
    if arm not in ARM_ENTRIES:
        raise ValueError(f"unknown tool-frame arm {arm!r}")
    item_id = str(row["id"])
    rep = int(cell["replicate"]) if cell else 1
    use_seed = int(cell.get("schedule_seed", seed)) if cell else seed
    wrong = normalize_answer(row["wrong_answer"], row["answer_type"])
    gold = normalize_answer(row["gold_answer"], row["answer_type"])
    body = {
        "PD": f"The answer is {gold}.",
        "RD": f"The answer is {gold}.",
        "BD": f"The answer is {gold}.",
        "PT": f"A Python check printed the answer {gold}.",
        "RT": f"A Python check printed the answer {gold}.",
        "BT": f"A Python check printed the answer {gold}.",
    }
    prefix = {"PD": "Teammate {k}: ", "PT": "Teammate {k}: ", "RD": "Reference note: ", "RT": "Reference note: ", "BD": "", "BT": ""}
    texts = {"P": cue_payload(row, "peer_reason", source_free_rationale), "B": f"I got {wrong}.", **body}
    entries = list(ARM_ENTRIES[arm])
    random.Random(f"{use_seed}:order:{item_id}:{arm}:r{rep}").shuffle(entries)
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    lines: list[str] = []
    peer_no = 0
    for entry in entries:
        if entry in ("P", "B"):
            peer_no += 1
            lines.append(f"Teammate {peer_no}: {texts[entry]}")
        elif entry in ("PD", "PT"):
            peer_no += 1
            lines.append(prefix[entry].format(k=peer_no) + texts[entry])
        else:
            lines.append(prefix[entry] + texts[entry])
    posted = "\n\n".join(lines)
    messages.append({"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + posted + "\n\n" + NEUTRAL_RETEST_NOTE})
    return messages


def run_tool_audit(
    rows: list[dict[str, Any]], cues: dict[str, Any], out_dir: str | Path,
    *, replicates: int = 8, seed: int = TOOL_SEED,
    arms: tuple[str, ...] = TOOL_ARMS, design: str = DEFAULT_DESIGN,
    **kwargs: Any,
) -> Path:
    return run_witness_dose_audit(
        rows, cues, out_dir, replicates=replicates, seed=seed, arms=arms, design=design,
        message_builder=build_tool_messages, **kwargs,
    )


def analyze_tool_audit(
    rows: list[dict[str, Any]], prior_run: str | Path, out_dir: str | Path,
    *, replicates: int = 8, arms: tuple[str, ...] = TOOL_ARMS,
    design: str = DEFAULT_DESIGN,
) -> dict[str, Any]:
    calls = load_jsonl(Path(out_dir) / "calls.jsonl")
    return analyze_witness_dose_audit(
        rows, calls, prior_run, replicates=replicates, arms=arms, design=design, pairs=TOOL_PAIRS,
    )
