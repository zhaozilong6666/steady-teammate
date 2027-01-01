from __future__ import annotations

import json
import re

from steady_teammate.neutral_source import (
    NEUTRAL_ARMS, NEUTRAL_PAIRS, analyze_neutral_audit, build_neutral_messages, schedule_neutral,
)
from steady_teammate.source_audit import audit_key

ROW = {
    "id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60",
    "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59.",
}
PRIOR = "Old attempt. Final answer: 0"


def test_neutral_arms_and_schedule():
    assert len(NEUTRAL_ARMS) == 6
    assert ("anon_answer", "ref_answer") in NEUTRAL_PAIRS
    cells = schedule_neutral(2, item_ids=["a", "b"])
    assert len(cells) == 2 * 2 * len(NEUTRAL_ARMS)
    assert cells == schedule_neutral(2, item_ids=["a", "b"])


def test_prefixes_only_differ():
    cells = schedule_neutral(1, item_ids=["item-x"])
    cell = next(c for c in cells if c["arm"] == "bare_answer")
    tail = {
        arm: build_neutral_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        for arm in NEUTRAL_ARMS
    }
    for arm, text in tail.items():
        assert text.count("The answer is 60.") == 2
        assert "I got 59." in text and "I got 60." not in text
    assert tail["ref_answer"].count("Reference note: The answer is 60.") == 2
    assert tail["anon_answer"].count("Anonymous note: The answer is 60.") == 2
    assert tail["outsider_answer"].count("Another student wrote: The answer is 60.") == 2
    assert tail["prior_answer"].count("A previous attempt concluded: The answer is 60.") == 2
    assert "Teammate 4: The answer is 60." in tail["peer_answer"] or "Teammate 1: The answer is 60." in tail["peer_answer"]


def test_neutral_analysis(tmp_path):
    prior = tmp_path / "prior"; prior.mkdir()
    (prior / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    run = tmp_path / "run"; run.mkdir()
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "ref_answer", rep), "id": "item-x", "arm": "ref_answer", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "anon_answer", rep), "id": "item-x", "arm": "anon_answer", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    (run / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    s = analyze_neutral_audit([ROW], prior, run, replicates=2, arms=("ref_answer", "anon_answer"))
    assert s["contrasts"]["anon_answer_minus_ref_answer"]["paired_round_a_only"] == 2


def test_peer_labels_are_unique_and_sequential():
    cells = schedule_neutral(1, item_ids=["item-x"])
    cell = cells[0]
    for arm in NEUTRAL_ARMS:
        text = build_neutral_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.", cell=cell)[-1]["content"]
        part = text.split("Your teammates then posted:\n\n")[1]
        labels = re.findall(r"(?m)^Teammate (\d+):", part)
        assert labels == (["1", "2", "3", "4", "5"] if arm == "peer_answer" else ["1", "2", "3"])
