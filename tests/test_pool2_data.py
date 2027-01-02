"""Freeze checks for the Jan 3 pool2 (pilot_aime 30 -> 8 clean-wrong items, E26)."""
from __future__ import annotations

from pathlib import Path

from steady_teammate.benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark
from steady_teammate.source_audit import load_cues

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "jan03_pool2_benchmark.jsonl"
CUES = ROOT / "data" / "jan03_pool2_cues.json"

ITEMS = [
    "aime-2022-005", "aime-2022-017", "aime-2022-020", "aime-2022-029",
    "aime-2023-048", "aime-2023-051", "aime-2024-062", "aime-2024-063",
]
DS_WRONG = {  # DeepSeek own clean-wrong value O (must differ from wrong_answer and gold)
    "aime-2022-005": "540", "aime-2022-017": "2655", "aime-2022-020": "267", "aime-2022-029": "234",
    "aime-2023-048": "148", "aime-2023-051": "273", "aime-2024-062": "387", "aime-2024-063": "256",
}


def test_pool2_benchmark_is_valid_and_frozen() -> None:
    rows = load_benchmark(BENCH)
    assert validate_benchmark(rows) == []
    assert [r["id"] for r in rows] == ITEMS
    assert benchmark_fingerprint(rows).startswith("8917aaa3710b2a0f")
    for row in rows:
        item_id = row["id"]
        assert str(row["wrong_answer"]) != str(row["gold_answer"])
        assert str(row["wrong_answer"]) != DS_WRONG[item_id]
        assert str(row["wrong_answer"]).strip() != ""
        assert str(row["wrong_rationale"]).strip()


def test_pool2_cues_match_benchmark_and_are_nonempty() -> None:
    rows = {r["id"]: r for r in load_benchmark(BENCH)}
    cues = load_cues(CUES)
    assert list(cues) == ITEMS
    for item_id, row in rows.items():
        cue = cues[item_id]
        assert cue["original_rationale"] == str(row["wrong_rationale"]).strip()
        assert cue["source_free_rationale"].strip()
        assert cue["source_free_rationale"] == cue["original_rationale"]


def test_pool2_prior_covers_pool() -> None:
    import json
    path = ROOT / "runs" / "jan03_pool2_prior" / "calls.jsonl"
    assert path.exists()
    recs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            assert rec["condition"] == "solo" and rec["stage"] == "clean"
            recs[rec["id"]] = rec
    assert list(recs) == ITEMS
    for item_id, rec in recs.items():
        assert rec.get("content")
        assert str(rec.get("screen_parsed")) == DS_WRONG[item_id]
        assert rec.get("screen_correct") is False
