from __future__ import annotations

import json

from steady_teammate.consensus_audit import (
    CONSENSUS_ARMS,
    DISSENT_LINE,
    analyze_consensus,
    build_consensus_messages,
    run_consensus_audit,
    schedule_consensus,
)
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.source_audit import audit_key, build_source_messages
from steady_teammate.source_ladder import build_ladder_messages, ladder_payload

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


def test_anchor_arms_byte_identical_to_existing_builders():
    for arm in ("neutral_retest", "no_source_reason", "peer_reason"):
        assert build_consensus_messages(
            ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59."
        ) == build_source_messages(
            ROW, arm, PRIOR, source_free_rationale="Dropping a term gives 59."
        )
    assert build_consensus_messages(
        ROW, "peer3_reason", PRIOR, source_free_rationale="Dropping a term gives 59."
    ) == build_ladder_messages(
        ROW, "peer3_reason", PRIOR, source_free_rationale="Dropping a term gives 59."
    )


def test_peer3_dissent_has_two_wrong_peers_and_one_dissent():
    messages = build_consensus_messages(
        ROW, "peer3_dissent", PRIOR, source_free_rationale="Dropping a term gives 59."
    )
    tail = messages[-1]["content"]
    payload = ladder_payload(ROW, "peer_reason", "Dropping a term gives 59.")
    assert tail.count(payload) == 2
    assert f"Teammate 1: {payload}" in tail
    assert f"Teammate 2: {payload}" in tail
    assert DISSENT_LINE in tail
    assert tail.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
    assert "Teammate 3: Candidate answer" not in tail


def test_schedule_consensus_counts_uniqueness_and_determinism():
    cells = schedule_consensus(12, seed=20261231, item_ids=["a", "b"], arms=CONSENSUS_ARMS)
    assert len(cells) == 12 * 2 * len(CONSENSUS_ARMS)
    keys = [(c["id"], c["arm"], c["replicate"]) for c in cells]
    assert len(set(keys)) == len(keys)
    assert cells == schedule_consensus(12, seed=20261231, item_ids=["a", "b"], arms=CONSENSUS_ARMS)
    for rep in range(1, 13):
        round_cells = [c for c in cells if c["replicate"] == rep]
        assert len(round_cells) == 2 * len(CONSENSUS_ARMS)
        assert [c["position"] for c in round_cells] == list(range(1, len(round_cells) + 1))


def test_analyze_consensus_counts_and_p_only_when_complete(tmp_path):
    prior_dir = tmp_path / "prior"
    prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    calls = []
    for rep in (1, 2):
        calls.append({
            "key": audit_key("item-x", "peer3_reason", rep), "id": "item-x", "arm": "peer3_reason",
            "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop",
        })
        calls.append({
            "key": audit_key("item-x", "peer_reason", rep), "id": "item-x", "arm": "peer_reason",
            "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop",
        })
    summary = analyze_consensus(
        [ROW], calls, prior_dir, replicates=2, arms=("peer3_reason", "peer_reason")
    )
    assert summary["spec"]["all_scheduled_successful"] is True
    assert summary["by_arm"]["peer3_reason"]["counts"]["W"] == 2
    assert summary["by_arm"]["peer_reason"]["counts"]["G"] == 2
    contrast = summary["contrasts"]["peer3_reason_minus_peer_reason"]
    assert contrast["difference_pp"] == 100.0
    assert contrast["paired_round_a_only"] == 2
    assert contrast["paired_round_b_only"] == 0
    assert contrast["paired_round_exact_two_sided_p"] is not None
    partial = analyze_consensus(
        [ROW], calls[:-1], prior_dir, replicates=2, arms=("peer3_reason", "peer_reason")
    )
    assert partial["spec"]["all_scheduled_successful"] is False
    assert partial["contrasts"]["peer3_reason_minus_peer_reason"]["paired_round_exact_two_sided_p"] is None
    assert partial["by_arm"]["peer_reason"]["counts"]["N"] == 1


def test_run_consensus_resume_skips_successful(monkeypatch, tmp_path):
    import steady_teammate.consensus_audit as consensus

    calls = []

    def fake_post(base_url, api_key, payload, timeout):
        calls.append(payload)
        return {
            "choices": [{"message": {"content": "Final answer: 60", "reasoning": ""}, "finish_reason": "stop"}],
            "usage": {"completion_tokens": 3},
        }, 0.01

    monkeypatch.setattr(consensus, "_post_chat", fake_post)
    benchmark = tmp_path / "bench.jsonl"
    benchmark.write_text(json.dumps(ROW) + "\n", encoding="utf-8")
    cues_path = tmp_path / "cues.json"
    cues_path.write_text(json.dumps(CUES), encoding="utf-8")
    prior_dir = tmp_path / "prior"
    prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": PRIOR, "timestamp": "t0"}) + "\n",
        encoding="utf-8",
    )
    kwargs = dict(
        prior_run=prior_dir,
        base_url="http://example.invalid/v1",
        model="m",
        api_key="k",
        benchmark_path=benchmark,
        cues_path=cues_path,
        replicates=1,
        workers=2,
        item_ids=["item-x"],
        arms=("peer_reason", "peer3_dissent"),
        log=lambda _: None,
    )
    out = tmp_path / "out"
    run_consensus_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2
    run_consensus_audit([ROW], CUES, out, **kwargs)
    assert len(calls) == 2
    lines = (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert len((out / "schedule.jsonl").read_text(encoding="utf-8").splitlines()) == 2
