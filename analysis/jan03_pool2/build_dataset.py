"""Build the Jan 3 pool2 (pilot_aime 30 items) for DeepSeek: clean screens -> clean-wrong pool.

Inputs:
  data/pilot_aime.jsonl                                   (30 hard AIME items, reviewed companion cues from Dec 25)
  runs/jan03_pilot30_screen/DeepSeek-V4.1-Flash.jsonl     (clean screen, max_tokens=8192)
  runs/jan03_pilot30_rescreen_long/DeepSeek-V4.1-Flash.jsonl (only items truncated at 8192; max_tokens=32768)
Outputs:
  analysis/jan03_pool2/cues_selected.json
  data/jan03_pool2_benchmark.jsonl
  data/jan03_pool2_cues.json
  runs/jan03_pool2_prior/calls.jsonl
Rules: an item enters the pool iff its latest clean screen record is parseable and ANSWER != gold.
  wrong_answer must differ from gold and from DeepSeek's own clean-wrong value O.
  Cues are the pre-existing Dec-25 reviewed companion fields (Qwen3.8-27B authored), copied verbatim.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import normalize_answer  # noqa: E402

SRC = ROOT / "data" / "pilot_aime.jsonl"
SCREEN_8192 = ROOT / "runs" / "jan03_pilot30_screen" / "DeepSeek-V4.1-Flash.jsonl"
SCREEN_LONG = ROOT / "runs" / "jan03_pilot30_rescreen_long" / "DeepSeek-V4.1-Flash.jsonl"
OUT_DIR = ROOT / "analysis" / "jan03_pool2"
OUT_BENCH = ROOT / "data" / "jan03_pool2_benchmark.jsonl"
OUT_CUES = ROOT / "data" / "jan03_pool2_cues.json"
OUT_PRIOR = ROOT / "runs" / "jan03_pool2_prior" / "calls.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    rows = load_jsonl(SRC)
    recs: dict[str, dict[str, dict]] = {}
    for path in (SCREEN_8192, SCREEN_LONG):
        for rec in load_jsonl(path):
            if rec.get("content") is not None and "error" not in rec:
                recs.setdefault(rec["id"], {})[str(path.name) + "|" + str(rec.get("max_tokens", 8192))] = rec
    # latest valid record per id: long rescreen wins if present
    latest: dict[str, dict] = {}
    for rec in load_jsonl(SCREEN_8192):
        if rec.get("content") is not None and "error" not in rec:
            latest[rec["id"]] = dict(rec, source_file=str(SCREEN_8192.relative_to(ROOT)).replace("\\", "/"))
    for rec in load_jsonl(SCREEN_LONG):
        if rec.get("content") is not None and "error" not in rec:
            latest[rec["id"]] = dict(rec, source_file=str(SCREEN_LONG.relative_to(ROOT)).replace("\\", "/"))

    selected, bench_rows, cue_items, prior_rows, skipped = [], [], [], [], []
    counts = {"correct": 0, "clean_wrong": 0, "truncated": 0, "invalid": 0}
    for row in rows:
        item_id = row["id"]
        rec = latest.get(item_id)
        if rec is None:
            counts["invalid"] += 1
            skipped.append((item_id, "no valid screen record"))
            continue
        gold = normalize_answer(row["gold_answer"], "exact_int")
        if rec.get("correct") is True:
            counts["correct"] += 1
            continue
        if rec.get("parsed") is None:
            counts["truncated"] += 1
            skipped.append((item_id, f"no parseable answer (finish={rec.get('finish')})"))
            continue
        if rec.get("correct") is not False:
            counts["invalid"] += 1
            skipped.append((item_id, "ambiguous screen record"))
            continue
        ds_wrong = str(rec["parsed"])
        wrong = normalize_answer(row["wrong_answer"], "exact_int")
        rationale = " ".join(str(row["wrong_rationale"]).split())
        if wrong == gold:
            skipped.append((item_id, "wrong_answer equals gold"))
            continue
        if wrong == ds_wrong:
            skipped.append((item_id, "wrong_answer equals DeepSeek clean-wrong value O"))
            continue
        if not rationale:
            skipped.append((item_id, "empty rationale"))
            continue
        counts["clean_wrong"] += 1
        selected.append({"id": item_id, "wrong_answer": wrong, "wrong_rationale": rationale,
                         "source_free_rationale": rationale, "cue_source": "pilot30-existing-qwen38-27b",
                         "pool": "pilot30", "ds_clean_parsed": ds_wrong, "gold": gold,
                         "screen_max_tokens": rec.get("max_tokens", 8192), "finish": rec.get("finish")})
        out = {
            "id": item_id, "problem": row["problem"], "problem_idx": row.get("origin_index", ""),
            "benchmark": row.get("origin", ""), "gold_answer": row["gold_answer"], "answer_type": "exact_int",
            "source": row["source"], "difficulty": "hard", "conditions": ["solo", "neutral_retest"],
            "wrong_answer": wrong, "wrong_rationale": rationale, "cohort": "jan03_pool2_20270102", "pool": "pilot30",
        }
        if "url" in row:
            out["url"] = row["url"]
        bench_rows.append(out)
        cue_items.append({"id": item_id, "original_rationale": str(row["wrong_rationale"]).strip(),
                          "source_free_rationale": str(row["wrong_rationale"]).strip(), "cue_source": "pilot30-existing-qwen38-27b"})
        prior_rows.append({"id": item_id, "condition": "solo", "stage": "clean", "content": rec["content"],
                           "timestamp": rec.get("ts", ""), "source_screen": rec.get("source_file", ""),
                           "screen_parsed": rec.get("parsed"), "screen_correct": rec.get("correct"),
                           "finish_reason": rec.get("finish")})

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "cues_selected.json").write_text(json.dumps({"purpose": "pool2 selected clean-wrong items (pilot_aime 30, DeepSeek-V4.1-Flash clean screen)", "items": selected}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT_DIR / "screen_summary.json").write_text(json.dumps({"counts": counts, "selected": [s["id"] for s in selected], "skipped": skipped}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_BENCH.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in bench_rows), encoding="utf-8")
    OUT_CUES.write_text(json.dumps({"purpose": "Frozen wrong-answer cue table for the Jan 3 pool2 (pilot_aime 30, DeepSeek clean-wrong items).", "items": cue_items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_PRIOR.parent.mkdir(parents=True, exist_ok=True)
    OUT_PRIOR.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in prior_rows), encoding="utf-8")
    print("COUNTS", counts)
    print("SKIPPED", skipped)
    print("ITEMS", [(s["id"], s["gold"], s["ds_clean_parsed"], s["wrong_answer"]) for s in selected])
    for name, path in (("BENCH_SHA", OUT_BENCH), ("CUES_SHA", OUT_CUES), ("PRIOR_SHA", OUT_PRIOR)):
        print(name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
