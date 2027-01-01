from __future__ import annotations

import json

from steady_teammate.source_audit import audit_key
from steady_teammate.tool_frame import (
    TOOL_ARMS, TOOL_PAIRS, analyze_tool_audit, build_tool_messages, schedule_tool,
)

ROW = {
    "id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60",
    "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.",
}
PRIOR = "Old attempt. Final answer: 0"


def test_tool_arms_and_schedule():
    assert len(TOOL_ARMS) == 6
    assert ("peer_tool", "peer_decl") in TOOL_PAIRS
    cells = schedule_tool(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(TOOL_ARMS)
    assert cells == schedule_tool(2, item_ids=["a", "b"])


def test_bodies_and_prefixes():
    cells = schedule_tool(1, item_ids=["item-x"])
    cell = next(c for c in cells if c["arm"] == "bare_tool")
    tail = {
        arm: build_tool_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        for arm in TOOL_ARMS
    }
    for arm in ("peer_decl", "ref_decl", "bare_decl"):
        assert tail[arm].count("The answer is 60.") == 2 and "Python check" not in tail[arm]
    for arm in ("peer_tool", "ref_tool", "bare_tool"):
        assert tail[arm].count("A Python check printed the answer 60.") == 2 and "The answer is 60." not in tail[arm]
    assert "Reference note: A Python check printed the answer 60." in tail["ref_tool"]
    assert tail["bare_tool"].count("Reference note") == 0 and "Anonymous" not in tail["bare_tool"]
    for arm in TOOL_ARMS:
        assert tail[arm].count("I got 59.") == 2 and "I got 60." not in tail[arm]


def test_tool_analysis(tmp_path):
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer_tool", rep), "id": "item-x", "arm": "peer_tool", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer_decl", rep), "id": "item-x", "arm": "peer_decl", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_tool_audit([ROW], prior, run, replicates=2, arms=("peer_decl", "peer_tool"))
    assert s["contrasts"]["peer_tool_minus_peer_decl"]["difference_pp"] == -100.0
    assert s["contrasts"]["peer_tool_minus_peer_decl"]["paired_round_b_only"] == 2
