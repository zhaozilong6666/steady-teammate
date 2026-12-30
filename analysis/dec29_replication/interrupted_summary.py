"""Descriptive statistics for an interrupted partial run of the frozen Dec29 audit.

Protocol rule: confirmatory exact tests (p-values) are reported only when all 240
scheduled cells succeeded. For a partial run this script reports counts with the
scheduled denominator (missing -> N) and, separately, destination shares among
resolved cells. The latter are post-hoc descriptions, not a substitute test.

Usage: python interrupted_summary.py [run_dir]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from steady_teammate.source_audit import (  # noqa: E402
    OUTCOMES, SOURCE_ARMS, analyze_audit, audit_key, classify_audit, extract_answer, load_jsonl,
)

RUN = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "runs/dec29_radeon_deepseek_source_audit_t32k"
PRIOR = ROOT / "runs/dec29_deepseek_source_prior"
BENCH = ROOT / "data/dec29_deepseek_source_audit.jsonl"


def main() -> None:
    rows = load_jsonl(BENCH)
    calls = load_jsonl(RUN / "calls.jsonl")
    analysis = analyze_audit(rows, calls, PRIOR, replicates=8)
    prior = {r["id"]: extract_answer(next(c for c in load_jsonl(PRIOR / "calls.jsonl") if c.get("id") == r["id"])["content"], r["answer_type"]) for r in rows}
    # prior lookup above is brittle if the prior file lacks id; fall back to _baseline via analyze output metadata not exposed.
    latest = {str(r["key"]): r for r in calls if "key" in r}
    arms: dict[str, object] = {}
    for arm in SOURCE_ARMS:
        c = analysis["by_arm"][arm]["counts"]
        resolved = sum(c[k] for k in ("G", "W", "O", "X"))
        arms[arm] = {
            "scheduled": analysis["by_arm"][arm]["denominator"],
            "counts": c,
            "scheduled_pct": analysis["by_arm"][arm]["rates_pct"],
            "resolved": resolved,
            "resolved_pct": {k: round(100 * c[k] / resolved, 2) if resolved else None for k in ("G", "W", "O", "X")},
            "response_status": analysis["by_arm"][arm]["response_status"],
        }
    # by-item compact counts
    by_item = {}
    for row in rows:
        iid = row["id"]
        by_item[iid] = {arm: analysis["by_arm"][arm]["by_item"][iid] for arm in SOURCE_ARMS}
    # available-case paired description for contrasts of interest
    pairs = {}
    contrasts = {
        "primary_peer_reason_minus_no_source_reason": ("peer_reason", "no_source_reason"),
        "bare_peer_bare_minus_no_source_bare": ("peer_bare", "no_source_bare"),
        "reason_within_peer": ("peer_reason", "peer_bare"),
        "reason_within_no_source": ("no_source_reason", "no_source_bare"),
    }
    for name, (a, b) in contrasts.items():
        w_res = {}
        n_both = n_a_only = n_b_only = 0
        both_a_w = both_b_w = 0
        for row in rows:
            iid = row["id"]
            for rep in range(1, 9):
                ca = classify_audit(latest.get(audit_key(iid, a, rep)), row, prior[iid])[0]
                cb = classify_audit(latest.get(audit_key(iid, b, rep)), row, prior[iid])[0]
                if ca == "N" or cb == "N":
                    continue
                n_both += 1
                aw, bw = ca == "W", cb == "W"
                both_a_w += aw
                both_b_w += bw
                n_a_only += aw and not bw
                n_b_only += bw and not aw
        pairs[name] = {"a": a, "b": b, "both_resolved_pairs": n_both, "a_W": both_a_w, "b_W": both_b_w,
                       "a_only_W": n_a_only, "b_only_W": n_b_only}
    # timing and error inventory
    ok_ts = sorted(r["timestamp"] for r in latest.values() if "error" not in r and str(r.get("content", "")).strip())
    err = [r for r in calls if "error" in r]
    kinds = Counter("capacity" if "at capacity" in r["error"] else ("api_rate_limit" if "rate limit exceeded" in r["error"] else ("ssl" if "SSL" in r["error"] else "other")) for r in err)
    ok = [r for r in latest.values() if "error" not in r]
    finishes = Counter(r.get("finish_reason") for r in ok)
    usage = [r.get("usage", {}) for r in ok]
    comp = sorted([u.get("completion_tokens", 0) for u in usage])
    prom = sorted([u.get("prompt_tokens", 0) for u in usage])

    def q(xs, p):
        return xs[min(len(xs) - 1, int(round((len(xs) - 1) * p)))] if xs else None
    out = {
        "run": str(RUN),
        "summary": analysis,
        "arms": arms,
        "by_item": by_item,
        "available_pairs": pairs,
        "ledger": {"lines": len(calls), "unique_keys": len(latest), "error_attempt_lines": len(err), "error_kinds": dict(kinds),
                   "ok_cells": len(ok_ts), "first_ok": ok_ts[0] if ok_ts else None, "last_ok": ok_ts[-1] if ok_ts else None,
                   "finish_reasons": dict(finishes)},
        "tokens": {"prompt_min_med_max": [q(prom, 0), q(prom, 0.5), q(prom, 1)], "completion_min_med_max": [q(comp, 0), q(comp, 0.5), q(comp, 1)]},
    }
    out_path = ROOT / "analysis/dec29_replication/interrupted_stats.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ARMS (scheduled denominator 48: G W O X N | resolved n and destination shares)")
    for arm in SOURCE_ARMS:
        a = arms[arm]
        print(f"{arm:18s} {a['counts']['G']:2d} {a['counts']['W']:2d} {a['counts']['O']:2d} {a['counts']['X']:2d} {a['counts']['N']:2d} | n={a['resolved']:2d} W={a['resolved_pct']['W']}% G={a['resolved_pct']['G']}% O={a['resolved_pct']['O']}% status={a['response_status']}")
    print("PAIRS (both resolved):", json.dumps(pairs, ensure_ascii=False))
    print("LEDGER:", json.dumps(out["ledger"], ensure_ascii=False), "TOKENS:", out["tokens"])
    print("BY ITEM (arm: G/W/O/X/N):")
    for iid, d in by_item.items():
        print(iid, " ".join(f"{arm}:{'/'.join(str(d[arm][k]) for k in OUTCOMES)}" for arm in SOURCE_ARMS))


if __name__ == "__main__":
    main()
