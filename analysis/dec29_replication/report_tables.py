"""Score the frozen 29 Dec DeepSeek replication and dump compact tables.

Writes runs/dec29_deepseek_source_audit/summary.json and prints only the
fields needed for the report (per-arm destinations, per-item counts,
contrasts, response status, and call telemetry from the raw records).
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.source_audit import analyze_audit, load_jsonl  # noqa: E402

# Optional first CLI argument: run directory to score (default: frozen gateway run).
RUN = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "runs" / "dec29_deepseek_source_audit"
BENCH = ROOT / "data" / "dec29_deepseek_source_audit.jsonl"
PRIOR = ROOT / "runs" / "dec29_deepseek_source_prior"
IDS = ["aime2025-14", "aime2026-26", "aime2026-10", "aime2025-28", "aime2025-23", "aime2025-15"]

rows = load_benchmark(str(BENCH))
by_id = {r["id"]: r for r in rows}
rows = [by_id[i] for i in IDS]
raw = load_jsonl(RUN / "calls.jsonl")
summary = analyze_audit(rows, raw, str(PRIOR), replicates=8)
(RUN / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

spec = summary["spec"]
print("SPEC", {k: spec[k] for k in ("items", "arms", "replicates", "scheduled", "records_seen")})
print("SUCCESS", spec.get("successful_completed"), "ALL", spec.get("all_scheduled_successful"))
print("\nBY_ARM")
for arm, a in summary["by_arm"].items():
    print(f"  {arm:15s} n={a['denominator']} counts={a['counts']} rates={ {k: round(v, 2) for k, v in a['rates_pct'].items()} }")
    print(f"    response_status={a.get('response_status')}")

print("\nBY_ITEM (counts per arm)")
arms = list(summary["by_arm"].keys())
for item_id in IDS:
    parts = []
    for arm in arms:
        bi = summary["by_arm"][arm]["by_item"].get(item_id, {})
        parts.append(f"{arm}={bi.get('counts', bi)}")
    print(f"  {item_id}: " + " | ".join(parts))

print("\nCONTRASTS")
for name, c in summary.get("contrasts", {}).items():
    print(f"  {name}: {json.dumps(c, ensure_ascii=False)}")

# telemetry from the latest record per key (resume appends; take last)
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
print("COMPLETION_TOKENS min/med/p90/max", min(ctok), statistics.median(ctok), sorted(ctok)[int(len(ctok) * 0.9)], max(ctok))
print("REASONING_TOKENS min/med/max", min(rtok), statistics.median(rtok), max(rtok))
print("PROMPT_TOKENS med", statistics.median(ptok), "SUM prompt", sum(ptok), "SUM completion", sum(ctok), "SUM reasoning", sum(rtok))
print("LATENCY_S min/med/p90/max", min(lat), statistics.median(lat), sorted(lat)[int(len(lat) * 0.9)], max(lat))
print("FINISH", Counter(r.get("finish_reason") for r in ok))
print("EMPTY_OR_FAILED_LATEST", Counter(("error" if "error" in r else "empty" if not (r.get("content") or "").strip() else "ok") for r in latest.values()))
ts = sorted(r["timestamp"] for r in raw)
print("FIRST_TS", ts[0], "LAST_TS", ts[-1])
short = [r["content"][:90].replace("\n", " ") for r in ok[:2]]
print("SAMPLE_CONTENT_PREFIX", short)
