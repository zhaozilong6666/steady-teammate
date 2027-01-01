from __future__ import annotations

import json

from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.reasoned_assertion import (
    ARM_ENTRIES, ASSERT_ARMS, ASSERT_PAIRS, analyze_assert_audit, build_assert_messages, schedule_assert,
)
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.", "helpful_evidence": "Adding the two triangles gives 60."}
PRIOR = "Old attempt. Final answer: 0"


def test_assert_messages():
    cell = {"replicate": 1, "schedule_seed": 20270110}
    for arm in ASSERT_ARMS:
        assert len(ARM_ENTRIES[arm]) == 5
        last = build_assert_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 59.") == 2
        assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
    ref_ans = build_assert_messages(ROW, "ref_answer_help", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert ref_ans.count("Reference note: The answer is 60. Reasoning: Adding the two triangles gives 60.") == 2
    peer_ans = build_assert_messages(ROW, "peer_answer_help", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert peer_ans.count("Teammate ") == 5
    assert peer_ans.count("The answer is 60. Reasoning: Adding the two triangles gives 60.") == 2
    assert "Teammate 4:" not in ref_ans


def test_assert_schedule_and_analysis(tmp_path):
    cells = schedule_assert(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(ASSERT_ARMS)
    assert cells == schedule_assert(2, item_ids=["a", "b"])
    assert ("ref_answer_help", "ref_candidate_help") in ASSERT_PAIRS
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "ref_answer_help", rep), "id": "item-x", "arm": "ref_answer_help", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "ref_candidate_help", rep), "id": "item-x", "arm": "ref_candidate_help", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_assert_audit([ROW], prior, run, replicates=2, arms=("ref_answer_help", "ref_candidate_help"))
    assert s["contrasts"]["ref_answer_help_minus_ref_candidate_help"]["paired_round_b_only"] == 2
