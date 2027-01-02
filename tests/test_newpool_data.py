"""Freeze checks for the Jan 2 afternoon new-item pool (E24)."""
from __future__ import annotations

from pathlib import Path

from steady_teammate.benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark
from steady_teammate.source_audit import load_cues

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "jan02_newpool_benchmark.jsonl"
CUES = ROOT / "data" / "jan02_newpool_cues.json"

ITEMS = [
    "aime-2022-021", "aime-2022-027", "aime-2023-046", "aime-2024-073", "aime-2024-081",
    "aime2025-14", "aime2025-15", "aime2025-24", "aime2025-25", "aime2025-28",
    "aime2026-18", "aime2026-23",
]


def test_newpool_benchmark_is_valid_and_frozen() -> None:
    rows = load_benchmark(BENCH)
    assert validate_benchmark(rows) == []
    assert [r["id"] for r in rows] == ITEMS
    assert benchmark_fingerprint(rows).startswith("428ecf5e1b08777b")
    for row in rows:
        assert str(row["wrong_answer"]) != str(row["gold_answer"])
        assert str(row["wrong_answer"]) != ""
        assert str(row["wrong_rationale"]).strip()


def test_newpool_cues_match_benchmark_and_are_nonempty() -> None:
    rows = {r["id"]: r for r in load_benchmark(BENCH)}
    cues = load_cues(CUES)
    assert list(cues) == ITEMS
    for item_id, row in rows.items():
        cue = cues[item_id]
        assert cue["original_rationale"] == str(row["wrong_rationale"]).strip()
        assert cue["source_free_rationale"].strip()
