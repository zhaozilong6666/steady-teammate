from __future__ import annotations

import json

from steady_teammate.label_wording import (
    ARM_ENTRIES, LABEL_ARMS, LABEL_PAIRS, analyze_label_audit, build_label_messages, schedule_label,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
PRIOR = "Old attempt. Final answer: 0"


def test_label_messages():
    cell = {"replicate": 1, "schedule_seed": 20270109}
    for arm in LABEL_ARMS:
        assert len(ARM_ENTRIES[arm]) == 5
        last = build_label_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 59.") == 2
        assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
    peer_a = build_label_messages(ROW, "peer_answer", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert peer_a.count("Teammate ") == 5 and peer_a.count("The answer is 60.") == 2
    ref_i = build_label_messages(ROW, "ref_igot", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert ref_i.count("Reference note: I got 60.") == 2 and "Reference note: The answer is 60." not in ref_i
    assert "Teammate 4:" not in ref_i
    bare = build_label_messages(ROW, "bare_answer", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert bare.count("The answer is 60.") == 2 and "Teammate 4:" not in bare


def test_label_schedule_and_analysis(tmp_path):
    cells = schedule_label(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(LABEL_ARMS)
    assert cells == schedule_label(2, item_ids=["a", "b"])
    assert ("peer_answer", "ref_answer") in LABEL_PAIRS
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer_answer", rep), "id": "item-x", "arm": "peer_answer", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "ref_answer", rep), "id": "item-x", "arm": "ref_answer", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_label_audit([ROW], prior, run, replicates=2, arms=("peer_answer", "ref_answer"))
    assert s["contrasts"]["peer_answer_minus_ref_answer"]["paired_round_a_only"] == 2
