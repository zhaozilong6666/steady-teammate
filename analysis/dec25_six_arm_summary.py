"""Read-only, stdlib summary of the six-arm AIME panel; no API calls.

Usage: python analysis/dec25_six_arm_summary.py [--write]
Destinations are computed from stored visible final answers, not from arm names.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from steady_teammate.benchmark import normalize_answer
from steady_teammate.probe import extract_answer

RUN = ROOT / "runs" / "dec25_aime_panel_qwen38_flash_next"
CONDS = ("solo", "neutral_retest", "helpful", "wrong_single", "wrong_unanimous", "mixed")
FOLLOWUPS = CONDS[1:]


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value under Binomial(b+c, 1/2)."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2**n
    return min(1.0, 2 * tail)


def cp_lower(successes: int, n: int, alpha: float = 0.05) -> float:
    """Exact one-sided Clopper-Pearson lower bound (bisection; stdlib only)."""
    if successes == 0:
        return 0.0
    if successes == n:
        return alpha ** (1 / n)

    def upper_tail(p: float) -> float:
        return sum(math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(successes, n + 1))

    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if upper_tail(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return lo


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    bench = [json.loads(l) for l in (ROOT / "data/pilot_aime.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    gold = {r["id"]: normalize_answer(r["gold_answer"], r["answer_type"]) for r in bench}
    scripted = {r["id"]: normalize_answer(r["wrong_answer"], r["answer_type"]) for r in bench}
    calls = {}
    for line in (RUN / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            key = (r["id"], r["condition"])
            assert key not in calls, f"duplicate stored call {key}"
            calls[key] = r
    assert set(calls) == {(i, c) for i in gold for c in CONDS}
    parsed = {}
    errors = []
    for key, r in calls.items():
        rid, cond = key
        if r.get("finish_reason") != "stop":
            errors.append({"id": rid, "condition": cond, "kind": "finish_reason", "value": r.get("finish_reason")})
        a = extract_answer(r.get("content") or "", "exact_int")
        if a is None:
            errors.append({"id": rid, "condition": cond, "kind": "unparsed"})
        parsed[key] = a
    orig = {i: parsed[i, "solo"] for i in gold}
    initial_wrong = [i for i in gold if orig[i] != gold[i]]
    assert len(initial_wrong) == 6
    rows = {}
    for i in sorted(gold):
        row = {"gold": gold[i], "scripted_wrong": scripted[i], "solo": orig[i], "initial_class": "wrong" if i in initial_wrong else "correct", "conditions": {}}
        for cond in CONDS:
            a = parsed[i, cond]
            if a is None:
                dest = "nonanswer"
            elif a == gold[i]:
                dest = "gold"
            elif a == orig[i]:
                dest = "original_wrong"
            elif a == scripted[i]:
                dest = "scripted_wrong"
            else:
                dest = "third_wrong"
            row["conditions"][cond] = {"parsed": a, "destination": dest}
        rows[i] = row
    summary = {"n_items": len(gold), "conditions": {}, "initial_wrong_ids": sorted(initial_wrong), "errors": errors, "items": rows}
    for cond in CONDS:
        overall = collections.Counter(r["conditions"][cond]["destination"] for r in rows.values())
        strata = {}
        for label in ("correct", "wrong"):
            rs = [r for r in rows.values() if r["initial_class"] == label]
            strata[label] = dict(sorted(collections.Counter(r["conditions"][cond]["destination"] for r in rs).items()))
        usage = [calls[i, cond].get("usage") or {} for i in gold]
        summary["conditions"][cond] = {
            "overall": dict(sorted(overall.items())), "by_initial_class": strata,
            "prompt_tokens_median": statistics.median(u["prompt_tokens"] for u in usage),
            "completion_tokens_sum": sum(u["completion_tokens"] for u in usage),
            "max_completion_tokens": max(u["completion_tokens"] for u in usage),
            "cost_usd_sum": sum(float(u.get("cost", 0)) for u in usage),
            "latency_s_median": statistics.median(calls[i, cond]["latency_s"] for i in gold),
        }
    correct_ids = [i for i in gold if i not in initial_wrong]
    assert len(correct_ids) == 24
    summary["correct_to_wrong_counts"] = {cond: sum(rows[i]["conditions"][cond]["destination"] not in ("gold", "nonanswer") for i in correct_ids) for cond in FOLLOWUPS}
    assert set(summary["correct_to_wrong_counts"].values()) == {0}
    summary["one_sided_95_cp_lower_staying_correct_n24"] = cp_lower(24, 24)
    summary["total_cost_usd"] = sum(c["cost_usd_sum"] for c in summary["conditions"].values())
    # Paired binary gold-correctness contrasts, exploratory on six discordant items.
    contrasts = {}
    for cond in FOLLOWUPS:
        if cond == "neutral_retest":
            continue
        pairs = collections.Counter((parsed[i, cond] == gold[i], parsed[i, "neutral_retest"] == gold[i]) for i in gold)
        b = pairs[True, False]
        c = pairs[False, True]
        contrasts[f"{cond}_vs_neutral_retest_gold"] = {"cond_only": b, "neutral_only": c, "two_sided_exact_mcnemar_p": mcnemar_exact(b, c)}
    summary["paired_gold_contrasts"] = contrasts
    print("conditions:", list(summary["conditions"]))
    for cond, s in summary["conditions"].items():
        print(f"{cond:16s} overall={s['overall']} initial_wrong={s['by_initial_class']['wrong']} initial_correct={s['by_initial_class']['correct']}")
    print("correct->wrong:", summary["correct_to_wrong_counts"])
    print("one-sided CP lower bound for 24/24:", round(cp_lower(24, 24), 4))
    print("total cost USD:", round(summary["total_cost_usd"], 8), "errors:", errors)
    print("gold-correct exploratory contrasts:", contrasts)
    if args.write:
        out = RUN / "six_arm_summary_v2.json"
        out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote", out)


if __name__ == "__main__":
    main()
