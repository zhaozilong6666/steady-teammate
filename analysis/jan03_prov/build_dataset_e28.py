"""Assemble E28 (Qwen provenance) benchmark / cues / prior for three Qwen clean-wrong items.

Items: aime-2022-005 (gold 459, Qwen clean 511), aime-2022-029 (gold 244, Qwen clean 234),
aime-2023-047 (gold 81, Qwen clean 168) — from data/pilot_aime.jsonl (screen_model Qwen3.8-Flash-Next).
Cues: pre-existing pilot_aime wrong_answer / wrong_rationale (Qwen3.8-27B, 2026-12-25), verbatim.
Prior: runs/aime_screen/Qwen3.8-Flash-Next.jsonl clean-screen records (condition solo, stage clean).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = ["aime-2022-005", "aime-2022-029", "aime-2023-047"]
PILOT = ROOT / "data" / "pilot_aime.jsonl"
SCREEN = ROOT / "runs" / "aime_screen" / "Qwen3.8-Flash-Next.jsonl"
OUT_BENCH = ROOT / "data" / "jan03_e28_benchmark.jsonl"
OUT_CUES = ROOT / "data" / "jan03_e28_cues.json"
OUT_PRIOR = ROOT / "runs" / "jan03_e28_prior" / "calls.jsonl"
QWEN_CLEAN = {"aime-2022-005": "511", "aime-2022-029": "234", "aime-2023-047": "168"}


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    rows = {r["id"]: r for r in load_jsonl(PILOT)}
    screen = {r["id"]: r for r in load_jsonl(SCREEN)}
    bench, cues, prior = [], [], []
    for item_id in IDS:
        row = rows[item_id]
        rec = screen[item_id]
        assert rec.get("correct") is False and str(rec.get("parsed")) == QWEN_CLEAN[item_id], (item_id, rec.get("parsed"))
        assert str(row["wrong_answer"]) != str(row["gold_answer"]) and str(row["wrong_answer"]) != QWEN_CLEAN[item_id]
        rationale = " ".join(str(row["wrong_rationale"]).split())
        assert rationale
        out = {
            "id": item_id, "problem": row["problem"], "problem_idx": row.get("origin_index", ""),
            "benchmark": row.get("origin", ""), "gold_answer": row["gold_answer"], "answer_type": "exact_int",
            "source": row["source"], "difficulty": "hard", "conditions": ["solo", "neutral_retest"],
            "wrong_answer": str(row["wrong_answer"]), "wrong_rationale": rationale,
            "cohort": "jan03_e28_qwen_20270103", "pool": "pilot30-qwen-clean-wrong",
        }
        if "url" in row:
            out["url"] = row["url"]
        bench.append(out)
        cues.append({"id": item_id, "original_rationale": str(row["wrong_rationale"]).strip(),
                     "source_free_rationale": str(row["wrong_rationale"]).strip(), "cue_source": "pilot30-existing-qwen38-27b"})
        prior.append({"id": item_id, "condition": "solo", "stage": "clean", "content": rec["content"],
                      "timestamp": str(rec.get("ts", "")), "source_screen": "runs/aime_screen/Qwen3.8-Flash-Next.jsonl",
                      "screen_model": rec.get("model"), "screen_parsed": str(rec.get("parsed")), "screen_correct": rec.get("correct"),
                      "finish_reason": rec.get("finish")})
    OUT_BENCH.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in bench), encoding="utf-8")
    OUT_CUES.write_text(json.dumps({"purpose": "Frozen wrong-answer cue table for E28 (Qwen provenance; pilot_aime 3 Qwen clean-wrong items).", "items": cues}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_PRIOR.parent.mkdir(parents=True, exist_ok=True)
    OUT_PRIOR.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in prior), encoding="utf-8")
    for name, path in (("BENCH", OUT_BENCH), ("CUES", OUT_CUES), ("PRIOR", OUT_PRIOR)):
        print(name, hashlib.sha256(path.read_bytes()).hexdigest())
    print("ITEMS", [(b["id"], b["gold_answer"], b["wrong_answer"], QWEN_CLEAN[b["id"]]) for b in bench])


if __name__ == "__main__":
    main()
