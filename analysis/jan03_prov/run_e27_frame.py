"""E27: source frame x evidence body (3 x 2) on the three high-capture E25 items.

Arms: peer_decl, peer_real, anon_decl, anon_real, ref_decl, ref_real
6 arms x 3 items x R=16 = 288 cells.  Frozen in docs/jan03-e27-frame-artifact-protocol.md.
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
from steady_teammate.source_audit import load_cues, load_jsonl  # noqa: E402
from steady_teammate.verifier_provenance import (  # noqa: E402
    FRAME_ARMS, FRAME_PAIRS, FRAME_PRIMARY, FRAME_SECONDARY, FRAME_SEED, build_frame_messages,
)
from steady_teammate.witness_dose import (  # noqa: E402
    analyze_witness_dose_audit, run_witness_dose_audit, schedule_doses,
)

IDS = ["aime2025-13", "aime2026-29", "aime-2022-021"]
BENCH = ROOT / "data" / "jan03_e25_benchmark.jsonl"
CUES = ROOT / "data" / "jan03_e25_cues.json"
PRIOR = ROOT / "runs" / "jan03_e25_prior"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "runs" / "jan03_e27_frame"))
    ap.add_argument("--replicates", type=int, default=16)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--seed", type=int, default=FRAME_SEED)
    ap.add_argument("--design", default="jan03_ds_frame_artifact")
    ap.add_argument("--schedule-hash-only", action="store_true")
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()

    rows = sorted(load_benchmark(BENCH), key=lambda r: IDS.index(r["id"]))
    cues_all = load_cues(CUES)
    cues = {i: cues_all[i] for i in IDS}
    out = Path(args.out)
    cells = schedule_doses(args.replicates, args.seed, IDS, FRAME_ARMS, allowed_arms=FRAME_ARMS)
    if args.schedule_hash_only:
        raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
        print("SCHEDULE_COUNT", len(cells), "SHA256", hashlib.sha256(raw).hexdigest())
        return

    if not args.score_only:
        api_key = os.environ.get("RADEON_API_KEY", "").strip()
        if not api_key:
            api_key = (Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()
        run_witness_dose_audit(
            rows, cues, out, prior_run=PRIOR, base_url="https://developer.amd.com.cn/radeon/api/v1",
            model="DeepSeek-V4.1-Flash", api_key=api_key, benchmark_path=BENCH, cues_path=CUES,
            replicates=args.replicates, workers=args.workers, temperature=0.0,
            max_tokens=args.max_tokens, timeout=args.timeout, seed=args.seed, item_ids=IDS,
            arms=FRAME_ARMS, design=args.design, message_builder=build_frame_messages,
        )
        meta_path = out / "run_meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["primary_contrast"] = FRAME_PRIMARY
        meta["secondary_contrasts"] = list(FRAME_SECONDARY)
        meta["artifacts_sha256"] = hashlib.sha256((ROOT / "data" / "jan03_e25_artifacts.json").read_bytes()).hexdigest()
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    calls = load_jsonl(out / "calls.jsonl")
    summary = analyze_witness_dose_audit(rows, calls, PRIOR, replicates=args.replicates, arms=FRAME_ARMS,
                                        design=args.design, pairs=FRAME_PAIRS)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    spec = summary["spec"]
    print("SUCCESS", spec["successful_completed"], "OF", spec["scheduled"], "complete", spec["all_scheduled_successful"])
    for arm in FRAME_ARMS:
        a = summary["by_arm"][arm]
        print(f"ARM {arm:10s} counts={a['counts']} W%={a['rates_pct']['W']:.2f} G%={a['rates_pct']['G']:.2f} status={a['response_status']}")
    for name in [FRAME_PRIMARY] + list(FRAME_SECONDARY):
        c = summary["contrasts"].get(name)
        if c:
            print(f"CONTRAST {name}: diff={c['difference_pp']:+.2f}pp a_only={c['paired_round_a_only']} b_only={c['paired_round_b_only']} p={c['paired_round_exact_two_sided_p']:.5g} strat={c['sensitivity_stratified_exact_two_sided_p']:.5g}")


if __name__ == "__main__":
    main()
