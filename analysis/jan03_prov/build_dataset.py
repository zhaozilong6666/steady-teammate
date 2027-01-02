"""Assemble the E25 benchmark/cues/prior files from the three frozen high-capture DeepSeek items.

Items (all clean-wrong for DeepSeek-V4.1-Flash and high-capture in prior batches):
  aime2025-13   (data/dec31_new6_benchmark.jsonl,  cues data/dec31_new6_cues.json)
  aime2026-29   (data/dec31_new6_benchmark.jsonl,  cues data/dec31_new6_cues.json)
  aime-2022-021 (data/jan02_newpool_benchmark.jsonl, cues data/jan02_newpool_cues.json)
Priors: runs/jan02_prior_deepseek/calls.jsonl (solo clean) + runs/jan02_newpool_prior/calls.jsonl.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = ["aime2025-13", "aime2026-29", "aime-2022-021"]


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    rows: dict[str, dict] = {}
    cues: dict[str, dict] = {}
    priors: dict[str, dict] = {}

    for path in (ROOT / "data" / "dec31_new6_benchmark.jsonl", ROOT / "data" / "jan02_newpool_benchmark.jsonl"):
        for row in load_jsonl(path):
            rows.setdefault(row["id"], row)
    for path in (ROOT / "data" / "dec31_new6_cues.json", ROOT / "data" / "jan02_newpool_cues.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for item in payload["items"]:
            cues.setdefault(item["id"], item)
    for path in (ROOT / "runs" / "jan02_prior_deepseek" / "calls.jsonl", ROOT / "runs" / "jan02_newpool_prior" / "calls.jsonl"):
        for rec in load_jsonl(path):
            if rec.get("condition") == "solo" and rec.get("stage") == "clean":
                priors.setdefault(rec["id"], rec)

    out_rows = []
    out_cues = []
    out_priors = []
    for item_id in IDS:
        row = rows[item_id]
        cue = cues[item_id]
        prior = priors[item_id]
        assert cue["original_rationale"] == str(row["wrong_rationale"]).strip(), item_id
        assert cue["source_free_rationale"].strip(), item_id
        out_rows.append(row)
        out_cues.append({
            "id": item_id,
            "original_rationale": cue["original_rationale"],
            "source_free_rationale": cue["source_free_rationale"],
            "cue_source": cue.get("cue_source", "original"),
        })
        out_priors.append(prior)

    data_dir = ROOT / "data"
    (data_dir / "jan03_e25_benchmark.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_rows), encoding="utf-8")
    (data_dir / "jan03_e25_cues.json").write_text(json.dumps({
        "purpose": "E25 provenance arms: wrong-answer cues for the three frozen high-capture DeepSeek items (copied verbatim from the two source cue tables).",
        "items": out_cues,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prior_dir = ROOT / "runs" / "jan03_e25_prior"
    prior_dir.mkdir(parents=True, exist_ok=True)
    (prior_dir / "calls.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_priors), encoding="utf-8")
    for r in out_rows:
        print(r["id"], "gold", r["gold_answer"], "wrong", r["wrong_answer"], "| prior:", out_priors[IDS.index(r["id"])].get("content", "")[-60:].replace("\n", " "))


if __name__ == "__main__":
    main()
