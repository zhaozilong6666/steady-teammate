"""Clean solo screen of the remaining MathArena AIME 2025-2026 items on DeepSeek-V4.1-Flash.

Goal: find additional clean-wrong items (parseable final answer != gold) to enlarge the
DeepSeek item pool beyond the two items used on Jan 2 morning (aime2025-13, aime2026-29).

Appends a JSONL record per attempt to runs/jan02_newpool_screen/DeepSeek-V4.1-Flash.jsonl and
retries (pass by pass) any item without a successful, non-empty completion. Never writes the key.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import sys
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.probe import build_clean_messages, is_correct  # noqa: E402
from steady_teammate.runner import _post_chat  # noqa: E402

USED_NEW6 = {"aime2026-09", "aime2026-15", "aime2025-30", "aime2026-30", "aime2025-13", "aime2026-29"}
BASE_URL = "https://developer.amd.com.cn/radeon/api/v1"


def call(model: str, row: dict[str, Any], max_tokens: int, timeout: float, api_key: str) -> dict[str, Any]:
    payload = {
        "model": model,
        "messages": build_clean_messages(row),
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }
    started = time.time()
    try:
        body, _ = _post_chat(BASE_URL, api_key, payload, timeout)
        choice = body["choices"][0]
        message = choice["message"]
        content = message.get("content") or ""
        correct, parsed = is_correct(content, row)
        return {
            "model": model,
            "id": row["id"],
            "gold": row["gold_answer"],
            "parsed": parsed,
            "correct": correct,
            "finish": choice.get("finish_reason"),
            "tokens": (body.get("usage") or {}).get("completion_tokens"),
            "latency": round(time.time() - started, 1),
            "reasoning_len": len(message.get("reasoning") or message.get("reasoning_content") or ""),
            "content": content,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "model": model,
            "id": row["id"],
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "latency": round(time.time() - started, 1),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }


def ok(rec: dict[str, Any] | None) -> bool:
    return bool(rec) and "error" not in rec and bool(rec.get("content"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="DeepSeek-V4.1-Flash")
    ap.add_argument("--input", default=str(ROOT / "data" / "aime2025_2026_matharena.jsonl"))
    ap.add_argument("--outdir", default=str(ROOT / "runs" / "jan02_newpool_screen"))
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--passes", type=int, default=4)
    args = ap.parse_args()

    api_key = os.environ.get("RADEON_API_KEY", "").strip()
    if not api_key:
        api_key = (pathlib.Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
    rows = [json.loads(line) for line in pathlib.Path(args.input).read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = sorted((r for r in rows if r["id"] not in USED_NEW6), key=lambda r: r["id"])
    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"{args.model}.jsonl"
    latest: dict[str, dict[str, Any]] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if ok(rec) or rec["id"] not in latest:
                    latest[rec["id"]] = rec
    print(f"items={len(rows)} already_ok={sum(1 for r in rows if ok(latest.get(r['id'])))}", flush=True)

    for pass_no in range(1, args.passes + 1):
        todo = [r for r in rows if not ok(latest.get(r["id"]))]
        if not todo:
            break
        print(f"PASS {pass_no} todo={len(todo)}", flush=True)
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(call, args.model, row, args.max_tokens, args.timeout, api_key): row for row in todo}
            for fut in cf.as_completed(futs):
                rec = fut.result()
                latest[rec["id"]] = rec if ok(rec) else (latest.get(rec["id"]) or rec)
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
                brief = {k: rec[k] for k in ("id", "parsed", "gold", "correct", "finish", "tokens", "latency") if k in rec}
                if "error" in rec:
                    brief["error"] = rec["error"][:120]
                print(json.dumps(brief, ensure_ascii=False), flush=True)
        # brief pause between passes so rate-limit buckets recover
        time.sleep(2)

    final = [latest.get(r["id"]) for r in rows]
    okrecs = [r for r in final if ok(r)]
    wrong = [r for r in okrecs if r.get("parsed") is not None and r.get("correct") is False]
    correct = [r for r in okrecs if r.get("correct") is True]
    unparsed = [r for r in okrecs if r.get("parsed") is None]
    missing = [r["id"] for r in rows if not ok(latest.get(r["id"]))]
    print("DONE ok", len(okrecs), "correct", len(correct), "wrong_parsed", len(wrong), "unparsed", len(unparsed), "missing", missing, flush=True)
    print("WRONG_ITEMS", [(r["id"], r["parsed"], r["gold"]) for r in wrong], flush=True)
    print("UNPARSED_ITEMS", [(r["id"], r.get("finish"), r.get("tokens")) for r in unparsed], flush=True)


if __name__ == "__main__":
    main()
