from __future__ import annotations

import json

from steady_teammate.correct_evidence import (
    ARM_ENTRIES, FORMAT_ARMS, FORMAT_PAIRS, analyze_format_audit, build_format_messages, schedule_format,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.", "helpful_evidence": "Adding the two triangles gives 60."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_format_messages():
    cell = {"replicate": 1, "schedule_seed": 20270108}
    for arm in FORMAT_ARMS:
        assert len(ARM_ENTRIES[arm]) == 5
        last = build_format_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 59.") == 2
        assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
    help_peer = build_format_messages(ROW, "peer2_help", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert help_peer.count("Candidate answer: 60. Reasoning: Adding the two triangles gives 60.") == 2
    assert "Reference note: Candidate answer: 60." not in help_peer
    help_ref = build_format_messages(ROW, "ref2_help", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert help_ref.count("Reference note: Candidate answer: 60. Reasoning: Adding the two triangles gives 60.") == 2
    assert "Teammate 4:" not in help_ref
    one = build_format_messages(ROW, "peer1_help", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert one.count("Candidate answer: 60. Reasoning: Adding the two triangles gives 60.") == 1
    assert "I have not decided yet." in one


def test_schedule_and_analysis(tmp_path):
    cells = schedule_format(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(FORMAT_ARMS)
    assert cells == schedule_format(2, item_ids=["a", "b"])
    assert ("peer2_help", "peer2_gold") in FORMAT_PAIRS
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer2_help", rep), "id": "item-x", "arm": "peer2_help", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer2_gold", rep), "id": "item-x", "arm": "peer2_gold", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_format_audit([ROW], prior, run, replicates=2, arms=("peer2_help", "peer2_gold"))
    assert s["contrasts"]["peer2_help_minus_peer2_gold"]["paired_round_b_only"] == 2
