"""Clean-only AIME screen for the December 29 replication study.

Reads an env-provided RADEON_API_KEY, never persists it. Screens a fixed set of
model × item cells, appends a JSONL call per cell, and skips a cell only when an
earlier record has non-empty content and no error.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import random
import time
from typing import Any

from steady_teammate.probe import build_clean_messages, is_correct
from steady_teammate.runner import _post_chat

ROOT = pathlib.Path(__file__).resolve().parents[2]


def call(model: str, row: dict[str, Any], max_tokens: int) -> dict[str, Any]:
    payload = {
        "model": model,
        "messages": build_clean_messages(row),
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }
    started = time.time()
    try:
        body, _ = _post_chat(
            "https://developer.amd.com.cn/radeon/api/v1",
            os.environ["RADEON_API_KEY"],
            payload,
            420,
        )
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
            "reasoning_len": len(message.get("reasoning") or ""),
            "content": content,
        }
    except Exception as exc:
        return {
            "model": model,
            "id": row["id"],
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "latency": round(time.time() - started, 1),
        }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="+")
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--seed", type=int, default=20261229)
    args = ap.parse_args()

    rows = [json.loads(line) for line in pathlib.Path(args.input).read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = rows[args.offset : args.offset + args.limit]
    # Deterministic interleaving of models and items; stable small prefixes cover
    # all items before any tail is screened.
    rows.sort(key=lambda row: row["id"])
    random.Random(args.seed).shuffle(rows)
    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for model in args.models:
        path = outdir / f"{model.replace('/', '_').replace('\\', '_')}.jsonl"
        done: dict[str, dict[str, Any]] = {}
        if path.exists():
            done = {
                rec["id"]: rec
                for rec in (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
                if rec.get("content") and "error" not in rec
            }
        todo = [row for row in rows if row["id"] not in done]
        with cf.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [executor.submit(call, model, row, args.max_tokens) for row in todo]
            for future in cf.as_completed(futures):
                rec = future.result()
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
                print(json.dumps({key: value for key, value in rec.items() if key != "content"}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
