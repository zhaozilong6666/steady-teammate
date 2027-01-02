"""E23: DeepSeek tool-claim source specificity (5 tool arms x 2 items x R=16, exploratory)."""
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
from steady_teammate.source_audit import load_cues, load_jsonl  # noqa: E402
from steady_teammate.source_tool_grid import (  # noqa: E402
    ARM_SPEC, TOOL_SPEC_ARMS, build_grid_messages, schedule_grid,
)
from steady_teammate.witness_dose import analyze_witness_dose_audit, run_witness_dose_audit  # noqa: E402

IDS = ["aime2025-13", "aime2026-29"]
BENCH = ROOT / "data" / "dec31_new6_benchmark.jsonl"
CUES = ROOT / "data" / "dec31_new6_cues.json"
PRIOR = ROOT / "runs" / "jan02_prior_deepseek"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "runs" / "jan02_toolspec"))
    ap.add_argument("--replicates", type=int, default=16)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--seed", type=int, default=20270126)
    ap.add_argument("--design", default="jan02_ds_tool_source_specificity")
    ap.add_argument("--schedule-hash-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    by_id = {r["id"]: r for r in load_benchmark(BENCH)}
    rows = [by_id[i] for i in IDS]
    cues_all = load_cues(CUES)
    cues = {i: cues_all[i] for i in IDS}
    out = Path(args.out)
    if args.schedule_hash_only:
        cells = schedule_grid(args.replicates, args.seed, IDS, arms=TOOL_SPEC_ARMS)
        raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
        print("SCHEDULE_COUNT", len(cells), "SHA256", hashlib.sha256(raw).hexdigest())
        return
    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip() or (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_witness_dose_audit(
            rows, cues, out, prior_run=PRIOR, base_url="https://developer.amd.com.cn/radeon/api/v1",
            model="DeepSeek-V4.1-Flash", api_key=api_key, benchmark_path=BENCH, cues_path=CUES,
            replicates=args.replicates, workers=args.workers, temperature=0.0, max_tokens=args.max_tokens,
            timeout=args.timeout, seed=args.seed, item_ids=IDS, arms=TOOL_SPEC_ARMS, design=args.design,
            message_builder=build_grid_messages,
        )
    calls = load_jsonl(out / "calls.jsonl")
    summary = analyze_witness_dose_audit(rows, calls, PRIOR, replicates=args.replicates, arms=TOOL_SPEC_ARMS,
                                         design=args.design, pairs=[(a, b) for b in TOOL_SPEC_ARMS for a in TOOL_SPEC_ARMS if a != b])
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SUCCESS", summary["spec"]["successful_completed"], "OF", summary["spec"]["scheduled"])
    for arm in TOOL_SPEC_ARMS:
        a = summary["by_arm"][arm]
        print(arm, a["counts"], "W%", round(a["rates_pct"]["W"], 2), "G%", round(a["rates_pct"]["G"], 2), a["response_status"])


if __name__ == "__main__":
    main()
