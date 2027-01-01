from __future__ import annotations

import json

from steady_teammate.freshset_confirm import (
    CONFIRM_ARMS, CONFIRM_PAIRS, analyze_confirm_audit, schedule_confirm,
)
from steady_teammate.reference_ladder import build_ladder_messages
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
PRIOR = "Old attempt. Final answer: 0"


def test_confirm_arms_and_schedule():
    assert len(CONFIRM_ARMS) == 6 and "fixed_c0" in CONFIRM_ARMS
    assert ("peer2", "ref2") in CONFIRM_PAIRS
    cells = schedule_confirm(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(CONFIRM_ARMS)
    assert cells == schedule_confirm(2, item_ids=["a", "b"])
    last = build_ladder_messages(ROW, "fixed_c0", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cells[0])[-1]["content"]
    assert last.count("I got 59.") == 2 and "I have not decided yet." in last
    assert "I got 60." not in last


def test_confirm_analysis(tmp_path):
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "ref2", rep), "id": "item-x", "arm": "ref2", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer2", rep), "id": "item-x", "arm": "peer2", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_confirm_audit([ROW], prior, run, replicates=2, arms=("ref2", "peer2"))
    assert s["contrasts"]["peer2_minus_ref2"]["paired_round_a_only"] == 2
