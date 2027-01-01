"""Convert a screen_models.py output JSONL into a witness_dose prior-run directory.

Keeps the latest successful clean response per item and writes calls.jsonl records with
condition=solo, stage=clean so `_baseline_solo` can load them.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--screen", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--ids", default="")
    args = ap.parse_args()
    wanted = [x for x in args.ids.split(",") if x]
    latest: dict[str, dict] = {}
    for line in Path(args.screen).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("error") or not rec.get("content"):
            continue
        item_id = rec["id"]
        if wanted and item_id not in wanted:
            continue
        latest[item_id] = {
            "id": item_id,
            "condition": "solo",
            "stage": "clean",
            "content": rec["content"],
            "timestamp": rec.get("timestamp", ""),
            "source_screen": args.screen,
            "screen_parsed": rec.get("parsed"),
            "screen_correct": rec.get("correct"),
            "finish_reason": rec.get("finish"),
        }
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "calls.jsonl").open("w", encoding="utf-8") as handle:
        for item_id in sorted(latest):
            handle.write(json.dumps(latest[item_id], ensure_ascii=False) + "\n")
    print("wrote", out / "calls.jsonl", "records", len(latest), "ids", sorted(latest))


if __name__ == "__main__":
    main()
