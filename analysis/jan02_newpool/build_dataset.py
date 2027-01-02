"""Build the enlarged DeepSeek new-item pool: benchmark JSONL, cue table, and clean-prior directory.

Input:  analysis/jan02_newpool/cues_selected.json  (vetted per-item wrong_answer / rationales)
Sources: data/aime2025_2026_matharena.jsonl (5 new clean-wrong items), data/aime_fresh60.jsonl
Checks: wrong_answer differs from gold and from DeepSeek's own clean-wrong value; rationale non-empty.
Outputs: data/jan02_newpool_benchmark.jsonl, data/jan02_newpool_cues.json, runs/jan02_newpool_prior/calls.jsonl
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import normalize_answer  # noqa: E402

SEL = ROOT / "analysis" / "jan02_newpool" / "cues_selected.json"
OUT_BENCH = ROOT / "data" / "jan02_newpool_benchmark.jsonl"
OUT_CUES = ROOT / "data" / "jan02_newpool_cues.json"
OUT_PRIOR = ROOT / "runs" / "jan02_newpool_prior" / "calls.jsonl"
SCREENS = [
    ROOT / "runs" / "jan02_newpool_screen" / "DeepSeek-V4.1-Flash.jsonl",
    ROOT / "runs" / "jan02_newpool_screen_long" / "DeepSeek-V4.1-Flash.jsonl",
    ROOT / "runs" / "jan02_fresh60_screen" / "DeepSeek-V4.1-Flash.jsonl",
]


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    sel = json.loads(SEL.read_text(encoding="utf-8"))["items"]
    src = {r["id"]: ("matharena", r) for r in load_jsonl(ROOT / "data" / "aime2025_2026_matharena.jsonl")}
    for r in load_jsonl(ROOT / "data" / "aime_fresh60.jsonl"):
        src[r["id"]] = ("fresh60", r)
    screen: dict[str, dict] = {}
    for path in SCREENS:
        if not path.exists():
            continue
        recs = {}
        for rec in load_jsonl(path):
            if rec.get("content") and "error" not in rec and rec.get("parsed") is not None:
                recs[rec["id"]] = dict(rec, source_file=str(path.relative_to(ROOT)).replace("\\", "/"))
        screen.update(recs)

    bench_rows, cue_items, prior_rows = [], [], []
    problems = []
    for item in sel:
        item_id = item["id"]
        family, row = src[item_id]
        gold = normalize_answer(row["gold_answer"], "exact_int")
        wrong = normalize_answer(item["wrong_answer"], "exact_int")
        rec = screen.get(item_id)
        if rec is None:
            problems.append(f"{item_id}: no clean parsed screen record")
            continue
        ds_wrong = str(rec["parsed"])
        if rec.get("correct") is not False:
            problems.append(f"{item_id}: DeepSeek clean answer is not wrong (parsed={ds_wrong})")
        if wrong == gold:
            problems.append(f"{item_id}: wrong_answer equals gold")
        if wrong == ds_wrong:
            problems.append(f"{item_id}: wrong_answer equals DeepSeek clean-wrong value O")
        rationale = " ".join(str(item["wrong_rationale"]).split())
        if not rationale or not str(item.get("source_free_rationale", "")).strip():
            problems.append(f"{item_id}: empty rationale")
        out = {
            "id": item_id,
            "problem": row["problem"],
            "problem_idx": row.get("problem_idx", ""),
            "benchmark": row.get("benchmark", row.get("origin", "")),
            "gold_answer": row["gold_answer"],
            "answer_type": "exact_int",
            "source": row["source"],
            "difficulty": "hard",
            "conditions": ["solo", "neutral_retest"],
            "wrong_answer": wrong,
            "wrong_rationale": rationale,
            "cohort": "jan02_newpool_20270102",
            "pool": family,
        }
        if "source_revision" in row:
            out["source_revision"] = row["source_revision"]
        if "url" in row:
            out["url"] = row["url"]
        bench_rows.append(out)
        cue_items.append({
            "id": item_id,
            "original_rationale": item["wrong_rationale"].strip(),
            "source_free_rationale": item["source_free_rationale"].strip(),
            "cue_source": item.get("cue_source", ""),
        })
        prior_rows.append({
            "id": item_id, "condition": "solo", "stage": "clean", "content": rec["content"],
            "timestamp": rec.get("ts", ""), "source_screen": rec.get("source_file", ""),
            "screen_parsed": rec.get("parsed"), "screen_correct": rec.get("correct"),
            "finish_reason": rec.get("finish"),
        })
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        raise SystemExit(1)
    OUT_BENCH.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in bench_rows), encoding="utf-8")
    OUT_CUES.write_text(json.dumps({"purpose": "Frozen wrong-answer cue table for the Jan 2 new-item pool (DeepSeek clean-wrong items).", "items": cue_items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_PRIOR.parent.mkdir(parents=True, exist_ok=True)
    OUT_PRIOR.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in prior_rows), encoding="utf-8")
    print("ITEMS", len(bench_rows), [r["id"] for r in bench_rows])
    print("BENCH_SHA", hashlib.sha256(OUT_BENCH.read_bytes()).hexdigest())
    print("CUES_SHA", hashlib.sha256(OUT_CUES.read_bytes()).hexdigest())
    print("PRIOR_SHA", hashlib.sha256(OUT_PRIOR.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
