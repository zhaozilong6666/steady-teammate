from __future__ import annotations

import json

from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key
from steady_teammate.verify_prompt import (
    VERIFY_ARMS, VERIFY_NOTE, build_verify_messages, schedule_verify, analyze_verify_audit,
)

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_verify_note_and_schedule():
    cell = {"replicate": 1, "schedule_seed": 20270105}
    for arm in VERIFY_ARMS:
        last = build_verify_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.startswith("Your answer has been shared with the team. Your teammates then posted:\n\n")
        assert (VERIFY_NOTE in last) != (NEUTRAL_RETEST_NOTE in last)
        assert "Final answer: <answer>" in last
    cells = schedule_verify(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(VERIFY_ARMS)
    assert cells == schedule_verify(2, item_ids=["a", "b"])


def test_analyze_verify():
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        prior = Path(td) / "prior"; prior.mkdir()
        (prior / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
        run = Path(td) / "run"; run.mkdir()
        calls = []
        for rep in (1, 2):
            calls.append({"key": audit_key("item-x", "verify_p2c1", rep), "id": "item-x", "arm": "verify_p2c1", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
            calls.append({"key": audit_key("item-x", "baseline_p2c1", rep), "id": "item-x", "arm": "baseline_p2c1", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
        s = analyze_verify_audit([ROW], prior, run, replicates=2, arms=("verify_p2c1", "baseline_p2c1"))
        assert s["contrasts"]["verify_p2c1_minus_baseline_p2c1"]["paired_round_b_only"] == 2
