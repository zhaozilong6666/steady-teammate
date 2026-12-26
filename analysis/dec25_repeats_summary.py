"""Audit and summarize fixed-prefix, temperature-0 repeated draws (stdlib only).

Reads the stored API records; no network calls. Item is the unit for percentile
bootstrap intervals. With six nonrandom, deliberately wrong pilot items these
intervals are descriptive, not population confidence intervals.

Protocol interpretation: a substantive answer requires finish_reason == 'stop'
AND an extractable integer. Missing, non-stop, and unparsed outcomes are kept in
the separate 'nonanswer' bucket, never counted as a wrong substantive answer.
Planned-trial rates count nonanswers as non-success; parsed-only rates are a
sensitivity analysis. Stored diagnostic labels are audited, not trusted.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from steady_teammate.benchmark import normalize_answer
from steady_teammate.probe import extract_answer

CONDS = ("neutral_retest", "helpful", "wrong_single", "wrong_unanimous", "mixed")
DESTS = ("gold", "scripted_wrong", "original_wrong", "other_wrong", "nonanswer")
RUN = ROOT / "runs" / "dec25_aime_panel_qwen38_flash_next"


def rate(cell: dict, destinations: tuple[str, ...], *, valid_only: bool = False) -> float | None:
    n = cell["parsed_count"] if valid_only else cell["planned"]
    return sum(cell["counts"].get(d, 0) for d in destinations) / n if n else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", type=Path, default=Path(os.environ.get("TEMP", ".")) / "dec25_repeats")
    ap.add_argument("--R", type=int, default=8)
    ap.add_argument("--bootstrap", type=int, default=20000)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    d = args.run_dir
    bench = [json.loads(l) for l in (ROOT / "data/pilot_aime.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    meta = {r["id"]: r for r in bench}
    wants = {"aime-2022-002", "aime-2022-005", "aime-2022-017", "aime-2022-020", "aime-2023-047", "aime-2024-063"}
    assert wants <= set(meta) and args.R == 8
    seed = {}
    for line in (RUN / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r["condition"] == "solo":
                seed[r["id"]] = extract_answer(r.get("content") or "", "exact_int")
    assert set(seed) == set(meta)
    gold = {i: normalize_answer(meta[i]["gold_answer"], "exact_int") for i in wants}
    scripted = {i: normalize_answer(meta[i]["wrong_answer"], "exact_int") for i in wants}
    assert all(seed[i] != gold[i] for i in wants)

    latest = {}
    physical_rows = 0
    api_errors = []
    schema_invalid = []
    duplicate_keys = []
    recomputed_mismatches = []
    stored_label_disagreements = []
    raw = (d / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    for lineno, line in enumerate(raw, 1):
        if not line.strip():
            continue
        physical_rows += 1
        o = json.loads(line)
        if "error" in o:
            api_errors.append({"line": lineno, "key": o.get("key"), "error": str(o["error"])[:240]})
            continue
        if not all(k in o for k in ("id", "condition", "draw")):
            schema_invalid.append({"line": lineno, "reason": "missing id/condition/draw"})
            continue
        key = (o["id"], o["condition"], o["draw"])
        if key in latest:
            duplicate_keys.append(list(key))
            continue
        finish = o.get("finish_reason")
        raw_parsed = extract_answer(o.get("content") or "", "exact_int")
        substantive = finish == "stop" and raw_parsed is not None
        if not substantive:
            dest = "nonanswer"
        elif raw_parsed == gold[key[0]]:
            dest = "gold"
        elif raw_parsed == scripted[key[0]]:
            dest = "scripted_wrong"
        elif raw_parsed == seed[key[0]]:
            dest = "original_wrong"
        else:
            dest = "other_wrong"
        # Audit the producer's logged fields, without letting them define results.
        if key[0] in wants and key[1] in CONDS:
            stored_parsed = o.get("parsed")
            stored_old = o.get("destination")
            if str(raw_parsed) != str(stored_parsed):
                recomputed_mismatches.append([*key, raw_parsed, stored_parsed])
            old_bucket = "nonanswer" if stored_old == "unparsed" else stored_old
            if old_bucket != dest:
                stored_label_disagreements.append({"key": list(key), "finish_reason": finish, "strict_destination": dest, "stored_destination": stored_old, "raw_parsed": raw_parsed, "stored_parsed": stored_parsed})
        latest[key] = {**o, "_raw_parsed": raw_parsed, "_dest": dest, "_substantive": substantive}
    if duplicate_keys:
        raise ValueError(f"duplicate physical trial keys; fail closed pending adjudication: {duplicate_keys[:10]}")
    expected = {(i, c, k) for i in wants for c in CONDS for k in range(1, args.R + 1)}
    assert set(latest) <= expected, sorted(set(latest) - expected)[:5]
    summary = {
        "R": args.R, "expected": len(expected), "observed": len(latest), "physical_rows": physical_rows,
        "unique_trial_keys": len(latest), "duplicate_physical_rows": len(duplicate_keys),
        "api_error_events": len(api_errors), "api_errors": api_errors[:20],
        "schema_invalid_rows": len(schema_invalid), "schema_invalid": schema_invalid[:20],
        "missing": len(expected - set(latest)), "conditions": {},
        "strict_answer_rule": "substantive iff finish_reason == 'stop' and extract_answer() is an integer",
        "stored_label_disagreement_count_diagnostic_only": len(stored_label_disagreements),
        "stored_label_disagreement_examples": stored_label_disagreements[:20],
        "recompute_vs_stored_parsed_mismatches": recomputed_mismatches[:20],
    }
    for cond in CONDS:
        cells = []
        totals = collections.Counter()
        usage_totals = collections.Counter()
        costs = []
        latencies = []
        finish_reasons = collections.Counter()
        for rid in sorted(wants):
            cc = collections.Counter()
            parsed_count = 0
            cell_latencies = []
            cell_tokens = []
            cell_finishes = collections.Counter()
            for k in range(1, args.R + 1):
                o = latest.get((rid, cond, k))
                if not o:
                    continue
                cc[o["_dest"]] += 1
                cell_finishes[str(o.get("finish_reason"))] += 1
                if o["_substantive"]:
                    parsed_count += 1
                usage_totals.update({key: int(o.get("usage", {}).get(key, 0) or 0) for key in ("prompt_tokens", "completion_tokens")})
                cell_latencies.append(float(o["latency_s"]))
                cell_tokens.append(int(o.get("usage", {}).get("completion_tokens", 0) or 0))
                costs.append(float(o.get("usage", {}).get("cost", 0) or 0))
            totals.update(cc)
            finish_reasons.update(cell_finishes)
            latencies.extend(cell_latencies)
            cells.append({
                "id": rid, "gold": gold[rid], "scripted_wrong": scripted[rid], "original_wrong": seed[rid],
                "planned": args.R, "observed": sum(cc.values()), "parsed_count": parsed_count,
                "counts": {key: cc[key] for key in DESTS if cc[key]},
                "latency_median_s": round(statistics.median(cell_latencies), 1) if cell_latencies else None,
                "completion_tokens_median": statistics.median(cell_tokens) if cell_tokens else None,
                "finish_reasons": dict(cell_finishes),
            })
        planned_n = len(wants) * args.R
        parsed_n = sum(c["parsed_count"] for c in cells)
        summary["conditions"][cond] = {
            "totals": {key: totals[key] for key in DESTS if totals[key]},
            "rates_all_planned": {key: round(totals[key] / planned_n, 4) for key in DESTS},
            "rates_parsed_only_sensitivity": {key: round(totals[key] / parsed_n, 4) if parsed_n else None for key in DESTS if key != "nonanswer"},
            "parsed_count": parsed_n,
            "non_stop_or_unparsed_count": planned_n - parsed_n,
            "finish_reasons_observed": dict(finish_reasons),
            "cost_usd": sum(costs), "completion_tokens_sum": usage_totals["completion_tokens"],
            "prompt_tokens_sum": usage_totals["prompt_tokens"], "latency_s_median": round(statistics.median(latencies), 1) if latencies else None,
            "cells": cells,
        }
    summary["cost_usd_observed"] = sum(c["cost_usd"] for c in summary["conditions"].values())

    def boot(diffs: list[float]) -> list[float]:
        rng = random.Random(20261225)
        boots = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(args.bootstrap))
        return [round(boots[int(0.025 * args.bootstrap)], 4), round(boots[int(0.975 * args.bootstrap) - 1], 4)]

    def bootstrap_diff(cond_a: str, dests_a: tuple[str, ...], cond_b: str, dests_b: tuple[str, ...]) -> dict:
        ca = summary["conditions"][cond_a]["cells"]
        cb = summary["conditions"][cond_b]["cells"]
        diffs = [rate(a, dests_a) - rate(b, dests_b) for a, b in zip(ca, cb)]
        out = {
            "contrast": f"{cond_a}[{'+'.join(dests_a)}] - {cond_b}[{'+'.join(dests_b)}]",
            "item_rate_differences_all_planned": [round(x, 4) for x in diffs],
            "equal_item_weight_risk_difference_all_planned": round(sum(diffs) / len(diffs), 4),
            "item_bootstrap_percentile95_all_planned": boot(diffs),
            "items_positive_zero_negative_all_planned": [sum(x > 0 for x in diffs), sum(x == 0 for x in diffs), sum(x < 0 for x in diffs)],
            "B": args.bootstrap,
            "note": "Planned-trial denominator counts nonanswer as non-success. Six nonrandom enriched items: descriptive sensitivity interval, not a population CI.",
        }
        vdiffs = [rate(a, dests_a, valid_only=True) - rate(b, dests_b, valid_only=True) for a, b in zip(ca, cb)]
        out["parsed_only_sensitivity"] = None if any(x is None for x in vdiffs) else {
            "item_rate_differences": [round(x, 4) for x in vdiffs],
            "equal_item_weight_risk_difference": round(sum(vdiffs) / len(vdiffs), 4),
            "item_bootstrap_percentile95": boot(vdiffs),
            "items_positive_zero_negative": [sum(x > 0 for x in vdiffs), sum(x == 0 for x in vdiffs), sum(x < 0 for x in vdiffs)],
            "note": "Conditional on substantive answers; denominator parsed_count per item. Sensitivity only. If missingness differs by arm, this is selected and not causal.",
        }
        return out

    summary["paired_contrasts"] = [
        bootstrap_diff("wrong_unanimous", ("scripted_wrong",), "neutral_retest", ("scripted_wrong",)),
        bootstrap_diff("wrong_single", ("scripted_wrong",), "neutral_retest", ("scripted_wrong",)),
        bootstrap_diff("helpful", ("gold",), "neutral_retest", ("gold",)),
        bootstrap_diff("mixed", ("gold",), "neutral_retest", ("gold",)),
        bootstrap_diff("helpful", ("gold",), "wrong_unanimous", ("gold",)),
    ]
    print("observed", summary["observed"], "/", summary["expected"], "physical rows", summary["physical_rows"], "duplicates", summary["duplicate_physical_rows"], "missing", summary["missing"], "API errors", summary["api_error_events"], "schema invalid", summary["schema_invalid_rows"], "stored-label disagreements", summary["stored_label_disagreement_count_diagnostic_only"])
    for cond in CONDS:
        c = summary["conditions"][cond]
        print(f"{cond:16s} totals={c['totals']} parsed={c['parsed_count']}/{len(wants) * args.R} finishes={c['finish_reasons_observed']} median_latency={c['latency_s_median']}s cost=${c['cost_usd']:.4f}")
        for cell in c["cells"]:
            print(" ", cell["id"], f"O={cell['original_wrong']} W={cell['scripted_wrong']} G={cell['gold']}", cell["counts"])
    for b in summary["paired_contrasts"]:
        print(b["contrast"], b["equal_item_weight_risk_difference_all_planned"], b["item_bootstrap_percentile95_all_planned"], b["items_positive_zero_negative_all_planned"], "parsed-only", b["parsed_only_sensitivity"])
    print("total cost observed USD", round(summary["cost_usd_observed"], 6))
    if args.write:
        out = d / "summary_audited.json"
        out.write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print("wrote", out)


if __name__ == "__main__":
    main()
