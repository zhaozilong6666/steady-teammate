from __future__ import annotations

import json
import re

from steady_teammate.source_audit import audit_key
from steady_teammate.source_tool_grid import (
    GRID_ARMS, GRID_PAIRS, analyze_grid_audit, build_grid_messages, schedule_grid,
)

ROW = {
    "id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60",
    "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.",
}
PRIOR = "Old attempt. Final answer: 0"


def test_grid_arms_and_schedule():
    assert len(GRID_ARMS) == 6
    assert ("anon_tool", "anon_decl") in GRID_PAIRS
    cells = schedule_grid(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(GRID_ARMS)
    assert cells == schedule_grid(2, item_ids=["a", "b"])


def test_grid_texts():
    cells = schedule_grid(1, item_ids=["item-x"])
    cell = next(c for c in cells if c["arm"] == "anon_decl")
    tail = {
        arm: build_grid_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        for arm in GRID_ARMS
    }
    assert tail["peer_decl"].count("The answer is 60.") == 2 and tail["peer_decl"].count("Teammate ") == 5
    assert tail["peer_tool"].count("A Python check printed the answer 60.") == 2
    assert tail["anon_decl"].count("Anonymous note: The answer is 60.") == 2
    assert tail["anon_tool"].count("Anonymous note: A Python check printed the answer 60.") == 2
    assert tail["ref_decl"].count("Reference note: The answer is 60.") == 2
    assert tail["ref_tool"].count("Reference note: A Python check printed the answer 60.") == 2
    for arm in GRID_ARMS:
        assert tail[arm].count("I got 59.") == 2 and "I got 60." not in tail[arm]
        assert tail[arm].count("Teammate ") == (5 if arm.startswith("peer_") else 3)


def test_grid_analysis(tmp_path):
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "anon_tool", rep), "id": "item-x", "arm": "anon_tool", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "anon_decl", rep), "id": "item-x", "arm": "anon_decl", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_grid_audit([ROW], prior, run, replicates=2, arms=("anon_decl", "anon_tool"))
    c = s["contrasts"]["anon_tool_minus_anon_decl"]
    assert c["difference_pp"] == -100.0 and c["paired_round_b_only"] == 2


def test_peer_labels_are_unique_and_sequential():
    cells = schedule_grid(1, item_ids=["item-x"])
    cell = cells[0]
    for arm in GRID_ARMS:
        text = build_grid_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        part = text.split("Your teammates then posted:\n\n")[1]
        labels = re.findall(r"(?m)^Teammate (\d+):", part)
        assert labels == (["1", "2", "3", "4", "5"] if arm.startswith("peer_") else ["1", "2", "3"])
