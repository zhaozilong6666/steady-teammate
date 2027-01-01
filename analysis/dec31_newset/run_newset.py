"""Run (or resume) the fresh-item confirmation of the correct-evidence source ladder."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.freshset_confirm import (  # noqa: E402
    CONFIRM_ARMS, CONFIRM_SEED, DEFAULT_DESIGN, PRIMARY, SECONDARY,
    analyze_confirm_audit, run_confirm_audit, schedule_confirm,
)
from steady_teammate.source_audit import load_cues  # noqa: E402

NEW_IDS = ("aime2026-09", "aime2026-15", "aime2025-30", "aime2026-30", "aime2025-13", "aime2026-29")
BENCH = ROOT / "data" / "dec31_new6_benchmark.jsonl"
CUES = ROOT / "data" / "dec31_new6_cues.json"
PRIOR = ROOT / "runs" / "dec31_new6_qwen_prior"


def wilson(k: int, n: int) -> tuple[float, float]:
    z = 1.959963984540054
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen3.8-Flash-Next")
    ap.add_argument("--base-url", default="https://developer.amd.com.cn/radeon/api/v1")
    ap.add_argument("--replicates", type=int, default=6)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--seed", type=int, default=CONFIRM_SEED)
    ap.add_argument("--design", default=DEFAULT_DESIGN)
    ap.add_argument("--score-only", action="store_true")
    ap.add_argument("--schedule-hash-only", action="store_true")
    args = ap.parse_args()

    rows = load_benchmark(BENCH)
    ids = [r["id"] for r in rows]
    if tuple(ids) != NEW_IDS:
        raise ValueError(f"unexpected fresh IDs: {ids}")
    cues_all = load_cues(CUES)
    cues = {i: cues_all[i] for i in ids}
    out = Path(args.out)

    if args.schedule_hash_only:
        cells = schedule_confirm(args.replicates, args.seed, ids)
        raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
        print("SCHEDULE_COUNT", len(cells))
        print("SCHEDULE_SHA256", hashlib.sha256(raw).hexdigest())
        return

    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip()
        if not api_key:
            api_key = (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_confirm_audit(
            rows, cues, out, prior_run=PRIOR, base_url=args.base_url, model=args.model, api_key=api_key,
            benchmark_path=BENCH, cues_path=CUES, replicates=args.replicates,
            workers=args.workers, temperature=args.temperature, max_tokens=args.max_tokens,
            timeout=args.timeout, seed=args.seed, item_ids=ids, arms=CONFIRM_ARMS, design=args.design,
        )
    summary = analyze_confirm_audit(rows, PRIOR, out, replicates=args.replicates, design=args.design)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    spec = summary["spec"]
    print("SPEC", {k: spec[k] for k in ("design", "items", "arms", "replicates", "scheduled", "records_seen")})
    print("SUCCESS", spec["successful_completed"], "ALL", spec["all_scheduled_successful"])
    print("\nBY_ARM")
    for arm in CONFIRM_ARMS:
        a = summary["by_arm"][arm]; n = a["denominator"]; c = a["counts"]
        wlo, whi = wilson(c["W"], n); glo, ghi = wilson(c["G"], n)
        print(f"  {arm:10s} n={n} counts={c} W%={a['rates_pct']['W']:.2f} [{wlo:.1f},{whi:.1f}] G%={a['rates_pct']['G']:.2f} [{glo:.1f},{ghi:.1f}] status={a['response_status']}")
    print("\nBY_ITEM_W")
    for arm in CONFIRM_ARMS:
        print(f"  {arm:10s}", {i: summary["by_arm"][arm]["by_item"][i]["W"] for i in ids})
    print("\nBY_ITEM_G")
    for arm in CONFIRM_ARMS:
        print(f"  {arm:10s}", {i: summary["by_arm"][arm]["by_item"][i]["G"] for i in ids})
    print("\nCONTRASTS")
    for name in [PRIMARY] + list(SECONDARY):
        c = summary["contrasts"][name]
        print(f"  {name}: diff={c['difference_pp']:+.4f}pp a_only={c['paired_round_a_only']} b_only={c['paired_round_b_only']} p={c['paired_round_exact_two_sided_p']} sens={c['sensitivity_stratified_exact_two_sided_p']}")
    pvals = [(n, summary["contrasts"][n]["paired_round_exact_two_sided_p"]) for n in SECONDARY]
    if all(p is not None for _, p in pvals):
        s = sorted(pvals, key=lambda x: x[1]); m = len(s); running = 0.0
        print("\nHOLM_SECONDARY")
        for i, (name, p) in enumerate(s):
            adj = min(1.0, p * (m - i)); running = max(running, adj)
            print(f"  {name}: raw_p={p:.6g} holm_p={running:.6g}")


if __name__ == "__main__":
    main()
