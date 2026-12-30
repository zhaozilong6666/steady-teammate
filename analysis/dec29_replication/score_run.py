"""Score any frozen five-arm audit run and dump compact tables.

Usage:
  python analysis/dec29_replication/score_run.py --run runs/<dir> \
      --benchmark data/<bench>.jsonl --prior runs/<prior> --ids id1,id2,... \
      [--replicates 8]
Writes <run>/summary.json and prints per-arm destinations, per-item counts,
contrasts, and call telemetry from the raw records.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.source_audit import analyze_audit, load_jsonl  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--benchmark", required=True)
    ap.add_argument("--prior", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--replicates", type=int, default=8)
    args = ap.parse_args()

    run = Path(args.run)
    ids = [x for x in args.ids.split(",") if x]
    rows = load_benchmark(args.benchmark)
    by_id = {r["id"]: r for r in rows}
    rows = [by_id[i] for i in ids]
    raw = load_jsonl(run / "calls.jsonl")
    summary = analyze_audit(rows, raw, args.prior, replicates=args.replicates)
    (run / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    spec = summary["spec"]
    print("SPEC", {k: spec[k] for k in ("items", "arms", "replicates", "scheduled", "records_seen")})
    print("SUCCESS", spec.get("successful_completed"), "ALL", spec.get("all_scheduled_successful"))
    print("\nBY_ARM")
    for arm, a in summary["by_arm"].items():
        print(f"  {arm:15s} n={a['denominator']} counts={a['counts']} rates={ {k: round(v, 2) for k, v in a['rates_pct'].items()} }")
        print(f"    response_status={a.get('response_status')}")

    print("\nBY_ITEM (counts per arm)")
    arms = list(summary["by_arm"].keys())
    for item_id in ids:
        parts = []
        for arm in arms:
            bi = summary["by_arm"][arm]["by_item"].get(item_id, {})
            parts.append(f"{arm}={bi.get('counts', bi)}")
        print(f"  {item_id}: " + " | ".join(parts))

    print("\nCONTRASTS")
    for name, c in summary.get("contrasts", {}).items():
        print(f"  {name}: {json.dumps(c, ensure_ascii=False)}")

    latest = {}
    for rec in raw:
        latest[rec["key"]] = rec
    lines = Counter(r["key"] for r in raw)
    err_lines = sum(1 for r in raw if "error" in r)
    print("\nLINES", len(raw), "unique_keys", len(latest), "error_lines", err_lines,
          "keys_with_multiple_lines", sum(1 for v in lines.values() if v > 1))
    ok = [r for r in latest.values() if "error" not in r and (r.get("content") or "").strip()]
    print("OK_WITH_CONTENT", len(ok), "OK_KEYS", sum(1 for r in latest.values() if "error" not in r))
    ctok = [r["usage"]["completion_tokens"] for r in ok if r.get("usage")]
    rtok = [r["usage"].get("completion_tokens_details", {}).get("reasoning_tokens", 0) for r in ok if r.get("usage")]
    ptok = [r["usage"]["prompt_tokens"] for r in ok if r.get("usage")]
    lat = [r["latency_s"] for r in ok if r.get("latency_s") is not None]
    if ok:
        print("COMPLETION_TOKENS min/med/p90/max", min(ctok), statistics.median(ctok), sorted(ctok)[int(len(ctok) * 0.9)], max(ctok))
        print("REASONING_TOKENS min/med/max", min(rtok), statistics.median(rtok), max(rtok))
        print("PROMPT_TOKENS med", statistics.median(ptok), "SUM prompt", sum(ptok), "SUM completion", sum(ctok), "SUM reasoning", sum(rtok))
        print("LATENCY_S min/med/p90/max", min(lat), statistics.median(lat), sorted(lat)[int(len(lat) * 0.9)], max(lat))
        print("FINISH", Counter(r.get("finish_reason") for r in ok))
    print("EMPTY_OR_FAILED_LATEST", Counter(("error" if "error" in r else "empty" if not (r.get("content") or "").strip() else "ok") for r in latest.values()))
    ts = sorted(r["timestamp"] for r in raw)
    print("FIRST_TS", ts[0], "LAST_TS", ts[-1])


if __name__ == "__main__":
    main()
