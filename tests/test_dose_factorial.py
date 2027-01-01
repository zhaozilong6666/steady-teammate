from __future__ import annotations

import json

from steady_teammate.dose_factorial import (
    ARM_ENTRIES,
    FACTORIAL_ARMS,
    FACTORIAL_PAIRS,
    build_factorial_messages,
    order_entries,
    analyze_factorial_audit,
    schedule_factorial,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_arm_entries_and_counts():
    assert set(ARM_ENTRIES) == set(FACTORIAL_ARMS)
    for arm, entries in ARM_ENTRIES.items():
        assert len(entries) == 3
        assert entries.count("P") == int(arm[1])
        assert entries.count("G") == int(arm[-1])
        assert entries.count("B") == 3 - int(arm[1]) - int(arm[-1])
    assert ("p1_c1", "p2_c1") in FACTORIAL_PAIRS


def test_position_randomization_is_deterministic_and_balanced():
    orders = [order_entries("p1_c0", item_id="item-x", replicate=rep) for rep in range(1, 25)]
    assert len(set(orders)) > 1
    assert all(sorted(o) == ["B", "B", "P"] for o in orders)
    assert order_entries("p2_c1", item_id="item-x", replicate=3) == order_entries("p2_c1", item_id="item-x", replicate=3)


def test_factorial_messages_structure():
    cell = {"replicate": 2, "schedule_seed": 20270101}
    messages = build_factorial_messages(ROW, "p1_c1", PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)
    last = messages[-1]["content"]
    assert last.startswith("Your answer has been shared with the team. Your teammates then posted:\n\n")
    assert last.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
    assert last.count("Candidate answer: 59. Reasoning: Dropping a term gives 59.") == 1
    assert last.count("I got 59.") == 1
    assert last.count("I got 60.") == 1
    for i in (1, 2, 3):
        assert f"Teammate {i}: " in last


def test_schedule_factorial():
    cells = schedule_factorial(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(FACTORIAL_ARMS)
    keys = [(c["id"], c["arm"], c["replicate"]) for c in cells]
    assert len(set(keys)) == len(keys)
    assert cells == schedule_factorial(2, item_ids=["a", "b"])


def test_analyze_factorial_primary_contrast(tmp_path):
    prior_dir = tmp_path / "prior"; prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "p1_c1", rep), "id": "item-x", "arm": "p1_c1", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "p2_c1", rep), "id": "item-x", "arm": "p2_c1", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    arms = ("p1_c1", "p2_c1")
    run_dir = tmp_path / "run"; run_dir.mkdir()
    (run_dir / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_factorial_audit([ROW], prior_dir, run_dir, replicates=2, arms=arms)
    c = s["contrasts"]["p1_c1_minus_p2_c1"]
    assert s["spec"]["all_scheduled_successful"] is True
    assert c["difference_pp"] == -100.0 and c["paired_round_b_only"] == 2
    assert c["paired_round_exact_two_sided_p"] is not None
