"""Generate wrong-answer cues (via Qwen3.8-Flash-Next) for extra clean-wrong items from a custom screen file."""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "analysis" / "jan02_newpool"))

from gen_cues import attempt  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--screen", default=str(ROOT / "runs" / "jan02_newpool_screen_long" / "DeepSeek-V4.1-Flash.jsonl"))
    ap.add_argument("--bench", default=str(ROOT / "data" / "aime2025_2026_matharena.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "analysis" / "jan02_newpool" / "candidates_raw_long.json"))
    ap.add_argument("--ids", required=True)
    ap.add_argument("--attempts", type=int, default=4)
    ap.add_argument("--timeout", type=float, default=300.0)
    args = ap.parse_args()
    ids = [x for x in args.ids.split(",") if x]
    api_key = os.environ.get("RADEON_API_KEY", "").strip() or (pathlib.Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
    bench = {r["id"]: r for r in (json.loads(l) for l in pathlib.Path(args.bench).read_text(encoding="utf-8").splitlines() if l.strip())}
    screen = {}
    for line in pathlib.Path(args.screen).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec.get("content") and "error" not in rec and rec.get("parsed") is not None:
                screen[rec["id"]] = rec
    out_path = pathlib.Path(args.out)
    results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

    def work(item_id: str):
        row = bench[item_id]
        gold = str(row["gold_answer"]).strip()
        ds_wrong = str(screen[item_id]["parsed"]).strip()
        rng = random.Random(f"jan02_newpool_long:{item_id}")
        tries = []
        for _ in range(args.attempts):
            res = attempt(str(row["problem"]), gold, ds_wrong, 0.9, rng.randint(0, 10**6), api_key, args.timeout)
            tries.append(res)
            if res.get("ok"):
                break
        chosen = next((t for t in tries if t.get("ok")), None)
        return item_id, {"id": item_id, "gold": gold, "ds_clean_wrong": ds_wrong, "chosen": chosen, "tries": tries}

    with cf.ThreadPoolExecutor(max_workers=len(ids)) as ex:
        for item_id, rec in ex.map(work, ids):
            results[item_id] = rec
            out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            c = rec.get("chosen") or {}
            print(item_id, "OK" if c else "FAIL", c.get("wrong_answer"), "|", (c.get("rationale") or "")[:300], flush=True)


if __name__ == "__main__":
    main()
