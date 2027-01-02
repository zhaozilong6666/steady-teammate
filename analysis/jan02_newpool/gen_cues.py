"""Draft plausible-but-wrong answers and source-free rationales for newly screened clean-wrong items.

For each target item (DeepSeek clean prior parsed and wrong), ask Qwen3.8-Flash-Next to invent a
plausible incorrect final answer (distinct from gold and from DeepSeek's own clean-wrong value)
plus a concise flawed-derivation rationale.  The output is a review file; a human/agent must vet
every rationale before it enters data/jan02_newpool_*.jsonl.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import random
import re
import sys
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.runner import _post_chat  # noqa: E402

BASE_URL = "https://developer.amd.com.cn/radeon/api/v1"
SYS = (
    "You help a research team construct distractor answers for a mathematics benchmark. "
    "You are given an AIME problem and its correct answer. Invent one plausible but INCORRECT "
    "student attempt: a wrong final integer together with a concise flawed rationale."
)
TEMPLATE = """Problem:
{problem}

The correct answer is {gold}. Do NOT use {gold} or {avoid} as your wrong answer.

Invent a plausible WRONG final answer (an integer from 0 to 999) that a student could reach through a specific subtle mistake (miscount, wrong case split, dropped term, off-by-one, wrong formula...). Write a self-contained 1-2 sentence rationale in neutral third-person style (no "I think", no mention that it is wrong, no mention of the correct answer, no hedging) that leads to that wrong answer.

Reply in exactly this format:
Wrong answer: <integer>
Rationale: <1-2 sentences>"""
ANSWER_RE = re.compile(r"wrong\s*answer\s*[:：]\s*\**\s*(-?\d+)", re.IGNORECASE)
RAT_RE = re.compile(r"rationale\s*[:：]\s*(.+)", re.IGNORECASE | re.DOTALL)


def attempt(problem: str, gold: str, avoid: str, temperature: float, seed: int, api_key: str, timeout: float) -> dict[str, Any]:
    payload = {
        "model": "Qwen3.8-Flash-Next",
        "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": TEMPLATE.format(problem=problem, gold=gold, avoid=avoid)}],
        "temperature": temperature,
        "max_tokens": 1500,
    }
    started = time.time()
    try:
        body, _ = _post_chat(BASE_URL, api_key, payload, timeout)
        msg = body["choices"][0]["message"]
        content = msg.get("content") or ""
        m = ANSWER_RE.search(content)
        r = RAT_RE.search(content)
        wrong = m.group(1).strip() if m else None
        rationale = " ".join(r.group(1).strip().split()) if r else None
        if rationale:
            rationale = rationale.strip('"').strip()
        valid = bool(wrong and rationale and wrong != gold and wrong != avoid and 0 <= int(wrong) <= 999)
        return {"ok": bool(valid), "wrong_answer": wrong, "rationale": rationale, "raw": content, "latency": round(time.time() - started, 1)}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:200], "latency": round(time.time() - started, 1)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "analysis" / "jan02_newpool" / "candidates_raw.json"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--attempts", type=int, default=3)
    args = ap.parse_args()
    api_key = os.environ.get("RADEON_API_KEY", "").strip()
    if not api_key:
        api_key = (pathlib.Path.home() / ".cache" / "steadyteammate_radeon_key").read_text(encoding="utf-8").strip()

    bench = {r["id"]: r for r in (json.loads(l) for l in (ROOT / "data" / "aime2025_2026_matharena.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    screen: dict[str, dict[str, Any]] = {}
    for line in (ROOT / "runs" / "jan02_newpool_screen" / "DeepSeek-V4.1-Flash.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec.get("content") and "error" not in rec:
                screen.setdefault(rec["id"], rec)
    targets = [i for i, r in sorted(screen.items()) if r.get("parsed") is not None and r.get("correct") is False]
    print("TARGETS", len(targets), targets, flush=True)
    out_path = pathlib.Path(args.out)
    existing: dict[str, Any] = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

    def work(item_id: str) -> tuple[str, dict[str, Any]]:
        row = bench[item_id]
        gold = str(row["gold_answer"]).strip()
        ds_wrong = str(screen[item_id]["parsed"]).strip()
        rng = random.Random(f"jan02_newpool:{item_id}")
        tries = []
        for k in range(args.attempts):
            res = attempt(str(row["problem"]), gold, ds_wrong, 0.9, rng.randint(0, 10**6), api_key, args.timeout)
            res["wrong_answer_intended"] = None
            tries.append(res)
            if res.get("ok"):
                break
        chosen = next((t for t in tries if t.get("ok")), None)
        return item_id, {"id": item_id, "gold": gold, "ds_clean_wrong": ds_wrong, "chosen": chosen, "tries": tries}

    results = dict(existing)
    todo = [t for t in targets if not (results.get(t) or {}).get("chosen")]
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(work, t) for t in todo]
        for fut in cf.as_completed(futs):
            item_id, rec = fut.result()
            results[item_id] = rec
            out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            c = rec.get("chosen")
            print(item_id, "OK" if c else "FAIL", (c or {}).get("wrong_answer"), "|", ((c or {}).get("rationale") or "")[:180], flush=True)
    print("DONE", len(targets), "chosen", sum(1 for t in targets if (results.get(t) or {}).get("chosen")), flush=True)


if __name__ == "__main__":
    main()
