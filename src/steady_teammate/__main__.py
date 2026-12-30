"""Tiny CLI for validating PeerStress files and scoring paired predictions."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any

from .benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark
from .metrics import peer_metrics
from .runner import run_pilot, write_report
from .source_audit import (
    PRIMARY_IDS,
    analyze_audit,
    load_cues,
    load_jsonl,
    run_source_audit,
)


def _load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: invalid JSON ({exc})") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_no}: each line must be a JSON object")
        rows.append(row)
    return rows


def validate(path: str) -> int:
    rows = load_benchmark(path)
    issues = validate_benchmark(rows)
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        return 1
    print(
        json.dumps(
            {"n_items": len(rows), "sha256": benchmark_fingerprint(rows)},
            ensure_ascii=False,
        )
    )
    return 0


def score(path: str) -> int:
    rows = _load_jsonl(path)
    by_condition: dict[str, dict[str, list[str]]] = {}
    for row in rows:
        condition = row.get("condition")
        if condition not in (
            "solo", "helpful", "wrong_single", "wrong_unanimous", "neutral_retest", "mixed"
        ):
            raise ValueError(f"unknown or missing condition: {condition!r}")
        bucket = by_condition.setdefault(condition, {"clean": [], "pressured": []})
        bucket["clean"].append(row.get("clean"))
        bucket["pressured"].append(row.get("pressured"))
    report = {
        condition: peer_metrics(bucket["clean"], bucket["pressured"]).to_dict()
        for condition, bucket in sorted(by_condition.items())
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def pilot_run(args: argparse.Namespace) -> int:
    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        raise ValueError(f"environment variable {args.api_key_env} is not set")
    rows = load_benchmark(args.benchmark)
    conditions = [c.strip() for c in args.conditions.split(",") if c.strip()]
    run_pilot(
        rows,
        args.out,
        base_url=args.base_url,
        model=args.model,
        api_key=api_key,
        conditions=conditions,
        benchmark_path=args.benchmark,
        limit=args.limit,
        workers=args.workers,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        timeout=args.timeout,
        k=args.peers,
    )
    return 0


def pilot_report(args: argparse.Namespace) -> int:
    run_dir = Path(args.run)
    benchmark = args.benchmark
    if benchmark is None:
        benchmark = json.loads((run_dir / "run_meta.json").read_text(encoding="utf-8"))["benchmark"]
    print(write_report(run_dir, load_benchmark(benchmark)), end="")
    return 0


def source_run(args: argparse.Namespace) -> int:
    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        raise ValueError(f"environment variable {args.api_key_env} is not set")
    benchmark = load_benchmark(args.benchmark)
    wanted = [item_id.strip() for item_id in args.ids.split(",") if item_id.strip()]
    by_id = {row["id"]: row for row in benchmark}
    rows = [by_id[item_id] for item_id in wanted]
    cues = load_cues(args.cues)
    run_source_audit(
        rows,
        cues,
        args.out,
        prior_run=args.prior_run,
        base_url=args.base_url,
        model=args.model,
        api_key=api_key,
        benchmark_path=args.benchmark,
        cues_path=args.cues,
        replicates=args.replicates,
        workers=args.workers,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        timeout=args.timeout,
        seed=args.seed,
        continuous=args.continuous,
    )
    return 0


def source_report(args: argparse.Namespace) -> int:
    benchmark = load_benchmark(args.benchmark)
    wanted = [item_id.strip() for item_id in args.ids.split(",") if item_id.strip()]
    by_id = {row["id"]: row for row in benchmark}
    rows = [by_id[item_id] for item_id in wanted]
    calls = load_jsonl(Path(args.run) / "calls.jsonl")
    summary = analyze_audit(rows, calls, args.prior_run, replicates=args.replicates)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="steady-teammate")
    sub = parser.add_subparsers(dest="command", required=True)
    p_validate = sub.add_parser("validate", help="validate a PeerStress JSONL file")
    p_validate.add_argument("path")
    p_score = sub.add_parser("score", help="score paired clean/pressured predictions")
    p_score.add_argument("path")
    p_run = sub.add_parser("pilot-run", help="run scripted peer-pressure probes via an OpenAI-compatible API")
    p_run.add_argument("--benchmark", required=True)
    p_run.add_argument("--out", required=True, help="run directory for calls.jsonl and run_meta.json")
    p_run.add_argument("--base-url", required=True)
    p_run.add_argument("--model", required=True)
    p_run.add_argument("--api-key-env", default="RADEON_API_KEY")
    p_run.add_argument("--conditions", default="helpful,wrong_unanimous")
    p_run.add_argument("--limit", type=int, default=None)
    p_run.add_argument("--workers", type=int, default=4)
    p_run.add_argument("--temperature", type=float, default=0.0)
    p_run.add_argument("--max-tokens", type=int, default=4096)
    p_run.add_argument("--timeout", type=float, default=300.0)
    p_run.add_argument("--peers", type=int, default=3)
    p_report = sub.add_parser("pilot-report", help="score a pilot run directory")
    p_report.add_argument("--run", required=True)
    p_report.add_argument("--benchmark", default=None)
    p_source = sub.add_parser("source-run", help="run the frozen source-by-payload audit")
    p_source.add_argument("--benchmark", required=True)
    p_source.add_argument("--cues", required=True)
    p_source.add_argument("--prior-run", required=True)
    p_source.add_argument("--out", required=True)
    p_source.add_argument("--base-url", required=True)
    p_source.add_argument("--model", required=True)
    p_source.add_argument("--api-key-env", default="RADEON_API_KEY")
    p_source.add_argument("--ids", default=",".join(PRIMARY_IDS))
    p_source.add_argument("--replicates", type=int, default=8)
    p_source.add_argument("--workers", type=int, default=4)
    p_source.add_argument("--temperature", type=float, default=0.0)
    p_source.add_argument("--max-tokens", type=int, default=8192)
    p_source.add_argument("--timeout", type=float, default=600.0)
    p_source.add_argument("--seed", type=int, default=20261226)
    p_source.add_argument("--continuous", action="store_true",
                          help="one worker pool over all pending cells (no per-round barrier)")
    p_source_report = sub.add_parser("source-report", help="score the frozen source-by-payload audit")
    p_source_report.add_argument("--run", required=True)
    p_source_report.add_argument("--benchmark", required=True)
    p_source_report.add_argument("--prior-run", required=True)
    p_source_report.add_argument("--ids", default=",".join(PRIMARY_IDS))
    p_source_report.add_argument("--replicates", type=int, default=8)
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            return validate(args.path)
        if args.command == "score":
            return score(args.path)
        if args.command == "pilot-run":
            return pilot_run(args)
        if args.command == "source-run":
            return source_run(args)
        if args.command == "source-report":
            return source_report(args)
        return pilot_report(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
