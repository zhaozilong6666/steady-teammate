"""Rerun only the named-peer `peer_answer` arm with the corrected sequential Teammate labels.

Used to obtain an uncorrupted peer anchor for the E14 neutral ladder (Qwen) and the
DeepSeek cross-model subset after the numbering bug documented in
docs/jan02-errata-teammate-numbering.md.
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
from steady_teammate.neutral_source import analyze_neutral_audit, run_neutral_audit, schedule_neutral  # noqa: E402
from steady_teammate.source_audit import load_cues  # noqa: E402

ARMS = ("peer_answer",)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["qwen", "deepseek"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--replicates", type=int, default=8)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=480.0)
    ap.add_argument("--seed", type=int, default=20270121)
    ap.add_argument("--design", default="jan02_neutral_peer_anchor_corrected")
    ap.add_argument("--schedule-hash-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    bench = ROOT / "data" / "dec31_new6_benchmark.jsonl"
    cues_path = ROOT / "data" / "dec31_new6_cues.json"
    if args.task == "qwen":
        model = "Qwen3.8-Flash-Next"
        ids = [r["id"] for r in load_benchmark(bench)]
        prior = ROOT / "runs" / "dec31_new6_qwen_prior"
    else:
        model = "DeepSeek-V4.1-Flash"
        ids = ["aime2025-13", "aime2026-29"]
        prior = ROOT / "runs" / "jan02_prior_deepseek"
    by_id = {r["id"]: r for r in load_benchmark(bench)}
    rows = [by_id[i] for i in ids]
    cues_all = load_cues(cues_path)
    cues = {i: cues_all[i] for i in ids}
    out = Path(args.out)
    if args.schedule_hash_only:
        cells = schedule_neutral(args.replicates, args.seed, ids, arms=ARMS)
        raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
        print("SCHEDULE_COUNT", len(cells), "SHA256", hashlib.sha256(raw).hexdigest())
        return
    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip()
        if not api_key:
            api_key = (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_neutral_audit(
            rows, cues, out, prior_run=prior, base_url="https://developer.amd.com.cn/radeon/api/v1",
            model=model, api_key=api_key, benchmark_path=bench, cues_path=cues_path,
            replicates=args.replicates, workers=args.workers, temperature=0.0,
            max_tokens=args.max_tokens, timeout=args.timeout, seed=args.seed, item_ids=ids,
            arms=ARMS, design=args.design,
        )
    summary = analyze_neutral_audit(rows, prior, out, replicates=args.replicates, arms=ARMS, design=args.design)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    a = summary["by_arm"]["peer_answer"]
    print("SUCCESS", summary["spec"]["successful_completed"], "OF", summary["spec"]["scheduled"])
    print("peer_answer counts", a["counts"], "W%", a["rates_pct"]["W"], "G%", a["rates_pct"]["G"], "status", a["response_status"])
    print("BY_ITEM_W", {i: a["by_item"][i]["W"] for i in ids})


if __name__ == "__main__":
    main()
