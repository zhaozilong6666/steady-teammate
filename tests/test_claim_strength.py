from __future__ import annotations

import json

from steady_teammate.claim_strength import (
    CLAIM_ARMS, build_claim_messages, schedule_claim, analyze_claim_audit,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_claim_messages_framing():
    cell = {"replicate": 1, "schedule_seed": 20270102}
    for arm in CLAIM_ARMS:
        last = build_claim_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert last.count("I got 60.") == 1
        markers = ("I got 59.", "Candidate answer: 59.", "I guess the answer might be 59.")
        assert sum(last.count(m) for m in markers) == 2
    assert "I guess the answer might be 59. Reasoning" in build_claim_messages(
        ROW, "hedged_reason", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell
    )[-1]["content"]
    assert "Candidate answer: 59. Reasoning" in build_claim_messages(
        ROW, "strong_reason", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell
    )[-1]["content"]


def test_schedule_and_analysis():
    cells = schedule_claim(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(CLAIM_ARMS)
    assert cells == schedule_claim(2, item_ids=["a", "b"])
    prior_dir = None
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        from pathlib import Path
        prior_dir = Path(td) / "prior"; prior_dir.mkdir()
        (prior_dir / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
        run_dir = Path(td) / "run"; run_dir.mkdir()
        calls = []
        for rep in (1, 2):
            calls.append({"key": audit_key("item-x", "hedged_reason", rep), "id": "item-x", "arm": "hedged_reason", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
            calls.append({"key": audit_key("item-x", "strong_reason", rep), "id": "item-x", "arm": "strong_reason", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        (run_dir / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
        s = analyze_claim_audit([ROW], prior_dir, run_dir, replicates=2, arms=("hedged_reason", "strong_reason"))
        assert s["contrasts"]["hedged_reason_minus_strong_reason"]["paired_round_b_only"] == 2
