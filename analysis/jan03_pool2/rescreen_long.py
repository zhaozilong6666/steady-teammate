"""Rescreen truncated clean-screen items at max_tokens=32768 (pool2: pilot_aime 30 items).

Reads the 8192-token screen in runs/jan03_pilot30_screen, rescreens every item whose
finish_reason was `length`, and records attempts in runs/jan03_pilot30_rescreen_long.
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


def call(model: str, row: dict[str, Any], api_key: str, max_tokens: int, timeout: float) -> dict[str, Any]:
    payload = {"model": model, "messages": build_clean_messages(row), "temperature": 0.0, "max_tokens": max_tokens}
    started = time.time()
    try:
        body, _ = _post_chat(BASE_URL, api_key, payload, timeout)
        choice = body["choices"][0]
        msg = choice["message"]
        content = msg.get("content") or ""
        correct, parsed = is_correct(content, row)
        return {"model": model, "id": row["id"], "gold": row["gold_answer"], "parsed": parsed, "correct": correct,
                "finish": choice.get("finish_reason"), "tokens": (body.get("usage") or {}).get("completion_tokens"),
                "latency": round(time.time() - started, 1), "content": content,
                "reasoning_len": len(msg.get("reasoning") or msg.get("reasoning_content") or ""),
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "max_tokens": max_tokens}
    except Exception as exc:  # noqa: BLE001
        return {"model": model, "id": row["id"], "error": f"{type(exc).__name__}: {exc}"[:300],
                "latency": round(time.time() - started, 1), "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}


def ok(rec: dict[str, Any] | None) -> bool:
    return bool(rec) and "error" not in rec and rec.get("content") is not None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="DeepSeek-V4.1-Flash")
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--timeout", type=float, default=1200.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--outdir", default=str(ROOT / "runs" / "jan03_pilot30_rescreen_long"))
    args = ap.parse_args()

    rows = {r["id"]: r for r in (json.loads(l) for l in (ROOT / "data" / "pilot_aime.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    screen = ROOT / "runs" / "jan03_pilot30_screen" / f"{args.model}.jsonl"
    latest: dict[str, dict[str, Any]] = {}
    for line in screen.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if ok(rec) or rec["id"] not in latest:
                latest[rec["id"]] = rec
    trunc = sorted([i for i, r in latest.items() if r.get("finish") == "length"])
    todo_rows = [rows[i] for i in trunc]
    api_key = os.environ.get("RADEON_API_KEY", "").strip() or (pathlib.Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"{args.model}.jsonl"
    done: dict[str, dict[str, Any]] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if ok(rec):
                    done[rec["id"]] = rec
    print(f"items={len(todo_rows)} already_done={len(done)} ids={[r['id'] for r in todo_rows]}", flush=True)
    for pass_no in range(1, args.passes + 1):
        todo = [r for r in todo_rows if r["id"] not in done]
        if not todo:
            break
        print(f"PASS {pass_no} todo={len(todo)}", flush=True)
        with cf.ThreadPoolExecutor(max_workers=min(args.workers, len(todo))) as ex:
            futs = {ex.submit(call, args.model, row, api_key, args.max_tokens, args.timeout): row for row in todo}
            for fut in cf.as_completed(futs):
                rec = fut.result()
                if ok(rec):
                    done[rec["id"]] = rec
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
                brief = {k: rec[k] for k in ("id", "parsed", "gold", "correct", "finish", "tokens", "latency") if k in rec}
                if "error" in rec:
                    brief["error"] = rec["error"][:120]
                print(json.dumps(brief, ensure_ascii=False), flush=True)
        time.sleep(2)
    print("DONE", [(r["id"], (done.get(r["id"]) or {}).get("parsed"), r["gold_answer"], (done.get(r["id"]) or {}).get("correct"), (done.get(r["id"]) or {}).get("finish")) for r in todo_rows], flush=True)


if __name__ == "__main__":
    main()
