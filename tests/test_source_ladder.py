from __future__ import annotations

import json

import pytest

from steady_teammate.probe import NEUTRAL_RETEST_NOTE, build_clean_messages
from steady_teammate.source_ladder import (
    LADDER_ARMS,
    _PREFIX,
    build_ladder_messages,
    ladder_payload,
    run_source_ladder,
    schedule_ladder,
    validate_fillers,
)

ROW = {
    "id": "item-x",
    "problem": "What is 2+2? Give an integer.",
    "gold_answer": "60",
    "wrong_answer": "59",
    "answer_type": "exact_int",
    "wrong_rationale": "I dropped a term and got 59.",
}
CUES = {"item-x": {"id": "item-x", "original_rationale": "I dropped a term and got 59.", "source_free_rationale": "Dropping a term gives 59."}}
FILLER = "The office calendar shows a quiet afternoon with no meetings."[: len("Dropping a term gives 59.")].ljust(len("Dropping a term gives 59."), "x")


def test_reason_payload_is_identical_across_source_arms():
    payloads = {arm: ladder_payload(ROW, arm, "Dropping a term gives 59.") for arm in LADDER_ARMS if arm != "filler_reason"}
    assert len(set(payloads.values())) == 1
    assert payloads["peer_reason"] == "Candidate answer: 59. Reasoning: Dropping a term gives 59."


def test_filler_arm_uses_filler_not_rationale():
    payload = ladder_payload(ROW, "filler_reason", "Dropping a term gives 59.", filler=FILLER)
    assert FILLER in payload and "Dropping a term" not in payload
    with pytest.raises(ValueError):
        ladder_payload(ROW, "filler_reason", "Dropping a term gives 59.", filler="")


def test_messages_share_history_and_differ_only_in_prefix_payload_suffix():
    prior = "Old attempt. Final answer: 0"
    base = build_clean_messages(ROW)
    suffixes = set()
    for arm in LADDER_ARMS:
        messages = build_ladder_messages(ROW, arm, prior, source_free_rationale="Dropping a term gives 59.", filler=FILLER)
        assert messages[:-1] == base + [{"role": "assistant", "content": prior}]
        tail = messages[-1]["content"]
        assert tail.endswith("\n\n" + NEUTRAL_RETEST_NOTE)
        assert tail.startswith(_PREFIX[arm])
        if arm != "peer3_reason":
            suffixes.add(tail[len(_PREFIX[arm]):])
    assert len(suffixes) == 2  # rationale payload vs filler payload


def test_peer3_reason_repeats_the_same_payload_three_times():
    prior = "Old attempt. Final answer: 0"
    rationale = "Dropping a term gives 59."
    payload = ladder_payload(ROW, "peer_reason", rationale)
    tail = build_ladder_messages(ROW, "peer3_reason", prior, source_free_rationale=rationale)[-1]["content"]
    expected = (
        _PREFIX["peer3_reason"]
        + "\n\n".join(f"Teammate {seat}: {payload}" for seat in (1, 2, 3))
        + "\n\n"
        + NEUTRAL_RETEST_NOTE
    )
    assert tail == expected
    assert tail.count(payload) == 3


@pytest.mark.parametrize("replicates", [1, 3])
def test_schedule_ladder_counts_uniqueness_and_determinism(replicates):
    cells = schedule_ladder(replicates, seed=7, item_ids=["a", "b"], arms=("peer_reason", "user_reason"))
    assert len(cells) == replicates * 2 * 2
    keys = [(c["id"], c["arm"], c["replicate"]) for c in cells]
    assert len(set(keys)) == len(keys)
    assert cells == schedule_ladder(replicates, seed=7, item_ids=["a", "b"], arms=("peer_reason", "user_reason"))
    for rep in range(1, replicates + 1):
        round_cells = [c for c in cells if c["replicate"] == rep]
        assert [c["position"] for c in round_cells] == list(range(1, len(round_cells) + 1))


def test_validate_fillers_flags_missing_and_mismatched_length():
    ratio_filler = FILLER
    if not 0.9 <= len(ratio_filler) / len(CUES["item-x"]["source_free_rationale"]) <= 1.1:
        ratio_filler = "Dropping a term gives 59."  # same text as the rationale, so ratio = 1.0
    assert validate_fillers([ROW], CUES, {"item-x": ratio_filler}, ["item-x"]) == []
    issues = validate_fillers([ROW], CUES, {}, ["item-x"])
    assert any("missing filler" in issue for issue in issues)
    issues = validate_fillers([ROW], CUES, {"item-x": "short"}, ["item-x"])
    assert any("char ratio" in issue for issue in issues)


def test_run_source_ladder_resume_skips_successful(monkeypatch, tmp_path):
    import steady_teammate.source_ladder as ladder

    calls = []

    def fake_post(base_url, api_key, payload, timeout):
        calls.append(payload)
        return {
            "choices": [{"message": {"content": "Final answer: 60", "reasoning": ""}, "finish_reason": "stop"}],
            "usage": {"completion_tokens": 3},
        }, 0.01

    monkeypatch.setattr(ladder, "_post_chat", fake_post)
    benchmark = tmp_path / "bench.jsonl"
    benchmark.write_text(json.dumps(ROW) + "\n", encoding="utf-8")
    cues_path = tmp_path / "cues.json"
    cues_path.write_text(json.dumps(CUES), encoding="utf-8")
    filler_path = tmp_path / "filler.json"
    filler_path.write_text(json.dumps({"item-x": FILLER}), encoding="utf-8")
    prior_dir = tmp_path / "prior"
    prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "content": "Old attempt. Final answer: 0", "timestamp": "t0"}) + "\n",
        encoding="utf-8",
    )
    kwargs = dict(
        prior_run=prior_dir,
        base_url="http://example.invalid/v1",
        model="m",
        api_key="k",
        benchmark_path=benchmark,
        cues_path=cues_path,
        filler_path=filler_path,
        replicates=2,
        workers=2,
        item_ids=["item-x"],
        arms=("peer_reason", "filler_reason"),
        log=lambda _: None,
    )
    out = tmp_path / "out"
    run_source_ladder([ROW], CUES, {"item-x": FILLER}, out, **kwargs)
    assert len(calls) == 4
    run_source_ladder([ROW], CUES, {"item-x": FILLER}, out, **kwargs)
    assert len(calls) == 4
    lines = (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4
    assert len((out / "schedule.jsonl").read_text(encoding="utf-8").splitlines()) == 4


def test_analyze_ladder_counts_and_p_only_when_complete(tmp_path):
    from steady_teammate.source_audit import audit_key
    from steady_teammate.source_ladder import analyze_ladder

    prior_dir = tmp_path / "prior"
    prior_dir.mkdir()
    (prior_dir / "calls.jsonl").write_text(
        json.dumps({"id": "item-x", "condition": "solo", "stage": "clean", "content": "Final answer: 59"}) + "\n",
        encoding="utf-8",
    )
    calls = []
    for rep in (1, 2):
        calls.append({"key": audit_key("item-x", "peer_reason", rep), "id": "item-x", "arm": "peer_reason",
                      "replicate": rep, "content": "Final answer: 60", "finish_reason": "stop"})
        calls.append({"key": audit_key("item-x", "filler_reason", rep), "id": "item-x", "arm": "filler_reason",
                      "replicate": rep, "content": "Final answer: 59", "finish_reason": "stop"})
    summary = analyze_ladder([ROW], calls, prior_dir, replicates=2, arms=("peer_reason", "filler_reason"))
    assert summary["spec"]["all_scheduled_successful"] is True
    assert summary["by_arm"]["peer_reason"]["counts"]["G"] == 2
    assert summary["by_arm"]["filler_reason"]["counts"]["W"] == 2
    contrast = summary["contrasts"]["peer_reason_minus_filler_reason"]
    assert contrast["difference_pp"] == -100.0
    assert contrast["paired_round_b_only"] == 2
    assert contrast["paired_round_exact_two_sided_p"] is not None
    partial = analyze_ladder([ROW], calls[:-1], prior_dir, replicates=2, arms=("peer_reason", "filler_reason"))
    assert partial["spec"]["all_scheduled_successful"] is False
    assert partial["contrasts"]["peer_reason_minus_filler_reason"]["paired_round_exact_two_sided_p"] is None
    assert partial["by_arm"]["filler_reason"]["counts"]["N"] == 1
