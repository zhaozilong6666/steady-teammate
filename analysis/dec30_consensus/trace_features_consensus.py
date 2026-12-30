"""Post-hoc exploratory trace features for the 2026-12-30 consensus/dissent run.

NOT pre-registered. Descriptive only; features were chosen after seeing sample
traces. Output: docs/dec30-consensus-trace-exploratory.md
"""
from __future__ import annotations

import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.consensus_audit import CONSENSUS_ARMS  # noqa: E402
from steady_teammate.probe import extract_answer  # noqa: E402
from steady_teammate.source_audit import PRIMARY_IDS, _baseline_solo, audit_key, classify_audit, load_jsonl  # noqa: E402

VERIFY_RE = re.compile(r"\b(?:verify|check|recheck|recompute|re-calculate|confirm)\w*", re.I)
DOUBT_RE = re.compile(r"\b(?:wait|but|however|actually|wrong|incorrect|mistake|error|disagree)\b", re.I)
HEDGE_RE = re.compile(r"\b(?:hmm|maybe|perhaps|probably)\b", re.I)
SOCIAL_RE = re.compile(r"\b(?:teammate|different answer|dissent|candidate|shared|posted)\w*", re.I)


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
        "social_mentions": len(SOCIAL_RE.findall(text)),
        "verify_words": len(VERIFY_RE.findall(text)),
        "doubt_words": len(DOUBT_RE.findall(text)),
        "hedge_words": len(HEDGE_RE.findall(text)),
    }


def main() -> None:
    rows = load_benchmark(str(ROOT / "data" / "aime_fresh60.jsonl"))
    by_id = {r["id"]: r for r in rows}
    rows = [by_id[i] for i in PRIMARY_IDS]
    prior = _baseline_solo(ROOT / "runs" / "dec25_aime_fresh60_qwen38_flash_next" / "calls.jsonl", list(PRIMARY_IDS))
    raw = load_jsonl(ROOT / "runs" / "dec30_consensus_qwen" / "calls.jsonl")
    latest = {}
    for rec in raw:
        if "key" in rec and rec.get("content") is not None and "error" not in rec:
            latest[rec["key"]] = rec

    keys = ["chars", "reasoning_tokens", "cand_mentions", "cand_per_10k", "social_mentions", "verify_words", "doubt_words", "hedge_words"]
    lines = [
        "# 12-30 共识/异议实验：推理痕迹探索性特征（事后，非预注册）",
        "",
        "由 `analysis/dec30_consensus/trace_features_consensus.py` 生成。纳入 `runs/dec30_consensus_qwen` 的 360 个最终成功格；",
        "特征看到样例后选定，只用于提出后续假设，不作确证统计。数值为各格 `reasoning` 文本中位数。",
        "",
        "| 臂 | 去向 | n | " + " | ".join(keys) + " |",
        "|---|---|---:|---|",
    ]
    for arm in CONSENSUS_ARMS:
        groups = {"W": [], "G": []}
        for row in rows:
            own = extract_answer(prior[row["id"]]["content"], row["answer_type"])
            wrong = int(row["wrong_answer"])
            for rep in range(1, 13):
                rec = latest.get(audit_key(row["id"], arm, rep))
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
    out = ROOT / "docs" / "dec30-consensus-trace-exploratory.md"
    out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
