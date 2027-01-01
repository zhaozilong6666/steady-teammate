from __future__ import annotations

import json

from steady_teammate.fixed_wrong_dose import (
    ARM_ENTRIES, FIXED_ARMS, build_fixed_messages, schedule_fixed, analyze_fixed_audit,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_fixed_wrong_counts():
    for arm in FIXED_ARMS:
        entries = ARM_ENTRIES[arm]
        assert len(entries) == 5
        assert entries.count("P") + entries.count("B") == 3
        assert entries.count("P") == 1 and entries.count("B") == 2


def test_fixed_messages():
    cell = {"replicate": 1, "schedule_seed": 20270104}
    for arm in FIXED_ARMS:
        last = build_fixed_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 59.") == 2
        assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
        expected_peers = 3 if arm == "ref_c2" else 5
        assert sum(f"Teammate {i}: " in last for i in range(1, 6)) == expected_peers
    last = build_fixed_messages(ROW, "ref_c2", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
    assert last.count("Reference note: the answer is 60.") == 2
    assert last.count("I got 60.") == 0
    assert "Teammate 4:" not in last


def test_schedule_and_analysis():
    cells = schedule_fixed(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(FIXED_ARMS)
    assert cells == schedule_fixed(2, item_ids=["a", "b"])
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        prior = Path(td) / "prior"; prior.mkdir()
        (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
        run = Path(td) / "run"; run.mkdir()
        calls = []
        for rep in (1, 2):
            calls.append({"key": audit_key("item-x", "fixed_c2", rep), "id": "item-x", "arm": "fixed_c2", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
            calls.append({"key": audit_key("item-x", "fixed_c1", rep), "id": "item-x", "arm": "fixed_c1", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
        s = analyze_fixed_audit([ROW], prior, run, replicates=2, arms=("fixed_c2", "fixed_c1"))
        assert s["contrasts"]["fixed_c2_minus_fixed_c1"]["paired_round_b_only"] == 2
