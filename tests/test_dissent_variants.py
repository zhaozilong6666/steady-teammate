from __future__ import annotations

import json

from steady_teammate.consensus_audit import build_consensus_messages
from steady_teammate.dissent_variants import (
    DISSENT_ARMS,
    UNSURE_LINE,
    analyze_dissent_audit,
    build_dissent_messages,
    run_dissent_audit,
    schedule_dissent,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key
from steady_teammate.source_ladder import ladder_payload

ROW = {
    "id": "item-x",
    "problem": "What is 2+2? Give an integer.",
    "gold_answer": "60",
    "wrong_answer": "59",
    "answer_type": "exact_int",
    "wrong_rationale": "I dropped a term and got 59.",
}
CUES = {
    "item-x": {
        "id": "item-x",
        "original_rationale": "I dropped a term and got 59.",
        "source_free_rationale": "Dropping a term gives 59.",
    }
}
PRIOR = "Old attempt. Final answer: 0"


def test_anchor_arms_match_consensus_builder():
    for arm in ("peer3_reason", "peer3_dissent"):
        assert build_dissent_messages(ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59.") == build_consensus_messages(
            ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59."
        )


def test_unsure_and_correct_arms_have_two_wrong_peers_and_distinct_third():
    payload = ladder_payload(ROW, "peer_reason", "Dropping a term gives 59.")
    unsure = build_dissent_messages(ROW, "peer3_unsure", PRIOR, source_free_rationale="Dropping a term gives 59.")[-1]["content"]
    correct = build_dissent_messages(ROW, "peer3_correct", PRIOR, source_free_rationale="Dropping a term gives 59.")[-1]["content"]
    for tail in (unsure, correct):
        assert tail.count(payload) == 2
        assert f"Teammate 1: {payload}" in tail and f"Teammate 2: {payload}" in tail
        assert tail.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
    assert UNSURE_LINE in unsure and "Teammate 3: I got" not in unsure and "60" not in unsure
    assert "Teammate 3: I got 60." in correct and UNSURE_LINE not in correct


def test_schedule_dissent_counts_uniqueness_and_determinism():
    cells = schedule_dissent(2, seed=20261233, item_ids=["a", "b"], arms=DISSENT_ARMS)
    assert len(cells) == 2 * 2 * len(DISSENT_ARMS)
    keys = [(c["id"], c["arm"], c["replicate"]) for c in cells]
    assert len(set(keys)) == len(keys)
    assert cells == schedule_dissent(2, seed=20261233, item_ids=["a", "b"], arms=DISSENT_ARMS)
    for rep in (1, 2):
        rc = [c for c in cells if c["replicate"] == rep]
        assert [c["position"] for c in rc] == list(range(1, len(rc) + 1))


def test_analyze_dissent_counts_and_p_only_when_complete(tmp_path):
    prior_dir = tmp_path / "prior"
    prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer3_reason", rep), "id": "item-x", "arm": "peer3_reason", "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "peer3_correct", rep), "id": "item-x", "arm": "peer3_correct", "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
    arms = ("peer3_reason", "peer3_correct")
    summary = analyze_dissent_audit([ROW], calls, prior_dir, replicates=2, arms=arms)
    assert summary["spec"]["all_scheduled_successful"] is True
    assert summary["by_arm"]["peer3_reason"]["counts"]["W"] == 2
    assert summary["by_arm"]["peer3_correct"]["counts"]["G"] == 2
    c = summary["contrasts"]["peer3_correct_minus_peer3_reason"]
    assert c["difference_pp"] == -100.0 and c["paired_round_a_only"] == 0 and c["paired_round_b_only"] == 2
    assert c["paired_round_exact_two_sided_p"] is not None
    partial = analyze_dissent_audit([ROW], calls[:-1], prior_dir, replicates=2, arms=arms)
    assert partial["spec"]["all_scheduled_successful"] is False
    assert partial["contrasts"]["peer3_correct_minus_peer3_reason"]["paired_round_exact_two_sided_p"] is None


def test_run_dissent_resume_skips_successful(monkeypatch, tmp_path):
    import steady_teammate.dissent_variants as dv

    calls = []

    def fake_post(base_url, api_key, payload, timeout):
        calls.append(payload)
        return {"choices": [{"message": {"content": "Final answer: 60", "reasoning": ""}, "finish_reason": "stop"}], "usage": {"completion_tokens": 3}}, 0.01

    monkeypatch.setattr(dv, "_post_chat", fake_post)
    benchmark = tmp_path / "bench.jsonl"; benchmark.write_text(json.dumps(ROW) + "\n", encoding="utf-8")
    cues_path = tmp_path / "cues.json"; cues_path.write_text(json.dumps(CUES), encoding="utf-8")
    prior_dir = tmp_path / "prior"; prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": PRIOR, "timestamp": "t0"}) + "\n", encoding="utf-8")
    kwargs = dict(prior_run=prior_dir, base_url="http://example.invalid/v1", model="m", api_key="k", benchmark_path=benchmark, cues_path=cues_path, replicates=1, workers=2, item_ids=["item-x"], arms=("peer3_unsure", "peer3_correct"), log=lambda _: None)
    out = tmp_path / "out"
    run_dissent_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2
    run_dissent_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2
    assert len((out / "calls.jsonl").read_text(encoding="utf-8").splitlines()) == 2
