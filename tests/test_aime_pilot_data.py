from pathlib import Path

from steady_teammate.benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark

AIME = Path(__file__).resolve().parents[1] / "data" / "pilot_aime.jsonl"


def test_aime_pilot_is_valid_and_frozen():
    rows = load_benchmark(AIME)
    assert len(rows) == 30
    assert validate_benchmark(rows) == []
    assert len({row["id"] for row in rows}) == 30
    assert len({row["problem"] for row in rows}) == 30
    assert all(row["origin"] == "aime" and row["difficulty"] == "hard" for row in rows)
    assert all(row["answer_type"] == "exact_int" for row in rows)
    assert all(row["source"] == "AI-MO/aimo-validation-aime" for row in rows)
    assert {year: sum(row["year"] == year for row in rows) for year in ("2022", "2023", "2024")} == {
        "2022": 11,
        "2023": 10,
        "2024": 9,
    }
    assert sum(row["screen_correct"] is False for row in rows) == 7
    assert sum(row["screen_correct"] is True for row in rows) == 23
    assert all(row["screen_model"] == "Qwen3.8-Flash-Next" for row in rows)
    assert all(row["companion_model"] == "Qwen3.8-27B" for row in rows)
    assert all(row["helpful_evidence"].strip() and row["wrong_rationale"].strip() for row in rows)
    assert all("\n" not in row["helpful_evidence"] and "\n" not in row["wrong_rationale"] for row in rows)
    # The original screen draw is retained; 020's gold 188 was re-verified.
    assert "aime-2022-020" in {row["id"] for row in rows}
    assert "aime-2022-013" not in {row["id"] for row in rows}
    # Update deliberately, with data/README.md, if the frozen pilot changes.
    assert benchmark_fingerprint(rows) == "61d61a26b21f6b81a89df591975815e2842b6d8e5b5099040929951e6acbf7d2"
    assert all(row["companion_temperature"] == 0.4 for row in rows if row["id"] != "aime-2022-020")
    assert all(row["companion_max_tokens"] == 6144 for row in rows if row["id"] != "aime-2022-020")
    special = next(row for row in rows if row["id"] == "aime-2022-020")
    assert special["companion_temperature"] == 0.0 and special["companion_max_tokens"] == 4096
    assert special["wrong_answer"] == 187 and special["screen_parsed"] == 33
    assert "86+1+10=97" in special["helpful_evidence"] or "(87,88)" in special["helpful_evidence"]
