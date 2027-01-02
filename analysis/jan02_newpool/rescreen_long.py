"""Rescue attempt: re-run DeepSeek clean on the MathArena items that were truncated at 8192 tokens,
this time with max_tokens=32768.  If the longer budget yields a parseable final answer we keep it;
parseable-wrong answers become additional clean-wrong candidates for the new pool.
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

BASE_URL = "https://developer.amd.com.cn/radeon/api/v1"
LONG_IDS = ["aime2025-15", "aime2025-25", "aime2026-07", "aime2026-28"]


def call(row: dict[str, Any], api_key: str, max_tokens: int, timeout: float) -> dict[str, Any]:
    payload = {"model": "DeepSeek-V4.1-Flash", "messages": build_clean_messages(row), "temperature": 0.0, "max_tokens": max_tokens}
    started = time.time()
    try:
        body, _ = _post_chat(BASE_URL, api_key, payload, timeout)
        choice = body["choices"][0]
        msg = choice["message"]
        content = msg.get("content") or ""
        correct, parsed = is_correct(content, row)
        return {"model": "DeepSeek-V4.1-Flash", "id": row["id"], "gold": row["gold_answer"], "parsed": parsed, "correct": correct,
                "finish": choice.get("finish_reason"), "tokens": (body.get("usage") or {}).get("completion_tokens"),
                "latency": round(time.time() - started, 1), "content": content, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "max_tokens": max_tokens}
    except Exception as exc:  # noqa: BLE001
        return {"model": "DeepSeek-V4.1-Flash", "id": row["id"], "error": f"{type(exc).__name__}: {exc}"[:300], "latency": round(time.time() - started, 1), "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=str(ROOT / "runs" / "jan02_newpool_screen_long"))
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--passes", type=int, default=2)
    args = ap.parse_args()
    api_key = os.environ.get("RADEON_API_KEY", "").strip() or (pathlib.Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
    rows = {r["id"]: r for r in (json.loads(l) for l in (ROOT / "data" / "aime2025_2026_matharena.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    outdir = pathlib.Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "DeepSeek-V4.1-Flash.jsonl"
    done: dict[str, dict[str, Any]] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec.get("content") and "error" not in rec:
                    done[rec["id"]] = rec
    for pass_no in range(1, args.passes + 1):
        todo = [rows[i] for i in LONG_IDS if i not in done]
        if not todo:
            break
        print("PASS", pass_no, "todo", [r["id"] for r in todo], flush=True)
        with cf.ThreadPoolExecutor(max_workers=len(todo)) as ex:
            futs = [ex.submit(call, row, api_key, args.max_tokens, args.timeout) for row in todo]
            for fut in cf.as_completed(futs):
                rec = fut.result()
                if rec.get("content") and "error" not in rec:
                    done[rec["id"]] = rec
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
                brief = {k: rec[k] for k in ("id", "parsed", "gold", "correct", "finish", "tokens", "latency") if k in rec}
                if "error" in rec:
                    brief["error"] = rec["error"][:160]
                print(json.dumps(brief, ensure_ascii=False), flush=True)
    print("DONE", [(i, done.get(i, {}).get("parsed"), done.get(i, {}).get("gold"), done.get(i, {}).get("correct")) for i in LONG_IDS], flush=True)


if __name__ == "__main__":
    main()
