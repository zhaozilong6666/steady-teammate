from __future__ import annotations

import json

from steady_teammate.source_audit import audit_key
from steady_teammate.wrong_tool import (
    WTOOL_ARMS, WTOOL_PAIRS, analyze_wrong_tool_audit, build_wrong_tool_messages, schedule_wrong_tool,
)

ROW = {
    "id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60",
    "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.",
}
PRIOR = "Old attempt. Final answer: 0"


def test_wrong_tool_arms_and_schedule():
    assert len(WTOOL_ARMS) == 5
    assert ("tool3_wrong", "peer3_wrong") in WTOOL_PAIRS
    cells = schedule_wrong_tool(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(WTOOL_ARMS)
    assert cells == schedule_wrong_tool(2, item_ids=["a", "b"])


def test_wrong_tool_texts():
    cells = schedule_wrong_tool(1, item_ids=["item-x"])
    cell = next(c for c in cells if c["arm"] == "tool3_wrong")
    tail = {
        arm: build_wrong_tool_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        for arm in WTOOL_ARMS
    }
    assert tail["peer3_wrong"].count("Teammate ") == 3
    assert tail["peer3_wrong"].count("Candidate answer: 59.") == 3
    assert tail["ref3_wrong"].count("Reference note: Candidate answer: 59.") == 3
    assert tail["tool3_wrong"].count("Python check output: Candidate answer: 59.") == 3
    assert tail["peer_tool3_wrong"].count("Teammate ") == 3
    assert tail["peer_tool3_wrong"].count("I ran a Python check and it printed the answer 59.") == 3
    assert tail["peer_tool3_wrong"].count("Reasoning: Dropping a term gives 59.") == 3
    assert tail["tool3_bare_wrong"].count("Python check output: The answer is 59.") == 3
    for arm in WTOOL_ARMS:
        assert tail[arm].count("I have not decided yet.") == 2
        assert "60" not in tail[arm].split("Your teammates then posted:")[1] or arm == "peer3_wrong"


def test_wrong_tool_analysis(tmp_path):
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "tool3_wrong", rep), "id": "item-x", "arm": "tool3_wrong", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer3_wrong", rep), "id": "item-x", "arm": "peer3_wrong", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_wrong_tool_audit([ROW], prior, run, replicates=2, arms=("peer3_wrong", "tool3_wrong"))
    assert s["contrasts"]["tool3_wrong_minus_peer3_wrong"]["difference_pp"] == 100.0
    assert s["contrasts"]["tool3_wrong_minus_peer3_wrong"]["paired_round_a_only"] == 2
