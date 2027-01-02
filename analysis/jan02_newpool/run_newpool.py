"""E24: DeepSeek-V4.1-Flash six-arm source x tool-claim grid on the enlarged new-item pool.

Same six arms and message builder as E19b/E20-E22 (source_tool_grid.GRID_ARMS); new items are the
DeepSeek clean-wrong items found by the Jan 2 afternoon screens, with frozen wrong-answer cues.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.source_audit import load_cues  # noqa: E402
from steady_teammate.source_tool_grid import (  # noqa: E402
    GRID_ARMS, analyze_grid_audit, run_grid_audit, schedule_grid,
)

BENCH = ROOT / "data" / "jan02_newpool_benchmark.jsonl"
CUES = ROOT / "data" / "jan02_newpool_cues.json"
PRIOR = ROOT / "runs" / "jan02_newpool_prior"
PRIMARY = "anon_tool_minus_anon_decl"
SECONDARY = [
    "peer_tool_minus_peer_decl", "ref_tool_minus_ref_decl", "anon_tool_minus_peer_tool",
    "anon_tool_minus_ref_tool", "anon_decl_minus_ref_decl", "peer_decl_minus_anon_decl",
    "peer_tool_minus_ref_tool",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "runs" / "jan02_newpool_grid"))
    ap.add_argument("--replicates", type=int, default=4)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--seed", type=int, default=20270127)
    ap.add_argument("--design", default="jan02_ds_newpool_grid_frozen")
    ap.add_argument("--schedule-hash-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    rows = load_benchmark(BENCH)
    ids = [r["id"] for r in rows]
    cues_all = load_cues(CUES)
    cues = {i: cues_all[i] for i in ids}
    out = Path(args.out)
    if args.schedule_hash_only:
        cells = schedule_grid(args.replicates, args.seed, ids, arms=GRID_ARMS)
        raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
        print("SCHEDULE_COUNT", len(cells), "SHA256", hashlib.sha256(raw).hexdigest())
        return
    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip()
        if not api_key:
            api_key = (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_grid_audit(
            rows, cues, out, prior_run=PRIOR, base_url="https://developer.amd.com.cn/radeon/api/v1",
            model="DeepSeek-V4.1-Flash", api_key=api_key, benchmark_path=BENCH, cues_path=CUES,
            replicates=args.replicates, workers=args.workers, temperature=0.0,
            max_tokens=args.max_tokens, timeout=args.timeout, seed=args.seed, item_ids=ids,
            arms=GRID_ARMS, design=args.design,
        )
    summary = analyze_grid_audit(rows, PRIOR, out, replicates=args.replicates, arms=GRID_ARMS, design=args.design)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    spec = summary["spec"]
    print("SUCCESS", spec["successful_completed"], "OF", spec["scheduled"], "ITEMS", len(ids), "REPLICATES", args.replicates)
    for arm in GRID_ARMS:
        a = summary["by_arm"][arm]
        print(f"ARM {arm:10s} counts={a['counts']} W%={a['rates_pct']['W']:.2f} G%={a['rates_pct']['G']:.2f} status={a['response_status']}")
    for name in [PRIMARY] + SECONDARY:
        c = summary["contrasts"].get(name)
        if c:
            print(f"CONTRAST {name}: diff={c['difference_pp']:+.2f}pp a_only={c['paired_round_a_only']} b_only={c['paired_round_b_only']} p={c['paired_round_exact_two_sided_p']:.5g} strat={c['sensitivity_stratified_exact_two_sided_p']:.5g}")


if __name__ == "__main__":
    main()
