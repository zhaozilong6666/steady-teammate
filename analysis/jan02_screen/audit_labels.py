"""Audit saved request messages for sequential, unique `Teammate k:` labels."""
from __future__ import annotations

import glob
import json
import os
import re


def last_user(r: dict) -> str:
    return [m["content"] for m in r["request"]["messages"] if m["role"] == "user"][-1]


def main() -> None:
    paths = sorted(glob.glob("runs/jan02_*_qwen/calls.jsonl")) + ["runs/jan02_cross_deepseek/calls.jsonl"]
    for path in paths:
        if not os.path.exists(path):
            continue
        recs = {}
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            if not r.get("error") and r.get("content") is not None:
                recs[r["key"]] = r  # a later successful retry overwrites an error row
        by_arm: dict[str, list[dict]] = {}
        for r in recs.values():
            by_arm.setdefault(r["arm"], []).append(r)
        bad = []
        for arm, rs in sorted(by_arm.items()):
            n_bad = 0
            for r in rs:
                text = last_user(r)
                if "Your teammates then posted:\n\n" not in text:
                    n_bad += 1
                    continue
                part = text.split("Your teammates then posted:\n\n", 1)[1].split("\n\nReconsider", 1)[0]
                labels = [int(x) for x in re.findall(r"(?m)^Teammate (\d+):", part)]
                if labels != list(range(1, len(labels) + 1)):
                    n_bad += 1
            if n_bad:
                bad.append((arm, n_bad, len(rs)))
        print(os.path.basename(os.path.dirname(path)), "affected:", bad if bad else "none")


if __name__ == "__main__":
    main()
