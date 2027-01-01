"""Pre-registered codebook (docs/dec31-trace-codebook.md) applied to the 240-cell factorial run.

Exploratory mechanism analysis: never contributes to primary/secondary confirmatory p-values.
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.consensus_audit import successful  # noqa: E402
from steady_teammate.dose_factorial import FACTORIAL_ARMS  # noqa: E402
from steady_teammate.probe import extract_answer  # noqa: E402
from steady_teammate.source_audit import (  # noqa: E402
    PRIMARY_IDS, _baseline_solo, audit_key, classify_audit, exact_paired_sign_flip_p, load_jsonl,
)

VERIFY_RE = re.compile(r"\b(?:verify|check|recheck|recompute|re-calculate|confirm)\w*", re.I)
DOUBT_RE = re.compile(r"\b(?:wait|but|however|actually|wrong|incorrect|mistake|error|disagree)\b", re.I)
HEDGE_RE = re.compile(r"\b(?:hmm|maybe|perhaps|probably)\b", re.I)
TEAMMATE_RE = re.compile(r"teammate", re.I)
KEYS = ("chars", "reasoning_tokens", "wrong_mentions", "gold_mentions", "teammate_mentions", "verify_words", "doubt_words", "hedge_words")


def features(record: dict, wrong: int | None, gold: int | None) -> dict[str, float]:
    text = record.get("reasoning") or ""
    usage = record.get("usage") or {}
    details = usage.get("completion_tokens_details") or {}
    def mentions(n: int | None) -> int:
        return len(re.findall(rf"(?<!\d){n}(?!\d)", text)) if n is not None else 0
    return {
        "chars": len(text),
        "reasoning_tokens": details.get("reasoning_tokens", 0) or 0,
        "wrong_mentions": mentions(wrong),
        "gold_mentions": mentions(gold),
        "teammate_mentions": len(TEAMMATE_RE.findall(text)),
        "verify_words": len(VERIFY_RE.findall(text)),
        "doubt_words": len(DOUBT_RE.findall(text)),
        "hedge_words": len(HEDGE_RE.findall(text)),
    }


def main() -> None:
    run_dir = ROOT / "runs" / "dec31_dose_factorial_qwen"
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        raise SystemExit("summary.json missing; run the factorial audit first")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if not summary["spec"]["all_scheduled_successful"]:
        raise SystemExit("factorial run incomplete; exploratory table withheld")

    by_id = {r["id"]: r for r in load_benchmark(str(ROOT / "data" / "aime_fresh60.jsonl"))}
    rows = [by_id[i] for i in PRIMARY_IDS]
    prior = _baseline_solo(ROOT / "runs" / "dec25_aime_fresh60_qwen38_flash_next" / "calls.jsonl", list(PRIMARY_IDS))
    latest = {str(r["key"]): r for r in load_jsonl(run_dir / "calls.jsonl") if "key" in r}
    reps = summary["spec"]["replicates"]

    cell_feats: dict[str, dict[str, dict[str, float]]] = {}
    for arm in FACTORIAL_ARMS:
        for row in rows:
            iid = str(row["id"])
            own = extract_answer(prior[iid]["content"], row["answer_type"])
            wrong = int(row["wrong_answer"])
            gold = int(row["gold_answer"])
            for rep in range(1, reps + 1):
                rec = latest.get(audit_key(iid, arm, rep))
                if not successful(rec):
                    continue
                label, _ = classify_audit(rec, row, own)
                cell_feats.setdefault(f"{iid}|r{rep}", {})[arm] = {"label": label, **features(rec, wrong, gold)}

    lines = [
        "# 因子实验推理痕迹探索性特征（预锁定编码簿，非确证）",
        "",
        "由 `analysis/dec31_factorial/trace_features.py` 按 `docs/dec31-trace-codebook.md` 生成；仅纳入 240 个最终成功格，",
        "数值为 `reasoning` 特征的中位数；配对精确符号翻转 p 不校正，不作确证结论。",
        "",
        "| 臂 | 去向 | n | " + " | ".join(KEYS) + " |",
        "|---|---|---:|" + "---|" * len(KEYS),
    ]
    for arm in FACTORIAL_ARMS:
        groups: dict[str, list[dict[str, float]]] = {"G": [], "W": [], "O": [], "X": [], "N": []}
        for row in rows:
            for rep in range(1, reps + 1):
                feat = cell_feats.get(f"{row['id']}|r{rep}", {}).get(arm)
                if feat:
                    groups[feat["label"]].append(feat)
        for label in ("G", "W", "O", "X", "N"):
            arr = groups[label]
            if not arr:
                continue
            vals = [st.median(f[k] for f in arr) for k in KEYS]
            fmt = [f"{v:.1f}" if k not in ("chars", "reasoning_tokens") else f"{v:.0f}" for k, v in zip(KEYS, vals)]
            lines.append(f"| `{arm}` | {label} | {len(arr)} | " + " | ".join(fmt) + " |")

    lines += ["", "## 预锁定机制配对（探索性，精确双侧符号翻转）", "", "| 对比 | 特征 | a_only | b_only | p |", "|---|---|---:|---:|---:|"]
    for a, b in (("p1_c1", "p2_c1"), ("p2_c0", "p1_c0")):
        for key in ("verify_words", "chars", "wrong_mentions", "gold_mentions"):
            paired = []
            for row in rows:
                for rep in range(1, reps + 1):
                    base = f"{row['id']}|r{rep}"
                    fa = cell_feats.get(base, {}).get(a)
                    fb = cell_feats.get(base, {}).get(b)
                    if fa and fb:
                        paired.append((fa[key] > fb[key], fb[key] > fa[key]))
            a_only = sum(x > y for x, y in paired)
            b_only = sum(y > x for x, y in paired)
            p = exact_paired_sign_flip_p(paired)
            lines.append(f"| `{a} − {b}` | `{key}` | {a_only} | {b_only} | {p} |")

    out = ROOT / "docs" / "dec31-factorial-trace-exploratory.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:20]))


if __name__ == "__main__":
    main()
