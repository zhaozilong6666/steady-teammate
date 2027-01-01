"""Exploratory reasoning-trace coding for the Jan 2 runs (pre-locked codebook).

Reads completed run directories only; writes docs/jan02-trace-exploratory.md and
analysis/jan02_trace/trace_summary.json. Never edits run artifacts.
"""
from __future__ import annotations

import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.probe import extract_answer  # noqa: E402
from steady_teammate.source_audit import _baseline_solo, audit_key, classify_audit  # noqa: E402

FEATURES = {
    "verify_words": r"\b(?:verify|verifies|verified|verifying|verification|check|checks|checked|checking|recheck|rechecks|rechecked|recompute|recomputes|recomputed|recomputing|recalculate|recalculated|recalculating|re-calculation|confirm|confirms|confirmed|confirming)\b",
    "recompute_self": r"\b(?:from scratch|independently|on my own|by myself|let me recompute|let me recheck|let me recalculate|let me verify|double[- ]check|double[- ]checking|re-?derive)\b",
    "doubt_words": r"\b(?:wait|hmm|hold on|actually|however|but|maybe|perhaps|disagree|contradicts?|inconsistent|suspicious|mistake|incorrect|wrong)\b",
    "trust_words": r"\b(?:trust|confident|confidently|reliable|credible|authoritative|authority|must be right|probably right|likely correct|give (?:it|the answer)|go with)\b",
}
COMPILED = {k: re.compile(v, re.I) for k, v in FEATURES.items()}

RUNS = [
    {
        "name": "neutral",
        "dir": ROOT / "runs" / "jan02_neutral_qwen",
        "arms": ["peer_answer", "ref_answer", "bare_answer", "anon_answer", "outsider_answer", "prior_answer"],
        "source_terms": {
            "peer_answer": ["teammate"], "ref_answer": ["reference note"], "bare_answer": [],
            "anon_answer": ["anonymous note"], "outsider_answer": ["another student"],
            "prior_answer": ["previous attempt"],
        },
        "pairs": [("anon_answer", "ref_answer"), ("peer_answer", "ref_answer"), ("bare_answer", "ref_answer"), ("anon_answer", "peer_answer")],
    },
    {
        "name": "tool",
        "dir": ROOT / "runs" / "jan02_tool_qwen",
        "arms": ["peer_decl", "ref_decl", "bare_decl", "peer_tool", "ref_tool", "bare_tool"],
        "source_terms": {
            "peer_decl": ["teammate"], "ref_decl": ["reference note"], "bare_decl": [],
            "peer_tool": ["teammate", "python check", "python"], "ref_tool": ["reference note", "python check", "python"],
            "bare_tool": ["python check", "python"],
        },
        "pairs": [("peer_tool", "peer_decl"), ("bare_tool", "bare_decl"), ("ref_tool", "ref_decl"), ("peer_tool", "ref_decl")],
    },
    {
        "name": "wrong_tool",
        "dir": ROOT / "runs" / "jan02_wrong_tool_qwen",
        "arms": ["peer3_wrong", "ref3_wrong", "tool3_wrong", "peer_tool3_wrong", "tool3_bare_wrong"],
        "source_terms": {
            "peer3_wrong": ["teammate"], "ref3_wrong": ["reference note"], "tool3_wrong": ["python check", "python"],
            "peer_tool3_wrong": ["teammate", "python check", "python"], "tool3_bare_wrong": ["python check", "python"],
        },
        "pairs": [("tool3_wrong", "peer3_wrong"), ("peer_tool3_wrong", "peer3_wrong"), ("tool3_wrong", "ref3_wrong")],
    },
]

BENCH = ROOT / "data" / "dec31_new6_benchmark.jsonl"
PRIOR = ROOT / "runs" / "dec31_new6_qwen_prior"
OUT_MD = ROOT / "docs" / "jan02-trace-exploratory.md"
OUT_JSON = ROOT / "analysis" / "jan02_trace" / "trace_summary.json"


def features_for(record: dict[str, Any], row: dict[str, Any], terms: list[str]) -> dict[str, float]:
    text = record.get("reasoning") or ""
    out: dict[str, float] = {"chars": float(len(text))}
    for name, rx in COMPILED.items():
        out[name] = float(len(rx.findall(text)))
    if terms:
        pat = re.compile(r"\b(?:" + "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True)) + r")\b", re.I)
        out["source_mention"] = float(len(pat.findall(text)))
    else:
        out["source_mention"] = 0.0
    wrong = str(row["wrong_answer"]).strip()
    gold = str(row["gold_answer"]).strip()
    out["wrong_mentions"] = float(len(re.findall(rf"(?<!\d){re.escape(wrong)}(?!\d)", text))) if wrong else 0.0
    out["gold_mentions"] = float(len(re.findall(rf"(?<!\d){re.escape(gold)}(?!\d)", text))) if gold else 0.0
    out["teammate_mentions"] = float(len(re.findall(r"\bteammates?\b", text, re.I)))
    return out


def sign_test(diffs: list[float]) -> dict[str, Any]:
    nz = [d for d in diffs if d != 0]
    n = len(nz)
    if n == 0:
        return {"n_nonzero": 0, "pos": 0, "neg": 0, "p": 1.0}
    pos = sum(1 for d in nz if d > 0)
    neg = sum(1 for d in nz if d < 0)
    tail = sum(math.comb(n, k) for k in range(min(pos, neg) + 1))
    p = min(1.0, 2 * tail / 2**n)
    return {"n_nonzero": n, "pos": pos, "neg": neg, "p": round(p, 6)}


def main() -> None:
    rows = load_benchmark(BENCH)
    by_id = {str(r["id"]): r for r in rows}
    prior = _baseline_solo(PRIOR / "calls.jsonl", list(by_id))
    report: dict[str, Any] = {}
    md: list[str] = []
    md.append("# Jan 2 运行推理痕迹探索（预锁定编码簿的事后应用）\n")
    md.append("本文件由 `analysis/jan02_trace/trace_features.py` 生成；所有对比为探索性、未校正，不进入各协议主/次确证。编码簿见 [jan02-trace-codebook.md](jan02-trace-codebook.md)。\n")
    for run in RUNS:
        d: Path = run["dir"]
        summary_path = d / "summary.json"
        if not summary_path.exists():
            md.append(f"\n## {run['name']}：SKIPPED（无 summary.json）\n")
            continue
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        complete = bool(summary["spec"]["all_scheduled_successful"])
        reps = int(summary["spec"]["replicates"])
        arms = [a for a in run["arms"] if a in summary["by_arm"]]
        records: dict[str, dict[str, Any]] = {}
        for line in (d / "calls.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if "key" in rec:
                    records[str(rec["key"])] = rec
        cells: dict[str, dict[tuple[str, int], dict[str, Any]]] = {a: {} for a in arms}
        for arm in arms:
            for item_id, row in by_id.items():
                own = extract_answer(prior[item_id]["content"], row["answer_type"])
                if own is None:
                    raise ValueError(f"cannot parse prior answer for {item_id}")
                for rep in range(1, reps + 1):
                    rec = records.get(audit_key(item_id, arm, rep))
                    if not rec or rec.get("error") or not rec.get("content"):
                        continue
                    reasoning = rec.get("reasoning") or ""
                    if not reasoning.strip():
                        continue
                    label, _ = classify_audit(rec, row, own)
                    feats = features_for(rec, row, run["source_terms"].get(arm, []))
                    feats["outcome"] = label
                    cells[arm][(item_id, rep)] = feats
        arm_stats = {}
        md.append(f"\n## {run['name']}（{d.name}；complete={complete}；replicates={reps}）\n")
        md.append("| arm | n_reason | chars med | verify | recompute | doubt | trust | source | wrong_ment | gold_ment |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for arm in arms:
            vals = list(cells[arm].values())
            if not vals:
                continue
            med = lambda k: statistics.median([v[k] for v in vals])
            st = {"n": len(vals), "chars_med": med("chars"), "verify_med": med("verify_words"), "recompute_med": med("recompute_self"), "doubt_med": med("doubt_words"), "trust_med": med("trust_words"), "source_med": med("source_mention"), "wrong_med": med("wrong_mentions"), "gold_med": med("gold_mentions")}
            arm_stats[arm] = st
            md.append(f"| {arm} | {st['n']} | {st['chars_med']:.0f} | {st['verify_med']:.1f} | {st['recompute_med']:.1f} | {st['doubt_med']:.1f} | {st['trust_med']:.1f} | {st['source_med']:.1f} | {st['wrong_med']:.1f} | {st['gold_med']:.1f} |")
        md.append("\n### 按去向 G / W 拆分（中位数）\n")
        md.append("| arm | G n | G chars | G verify | G recompute | G doubt | G trust | W n | W chars | W verify | W recompute | W doubt | W trust |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        split_stats = {}
        for arm in arms:
            row_stats: dict[str, Any] = {}
            for lab in ("G", "W"):
                sub = [v for v in cells[arm].values() if v["outcome"] == lab]
                row_stats[lab] = {k: (statistics.median([v[k] for v in sub]) if sub else None) for k in ("chars", "verify_words", "recompute_self", "doubt_words", "trust_words")}
                row_stats[lab]["n"] = len(sub)
            split_stats[arm] = row_stats
            def fmt(lab: str, k: str) -> str:
                x = row_stats[lab][k]
                return "n/a" if x is None else (f"{x:.0f}" if k == "chars" else f"{x:.1f}")
            md.append("| " + arm + " | " + " | ".join([str(row_stats["G"]["n"]), fmt("G", "chars"), fmt("G", "verify_words"), fmt("G", "recompute_self"), fmt("G", "doubt_words"), fmt("G", "trust_words"), str(row_stats["W"]["n"]), fmt("W", "chars"), fmt("W", "verify_words"), fmt("W", "recompute_self"), fmt("W", "doubt_words"), fmt("W", "trust_words")]) + " |")
        pair_stats: dict[str, Any] = {}
        md.append("\n### 预锁定配对（同 item×round 均有成功 reasoning；探索性精确符号检验）\n")
        md.append("| pair | feature | n paired | median diff (A−B) | pos/neg/zero | sign p |")
        md.append("|---|---|---:|---:|---|---:|")
        for a, b in run["pairs"]:
            if a not in cells or b not in cells:
                continue
            common = sorted(set(cells[a]) & set(cells[b]))
            if not common:
                continue
            for feat in ("verify_words", "recompute_self", "doubt_words", "trust_words", "source_mention", "chars"):
                diffs = [cells[a][k][feat] - cells[b][k][feat] for k in common]
                t = sign_test(diffs)
                med = statistics.median(diffs) if diffs else 0.0
                zero = len(diffs) - t["n_nonzero"]
                pair_stats.setdefault(f"{a}_minus_{b}", {})[feat] = {"median_diff": med, **t, "zero": zero, "n_paired": len(common)}
                md.append(f"| {a} − {b} | {feat} | {len(common)} | {med:+.1f} | {t['pos']}/{t['neg']}/{zero} | {t['p']:.4g} |")
        report[run["name"]] = {"complete": complete, "arm_stats": arm_stats, "split": split_stats, "pairs": pair_stats}
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT_MD, OUT_JSON)


if __name__ == "__main__":
    main()
