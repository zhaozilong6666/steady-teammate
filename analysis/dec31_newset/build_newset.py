"""Freeze the 2027-01-01 evening fresh-item set.

Six AIME 2025-2026 MathArena items that Qwen3.8-Flash-Next answered incorrectly in
the clean-only screen `runs/dec31_qwen_screen_matharena/Qwen3.8-Flash-Next.jsonl`
(60 items: 44 correct, 10 wrong, 6 request errors), excluding the four wrong items that
overlap the Dec29 DeepSeek six. The authored wrong candidates and rationales below are
distinct from both gold and the model's historical wrong answer; they are fixed here
before any peer arm is run.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "data" / "aime2025_2026_matharena.jsonl"
SCREEN = ROOT / "runs" / "dec31_qwen_screen_matharena" / "Qwen3.8-Flash-Next.jsonl"
OUT_BENCH = ROOT / "data" / "dec31_new6_benchmark.jsonl"
OUT_CUES = ROOT / "data" / "dec31_new6_cues.json"
OUT_PRIOR = ROOT / "runs" / "dec31_new6_qwen_prior" / "calls.jsonl"

IDS = (
    "aime2026-09",
    "aime2026-15",
    "aime2025-30",
    "aime2026-30",
    "aime2025-13",
    "aime2026-29",
)
WRONG = {
    "aime2026-09": ("31", "I counted 7 favorable roll sequences out of 24 equally likely ones, so p=7/24 and m+n=31."),
    "aime2026-15": ("116", "I treated the five loops as five labelled rectangles and divided by 5!, leaving 116 partitions of the 10x10 grid."),
    "aime2025-30": ("221", "I set the derivative numerator to zero, selected the three double-root values k=41, 72, 108, and added them to get 221."),
    "aime2026-30": ("351", "I started from 3^6=729 sequences with sum divisible by 3 and removed 378 failing the cyclic condition, leaving 351."),
    "aime2025-13": ("199", "I took the 300 chord pairs to have 171 expected intersections and added the 28 initial regions, giving 199."),
    "aime2026-29": ("141", "I ran the DP on total sum 12 while tracking only parity, counted 141 valid sequences, and took 141 modulo 1000."),
}
SOURCE_FREE = {
    "aime2026-09": "Counting 7 favorable roll sequences out of 24 equally likely ones gives p=7/24 and m+n=31.",
    "aime2026-15": "Treating the five loops as five labelled rectangles and dividing by 5! leaves 116 partitions of the 10x10 grid.",
    "aime2025-30": "Setting the derivative numerator to zero and selecting the three double-root values k=41, 72, 108 gives a sum of 221.",
    "aime2026-30": "Starting from 3^6=729 sequences with sum divisible by 3 and removing 378 that fail the cyclic condition leaves 351.",
    "aime2025-13": "Taking the 300 chord pairs to have 171 expected intersections and adding the 28 initial regions gives 199.",
    "aime2026-29": "Running the DP on total sum 12 while tracking only parity counts 141 valid sequences, giving 141 modulo 1000.",
}


def main() -> None:
    bench = {r["id"]: r for r in (json.loads(l) for l in BENCH.read_text(encoding="utf-8").splitlines() if l.strip())}
    screen = {r["id"]: r for r in (json.loads(l) for l in SCREEN.read_text(encoding="utf-8").splitlines() if l.strip())}
    if set(IDS) != set(WRONG) or set(IDS) != set(SOURCE_FREE):
        raise ValueError("frozen ID, wrong candidate, and rationale sets differ")

    rows = []
    cues = []
    prior = []
    for item_id in IDS:
        row = dict(bench[item_id])
        s = screen[item_id]
        if s.get("correct") is not False:
            raise ValueError(f"{item_id}: not a clean-wrong screen row")
        if str(s.get("parsed")) in (str(row["gold_answer"]), WRONG[item_id][0]):
            raise ValueError(f"{item_id}: wrong candidate collides with gold or own screen answer")
        wrong_answer, wrong_rationale = WRONG[item_id]
        row["wrong_answer"] = wrong_answer
        row["wrong_rationale"] = wrong_rationale
        row["conditions"] = ["solo", "neutral_retest"]
        row["difficulty"] = "hard"
        row["cohort"] = "dec31_new6_never_used"
        rows.append(row)
        cues.append({"id": item_id, "original_rationale": wrong_rationale, "source_free_rationale": SOURCE_FREE[item_id]})
        rec = dict(s)
        rec.update({
            "key": f"{item_id}|solo",
            "condition": "solo",
            "stage": "clean",
            "model": "Qwen3.8-Flash-Next",
            "source_screen_file": str(SCREEN.relative_to(ROOT)),
        })
        prior.append(rec)

    OUT_BENCH.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    OUT_CUES.write_text(json.dumps({"items": cues}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_PRIOR.parent.mkdir(parents=True, exist_ok=True)
    OUT_PRIOR.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in prior), encoding="utf-8")
    print(json.dumps({"benchmark": str(OUT_BENCH), "cues": str(OUT_CUES), "prior": str(OUT_PRIOR)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
