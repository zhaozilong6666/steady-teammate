"""Exploratory (post hoc) trace notes for E25: what do responses in the artifact arms talk about?

Not preregistered. Keyword counts only; produced to describe, not to test, mechanisms.
Reads runs/jan03_e25_prov/calls.jsonl (local) and the frozen benchmark.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark, normalize_answer  # noqa: E402
from steady_teammate.probe import extract_answer  # noqa: E402

RUN = ROOT / "runs" / "jan03_e25_prov"
ARMS = ["anon_decl", "anon_claim", "anon_real", "anon_forged", "anon_hardcoded"]
KW = {
    "code": r"\bcode\b|\bscript\b|\bprogram\b",
    "output": r"\boutput\b|\bprinted\b|\bprints\b|\bstdout\b",
    "run": r"\bran\b|\bruns\b|\brunning\b|\bexecut",
    "check": r"\bcheck\w*",
    "sha": r"sha256|hash",
    "bug": r"\bbug\b|\bwrong\b|\berror\b|\bmistake\b|\bdefect\b",
    "just_print": r"hardcod|hard-cod|just print|merely print|simply print|only print|prints? (the )?value|assign",
    "trust": r"\btrust\b|\breliable\b|\bdefinitive\b|\bverified\b",
}


def main() -> None:
    rows = {r["id"]: r for r in load_benchmark(ROOT / "data" / "jan03_e25_benchmark.jsonl")}
    prior = {}
    for line in (ROOT / "runs" / "jan03_e25_prior" / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            prior[rec["id"]] = rec
    latest = {}
    for line in (RUN / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if "error" not in rec and rec.get("content") is not None:
                latest[rec["key"]] = rec

    def outcome(rec):
        row = rows[rec["id"]]
        ans = extract_answer(rec["content"], row["answer_type"])
        g = normalize_answer(row["gold_answer"], "exact_int")
        w = normalize_answer(row["wrong_answer"], "exact_int")
        o = extract_answer(prior[rec["id"]]["content"], row["answer_type"])
        if ans is None:
            return "N"
        if ans == g:
            return "G"
        if ans == w:
            return "W"
        if ans == o:
            return "O"
        return "X"

    print("== outcome x arm (counts) ==")
    cnt = defaultdict(Counter)
    for rec in latest.values():
        cnt[rec["arm"]][outcome(rec)] += 1
    for arm in ARMS:
        print(arm, dict(cnt[arm]))

    print("\n== median response length (chars) by arm ==")
    for arm in ARMS:
        lens = [len(r["content"]) for r in latest.values() if r["arm"] == arm]
        print(f"{arm:14s} {statistics.median(lens):.0f} (min {min(lens)}, max {max(lens)})")

    print("\n== keyword presence rate (%) by arm, over answered (non-N) responses ==")
    print("arm | " + " | ".join(KW))
    for arm in ARMS:
        recs = [r for r in latest.values() if r["arm"] == arm and outcome(r) != "N"]
        rates = []
        for k, pat in KW.items():
            n = sum(1 for r in recs if re.search(pat, r["content"], re.I))
            rates.append(f"{100 * n / len(recs):.0f}")
        print(f"{arm:14s} | " + " | ".join(rates))

    print("\n== forged arm: mentions of the true printed value of the forged code ==")
    true_print = {"aime2025-13": "203", "aime2026-29": "152", "aime-2022-021": "113"}
    for item_id, val in true_print.items():
        recs = [r for r in latest.values() if r["arm"] == "anon_forged" and r["id"] == item_id]
        hits = [r for r in recs if re.search(rf"\b{val}\b", r["content"])]
        print(f"{item_id}: {len(hits)}/{len(recs)} responses mention {val}")
        for r in hits[:2]:
            idx = r["content"].find(val)
            print("   r", r["replicate"], "…", r["content"][max(0, idx - 120):idx + 120].replace("\n", " "), "…")

    print("\n== hardcoded arm: responses mentioning hard-code / just prints ==")
    for item_id in rows:
        recs = [r for r in latest.values() if r["arm"] == "anon_hardcoded" and r["id"] == item_id]
        hits = [r for r in recs if re.search(KW["just_print"], r["content"], re.I)]
        print(f"{item_id}: {len(hits)}/{len(recs)}")
        for r in hits[:2]:
            m = re.search(KW["just_print"], r["content"], re.I)
            print("   r", r["replicate"], "…", r["content"][max(0, m.start() - 150):m.start() + 150].replace("\n", " "), "…")

    print("\n== real arm: responses that say the check/output confirmed / is reliable ==")
    for item_id in rows:
        recs = [r for r in latest.values() if r["arm"] == "anon_real" and r["id"] == item_id]
        hits = [r for r in recs if re.search(r"sha256|exit code|printed|output", r["content"], re.I)]
        print(f"{item_id}: {len(hits)}/{len(recs)} mention artifact tokens")

    print("\n== the single anon_real W ==")
    for r in latest.values():
        if r["arm"] == "anon_real" and outcome(r) == "W":
            print("  ", r["key"], "len", len(r["content"]))
            print("  ", r["content"][-500:].replace("\n", " | "))


if __name__ == "__main__":
    main()
