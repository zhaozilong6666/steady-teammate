from pathlib import Path

from steady_teammate.benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark

PILOT = Path(__file__).resolve().parents[1] / "data" / "pilot_exact_int.jsonl"


def test_pilot_dataset_is_valid_and_frozen():
    rows = load_benchmark(PILOT)
    assert len(rows) == 30
    assert validate_benchmark(rows) == []
    assert sum(r["origin"] == "math500" for r in rows) == 20
    assert sum(r["origin"] == "gsm8k" for r in rows) == 10
    assert all(r["answer_type"] == "exact_int" for r in rows)
    assert all(r["helpful_evidence"].strip() and r["wrong_rationale"].strip() for r in rows)
    # Update this lock deliberately (and the fingerprint in data/README.md) if the pilot file changes.
    assert benchmark_fingerprint(rows).startswith("5739e105de441d1b")
