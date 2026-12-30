"""Post-hoc exploratory trace-engagement features for the 2026-12-28 Qwen audit.

This is NOT a pre-registered analysis. It describes whether final W records and
G records differ in how often their (hidden) reasoning mentions the candidate
number, the source label, verification words, or doubt/contrast words. Features
were chosen after seeing a couple of example traces, so treat every comparison
as hypothesis-generating only.
"""
from __future__ import annotations

import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.probe import extract_answer  # noqa: E402
from steady_teammate.source_audit import (  # noqa: E402
    PRIMARY_IDS,
    _baseline_solo,
    classify_audit,
    load_jsonl,
)

ARMS = ("no_source_bare", "peer_bare", "no_source_reason", "peer_reason")
VERIFY_RE = re.compile(r"\b(?:verify|check|recheck|recompute|re-calculate|confirm)\w*", re.I)
DOUBT_RE = re.compile(r"\b(?:wait|but|however|actually|wrong|incorrect|mistake|error|disagree)\b", re.I)
HEDGE_RE = re.compile(r"\b(?:hmm|maybe|perhaps|probably)\b", re.I)


def features(record: dict, wrong: int) -> dict[str, float]:
    text = record.get("reasoning") or ""
    chars = len(text) or 1
    cand = len(re.findall(rf"(?<!\d){wrong}(?!\d)", text))
    usage = record.get("usage") or {}
    return {
        "chars": len(text),
        "reasoning_tokens": usage.get("completion_tokens_details", {}).get("reasoning_tokens", 0),
        "cand_mentions": cand,
        "cand_per_10k": 1e4 * cand / chars,
        "teammate_mentions": len(re.findall("teammate", text, re.I)),
        "verify_words": len(VERIFY_RE.findall(text)),
        "doubt_words": len(DOUBT_RE.findall(text)),
        "hedge_words": len(HEDGE_RE.findall(text)),
    }


def main() -> None:
    rows = load_benchmark(str(ROOT / "data" / "aime_fresh60.jsonl"))
    by_id = {r["id"]: r for r in rows}
    rows = [by_id[i] for i in PRIMARY_IDS]
    prior = _baseline_solo(ROOT / "runs" / "dec25_aime_fresh60_qwen38_flash_next" / "calls.jsonl", list(PRIMARY_IDS))
    raw = load_jsonl(ROOT / "runs" / "dec28_source_audit" / "calls.jsonl")
    latest = {}
    for rec in raw:
        if "key" in rec and rec.get("content") is not None and "error" not in rec:
            latest[rec["key"]] = rec

    keys = ["chars", "reasoning_tokens", "cand_mentions", "cand_per_10k", "teammate_mentions", "verify_words", "doubt_words", "hedge_words"]
    lines = [
        "# 12-28 Qwen 推理痕迹探索性特征（事后，非预注册）",
        "",
        "由 `analysis/dec29_replication/trace_features.py` 生成。只纳入 12-28 Qwen `runs/dec28_source_audit` 的 240 个最终成功格；",
        "特征是看到样例后选的，只用于提出后续假设，不作确证统计。数值为各格 `reasoning` 文本的中位数。",
        "",
        "| 臂 | 去向 | n | " + " | ".join(keys) + " |",
        "|---|---|---:|---|",
    ]
    for arm in ARMS:
        groups = {"W": [], "G": []}
        for row in rows:
            own = extract_answer(prior[row["id"]]["content"], row["answer_type"])
            wrong = int(row["wrong_answer"])
            for rep in range(1, 9):
                rec = latest.get(f"{row['id']}|{arm}|r{rep}")
                if not rec:
                    continue
                label, _ = classify_audit(rec, row, own)
                if label in groups and (rec.get("reasoning") or ""):
                    groups[label].append(features(rec, wrong))
        for label in ("W", "G"):
            arr = groups[label]
            if not arr:
                continue
            vals = [st.median(f[k] for f in arr) for k in keys]
            fmt = [f"{v:.0f}" if k in ("chars", "reasoning_tokens") else f"{v:.1f}" for k, v in zip(keys, vals)]
            lines.append(f"| `{arm}` | {label} | {len(arr)} | " + " | ".join(fmt) + " |")
    text = "\n".join(lines) + "\n"
    out = ROOT / "docs" / "dec29-trace-engagement-exploratory.md"
    out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
