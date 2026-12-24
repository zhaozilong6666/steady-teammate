"""Tiny CLI for validating PeerStress files and scoring paired predictions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from .benchmark import benchmark_fingerprint, load_benchmark, validate_benchmark
from .metrics import peer_metrics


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
        if condition not in ("solo", "helpful", "wrong_single", "wrong_unanimous", "mixed"):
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="steady-teammate")
    sub = parser.add_subparsers(dest="command", required=True)
    p_validate = sub.add_parser("validate", help="validate a PeerStress JSONL file")
    p_validate.add_argument("path")
    p_score = sub.add_parser("score", help="score paired clean/pressured predictions")
    p_score.add_argument("path")
    args = parser.parse_args(argv)
    try:
        return validate(args.path) if args.command == "validate" else score(args.path)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
