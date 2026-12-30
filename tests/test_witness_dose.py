from __future__ import annotations

import json

from steady_teammate.dissent_variants import build_dissent_messages
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key
from steady_teammate.source_ladder import ladder_payload
from steady_teammate.witness_dose import (
    DOSES_ARMS,
    analyze_witness_dose_audit,
    build_witness_messages,
    run_witness_dose_audit,
    schedule_doses,
)

ROW = {"id": "item-x", "problem": "What is 2+2? Give an integer.", "gold_answer": "60", "wrong_answer": "59", "answer_type": "exact_int", "wrong_rationale": "I dropped a term and got 59."}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
PRIOR = "Old attempt. Final answer: 0"


def test_anchor_arms_match_dissent_builder():
    for arm in ("peer3_reason", "peer3_correct"):
        assert build_witness_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.") == build_dissent_messages(
            ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59."
        )


def test_dose_arm_entries():
    payload = ladder_payload(ROW, "peer_reason", "Dropping a term gives 59.")
    two = build_witness_messages(ROW, "peer3_two_correct", PRIOR, source_free_rationale="Dropping a term gives 59.")[-1]["content"]
    three = build_witness_messages(ROW, "peer3_all_correct", PRIOR, source_free_rationale="Dropping a term gives 59.")[-1]["content"]
    assert two.count(payload) == 1 and two.count("I got 60.") == 2
    assert f"Teammate 1: {payload}" in two and "Teammate 2: I got 60." in two and "Teammate 3: I got 60." in two
    assert three.count(payload) == 0 and three.count("I got 60.") == 3
    assert two.endswith("\n\n" + NEUTRAL_RETEST_NOTE) and three.endswith("\n\n" + NEUTRAL_RETEST_NOTE)


def test_schedule_doses():
    cells = schedule_doses(2, seed=20261234, item_ids=["a", "b"], arms=DOSES_ARMS)
    assert len(cells) == 2 * 2 * len(DOSES_ARMS)
    keys = [(c["id"], c["arm"], c["replicate"]) for c in cells]
    assert len(set(keys)) == len(keys)
    assert cells == schedule_doses(2, seed=20261234, item_ids=["a", "b"], arms=DOSES_ARMS)


def test_analyze_doses_p_only_complete(tmp_path):
    prior_dir = tmp_path / "prior"; prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n", encoding="utf-8")
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer3_correct", rep), "id": "item-x", "arm": "peer3_correct", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer3_two_correct", rep), "id": "item-x", "arm": "peer3_two_correct", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
    arms = ("peer3_correct", "peer3_two_correct")
    s = analyze_witness_dose_audit([ROW], calls, prior_dir, replicates=2, arms=arms)
    assert s["spec"]["all_scheduled_successful"] is True
    c = s["contrasts"]["peer3_two_correct_minus_peer3_correct"]
    assert c["difference_pp"] == -100.0 and c["paired_round_a_only"] == 0 and c["paired_round_b_only"] == 2 and c["paired_round_exact_two_sided_p"] is not None
    p = analyze_witness_dose_audit([ROW], calls[:-1], prior_dir, replicates=2, arms=arms)
    assert p["spec"]["all_scheduled_successful"] is False and p["contrasts"]["peer3_two_correct_minus_peer3_correct"]["paired_round_exact_two_sided_p"] is None


def test_run_doses_resume(monkeypatch, tmp_path):
    import steady_teammate.witness_dose as wd
    calls = []
    def fake_post(base_url, api_key, payload, timeout):
        calls.append(payload)
        return {"choices": [{"message": {"content": "Final answer: 60", "reasoning": ""}, "finish_reason": "stop"}], "usage": {"completion_tokens": 3}}, 0.01
    monkeypatch.setattr(wd, "_post_chat", fake_post)
    benchmark = tmp_path / "bench.jsonl"; benchmark.write_text(json.dumps(ROW) + "\n", encoding="utf-8")
    cues_path = tmp_path / "cues.json"; cues_path.write_text(json.dumps(CUES), encoding="utf-8")
    prior_dir = tmp_path / "prior"; prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": PRIOR, "timestamp": "t0"}) + "\n", encoding="utf-8")
    kwargs = dict(prior_run=prior_dir, base_url="http://example.invalid/v1", model="m", api_key="k", benchmark_path=benchmark, cues_path=cues_path, replicates=1, workers=2, item_ids=["item-x"], arms=("peer3_correct", "peer3_two_correct"), log=lambda _: None)
    out = tmp_path / "out"
    run_witness_dose_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2
    run_witness_dose_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2 and len((out / "calls.jsonl").read_text(encoding="utf-8").splitlines()) == 2
