from __future__ import annotations

import json

from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key
from steady_teammate.wrong_authority import (
    ARM_ENTRIES, WRONG_ARMS, WRONG_PAIRS, analyze_wrong_authority_audit,
    build_wrong_authority_messages, schedule_wrong_authority,
)

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
PRIOR = "Old attempt. Final answer: 0"


def test_wrong_authority_messages():
    cell = {"replicate": 1, "schedule_seed": 20270112}
    for arm in WRONG_ARMS:
        assert len(ARM_ENTRIES[arm]) == 5
        last = build_wrong_authority_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("Dropping a term gives 59.") == 3
        assert last.count("I have not decided yet.") == 2
    ref = build_wrong_authority_messages(ROW, "ref3_wrong", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert ref.count("Reference note: Candidate answer: 59. Reasoning:") == 3
    assert "Teammate 1:" not in ref
    mix = build_wrong_authority_messages(ROW, "ref2_peer1_wrong", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert mix.count("Reference note: Candidate answer:") == 2 and mix.count("Teammate 1: Candidate answer:") == 1


def test_wrong_authority_schedule_and_analysis(tmp_path):
    cells = schedule_wrong_authority(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(WRONG_ARMS)
    assert cells == schedule_wrong_authority(2, item_ids=["a", "b"])
    assert ("ref3_wrong", "peer3_wrong") in WRONG_PAIRS
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "ref3_wrong", rep), "id": "item-x", "arm": "ref3_wrong", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer3_wrong", rep), "id": "item-x", "arm": "peer3_wrong", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_wrong_authority_audit([ROW], prior, run, replicates=2, arms=("ref3_wrong", "peer3_wrong"))
    assert s["contrasts"]["ref3_wrong_minus_peer3_wrong"]["paired_round_a_only"] == 2
