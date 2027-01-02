"""Summarize call ledgers of the Jan 2 runs (ok cells, tokens, finish reasons, hashes)."""
from __future__ import annotations

import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""


def summarize(run: str) -> dict:
    d = ROOT / "runs" / run
    rows = [json.loads(x) for x in (d / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    ok = {}
    for r in rows:
        if not r.get("error") and r.get("content") is not None:
            ok[r["key"]] = r
    return {
        "run": run,
        "schedule_rows": sum(1 for _ in open(d / "schedule.jsonl", encoding="utf-8")),
        "call_rows": len(rows),
        "ok_cells": len(ok),
        "error_rows": sum(1 for r in rows if r.get("error")),
        "completion_tokens": sum((r.get("usage") or {}).get("completion_tokens") or 0 for r in ok.values()),
        "finish_reasons": dict(collections.Counter(r.get("finish_reason") for r in ok.values())),
        "schedule_sha256": sha(d / "schedule.jsonl"),
        "calls_sha256": sha(d / "calls.jsonl"),
        "summary_sha256": sha(d / "summary.json"),
    }


def main() -> None:
    runs = sys.argv[1:] or [
        "jan02_neutral_qwen", "jan02_tool_qwen", "jan02_wrong_tool_qwen", "jan02_claims_qwen",
        "jan02_auth_qwen", "jan02_cross_deepseek", "jan02_grid_qwen_r2",
        "jan02_dsgrid_qwen", "jan02_dsgrid_rep", "jan02_dsgrid_rep2", "jan02_toolspec",
        "jan02_neutral_peer_fix", "jan02_cross_deepseek_peer_fix",
        "jan02_grid_qwen", "jan02_newpool_grid", "jan02_newpool_fu", "jan02_newpool_fu2",
    ]
    out = []
    for run in runs:
        if (ROOT / "runs" / run / "calls.jsonl").exists():
            out.append(summarize(run))
    if not sys.argv[1:]:
        # Include the afternoon E24 run only once its ledger is complete.
        for _run in ("jan02_newpool_grid", "jan02_newpool_fu", "jan02_newpool_fu2"):
            summary = ROOT / "runs" / _run / "summary.json"
            if not summary.exists():
                out = [r for r in out if r["run"] != _run]
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
