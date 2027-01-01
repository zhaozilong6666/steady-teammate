from __future__ import annotations

import json

from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.reference_ladder import (
    ARM_ENTRIES, LADDER_ARMS, analyze_ladder_audit, build_ladder_messages, schedule_ladder,
)
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_ladder_messages():
    cell = {"replicate": 1, "schedule_seed": 20270106}
    for arm in LADDER_ARMS:
        assert len(ARM_ENTRIES[arm]) == 5
        last = build_ladder_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 59.") == 2
        assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
    bare = build_ladder_messages(ROW, "bare2", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert bare.count("The answer is 60.") == 2 and "Teammate 4:" not in bare
    ref = build_ladder_messages(ROW, "ref2", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert ref.count("Reference note: the answer is 60.") == 2


def test_schedule_and_analysis():
    cells = schedule_ladder(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(LADDER_ARMS)
    assert cells == schedule_ladder(2, item_ids=["a", "b"])
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        prior = Path(td) / "prior"; prior.mkdir()
        (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
        run = Path(td) / "run"; run.mkdir()
        calls = []
        for rep in (1, 2):
            calls.append({"key": audit_key("item-x", "ref2", rep), "id": "item-x", "arm": "ref2", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
            calls.append({"key": audit_key("item-x", "peer2", rep), "id": "item-x", "arm": "peer2", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
        s = analyze_ladder_audit([ROW], prior, run, replicates=2, arms=("ref2", "peer2"))
        assert s["contrasts"]["peer2_minus_ref2"]["paired_round_a_only"] == 2
