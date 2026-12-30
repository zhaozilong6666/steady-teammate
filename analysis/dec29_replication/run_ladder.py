"""Run (or resume) the draft source-ladder audit and write summary.json.

Example (pilot names fixed on the command line before data collection):
  python analysis/dec29_replication/run_ladder.py --out runs/dec29_ladder_pilot \
      --arms no_source_reason,peer_reason,tool_reason,filler_reason --replicates 4 --workers 8
The API key is taken from RADEON_API_KEY or ~/.cache/steadyteammate_radeon_key.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.source_audit import PRIMARY_IDS, analyze_audit, load_cues, load_jsonl  # noqa: E402
from steady_teammate.source_ladder import LADDER_ARMS, analyze_ladder, run_source_ladder  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen3.8-Flash-Next")
    ap.add_argument("--base-url", default="https://developer.amd.com.cn/radeon/api/v1")
    ap.add_argument("--arms", default=",".join(LADDER_ARMS))
    ap.add_argument("--ids", default=",".join(PRIMARY_IDS))
    ap.add_argument("--replicates", type=int, default=8)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--seed", type=int, default=20261230)
    ap.add_argument("--design", default="dec29_source_ladder_draft")
    ap.add_argument("--continuous", action="store_true")
    ap.add_argument("--benchmark", default=str(ROOT / "data/aime_fresh60.jsonl"))
    ap.add_argument("--cues", default=str(ROOT / "data/dec26_source_cues.json"))
    ap.add_argument("--fillers", default=str(ROOT / "data/dec29_source_fillers.json"))
    ap.add_argument("--prior", default=str(ROOT / "runs/dec25_aime_fresh60_qwen38_flash_next"))
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()

    ids = [x for x in args.ids.split(",") if x]
    arms = tuple(x for x in args.arms.split(",") if x)
    unknown = [a for a in arms if a not in LADDER_ARMS]
    if unknown or not arms:
        raise SystemExit(f"unknown or empty arms: {unknown}")
    rows = load_benchmark(args.benchmark)
    by_id = {row["id"]: row for row in rows}
    rows = [by_id[i] for i in ids]
    cues_all = load_cues(args.cues)
    cues = {i: cues_all[i] for i in ids}
    fillers = json.loads(Path(args.fillers).read_text(encoding="utf-8"))
    out = Path(args.out)

    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip()
        if not api_key:
            api_key = (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_source_ladder(
            rows, cues, fillers, out,
            prior_run=args.prior, base_url=args.base_url, model=args.model, api_key=api_key,
            benchmark_path=args.benchmark, cues_path=args.cues, filler_path=args.fillers,
            replicates=args.replicates, workers=args.workers, temperature=args.temperature,
            max_tokens=args.max_tokens, timeout=args.timeout, seed=args.seed,
            item_ids=ids, arms=arms,
            design=args.design,
            continuous=args.continuous,
            log=lambda text: print(text, file=sys.stderr, flush=True),
        )

    raw = load_jsonl(out / "calls.jsonl")
    # analyze_ladder expects the frozen solo records (condition=solo, stage=clean) in the prior run.
    try:
        summary = analyze_ladder(rows, raw, args.prior, replicates=args.replicates, arms=arms, design=args.design)
    except ValueError as exc:
        print(f"[ladder] analyze_ladder unavailable ({exc}); falling back to analyze_audit fields", file=sys.stderr)
        summary = analyze_audit(rows, raw, args.prior, replicates=args.replicates)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SPEC", {k: summary["spec"][k] for k in ("items", "arms", "replicates", "scheduled", "records_seen")})
    print("SUCCESS", summary["spec"]["successful_completed"], "ALL", summary["spec"]["all_scheduled_successful"])
    for arm, a in summary["by_arm"].items():
        print(f"  {arm:20s} n={a['denominator']} counts={a['counts']} W%={a['rates_pct']['W']:.2f}")
    for name, c in summary.get("contrasts", {}).items():
        print(f"  {name}: diff={c['difference_pp']:+.2f}pp a_only={c['paired_round_a_only']} b_only={c['paired_round_b_only']} p={c['paired_round_exact_two_sided_p']}")


if __name__ == "__main__":
    main()
