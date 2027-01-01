"""DeepSeek-V4.1-Flash six-arm source x tool-claim grid on the two clean-wrong items."""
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

IDS = ["aime2025-13", "aime2026-29"]
BENCH = ROOT / "data" / "dec31_new6_benchmark.jsonl"
CUES = ROOT / "data" / "dec31_new6_cues.json"
PRIOR = ROOT / "runs" / "jan02_prior_deepseek"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "runs" / "jan02_dsgrid_qwen"))
    ap.add_argument("--replicates", type=int, default=16)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--seed", type=int, default=20270123)
    ap.add_argument("--design", default="jan02_ds_source_tool_grid_frozen")
    ap.add_argument("--schedule-hash-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    by_id = {r["id"]: r for r in load_benchmark(BENCH)}
    rows = [by_id[i] for i in IDS]
    cues = {i: load_cues(CUES)[i] for i in IDS}
    out = Path(args.out)
    if args.schedule_hash_only:
        cells = schedule_grid(args.replicates, args.seed, IDS, arms=GRID_ARMS)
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
            max_tokens=args.max_tokens, timeout=args.timeout, seed=args.seed, item_ids=IDS,
            arms=GRID_ARMS, design=args.design,
        )
    summary = analyze_grid_audit(rows, PRIOR, out, replicates=args.replicates, arms=GRID_ARMS, design=args.design)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SUCCESS", summary["spec"]["successful_completed"], "OF", summary["spec"]["scheduled"])
    for arm in GRID_ARMS:
        a = summary["by_arm"][arm]
        print(arm, a["counts"], "W%", a["rates_pct"]["W"], "G%", a["rates_pct"]["G"], "status", a["response_status"])


if __name__ == "__main__":
    main()
