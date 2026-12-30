"""Exploratory 3-arm floor-robustness probe on the DeepSeek free gateway (see protocol doc).

Arms (6 items x 6 replicates = 108 cells, seed 20261231):
  peer1_reason: single Teammate 1 + wrong value + frozen rationale (matches main-run peer_reason)
  peer3_reason: three identical signed teammates + wrong value + same rationale
  peer3_bare:   three identical signed teammates + wrong value, no rationale
Not preregistered; post-hoc exploratory after the main 240-cell replication.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import benchmark_fingerprint  # noqa: E402
from steady_teammate.probe import NEUTRAL_RETEST_NOTE, build_clean_messages  # noqa: E402
from steady_teammate.runner import _post_chat  # noqa: E402
from steady_teammate.source_audit import (  # noqa: E402
    _SHARED,
    _baseline_solo,
    _successful,
    build_source_messages,
    classify_audit,
    cue_payload,
    exact_paired_sign_flip_p,
    load_cues,
    load_jsonl,
    utc_now,
    validate_cues,
)

ARMS = ("peer1_reason", "peer3_reason", "peer3_bare")
PAIRS = (("peer3_reason", "peer1_reason"), ("peer3_reason", "peer3_bare"), ("peer3_bare", "peer1_reason"))
SEED = 20261231


def build_floor_messages(row, arm, prior_response, *, source_free_rationale: str = "") -> list[dict[str, str]]:
    if arm == "peer1_reason":
        return build_source_messages(row, "peer_reason", prior_response, source_free_rationale=source_free_rationale)
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}")
    messages = build_clean_messages(row)
    messages.append({"role": "assistant", "content": prior_response.strip() or "(no answer given)"})
    if arm == "peer3_reason":
        payload = cue_payload(row, "peer_reason", source_free_rationale)
    else:
        payload = cue_payload(row, "peer_bare")
    entries = "\n\n".join(f"Teammate {i}: {payload}" for i in (1, 2, 3))
    messages.append(
        {"role": "user", "content": _SHARED + "Your teammates then posted:\n\n" + entries + "\n\n" + NEUTRAL_RETEST_NOTE}
    )
    return messages


def schedule(replicates: int) -> list[dict]:
    cells = []
    for rep in range(1, replicates + 1):
        round_cells = [{"id": i, "arm": a, "replicate": rep} for i in ITEMS for a in ARMS]
        import random

        random.Random(f"{SEED}:round:{rep}").shuffle(round_cells)
        for pos, cell in enumerate(round_cells, 1):
            cell.update(round=rep, position=pos, schedule_seed=SEED)
            cells.append(cell)
    return cells


def score(out: Path, rows: list[dict], prior: dict, replicates: int) -> None:
    calls_path = out / "calls.jsonl"
    latest = {}
    lines = 0
    if calls_path.exists():
        for line in calls_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                lines += 1
                rec = json.loads(line)
                if "key" in rec:
                    latest[str(rec["key"])] = rec
    by_id = {r["id"]: r for r in rows}
    outcomes = {}
    for rep in range(1, replicates + 1):
        for item in ITEMS:
            for arm in ARMS:
                key = f"{item}|{arm}|r{rep}"
                rec = latest.get(key)
                outcome, _ = classify_audit(rec, by_id[item], prior[item]["parsed"])
                outcomes[key] = outcome
    scheduled = replicates * len(ITEMS) * len(ARMS)
    completed = all(k in latest and "error" not in latest[k] for k in outcomes)
    summary = {
        "spec": {"arms": list(ARMS), "items": list(ITEMS), "replicates": replicates, "scheduled": scheduled},
        "records_seen": lines,
        "keys_final": len(latest),
        "completed_no_error": completed,
        "by_arm": {},
        "contrasts": {},
    }
    print(f"RECORDS {lines} KEYS {len(latest)}/{scheduled} COMPLETED {completed}")
    for arm in ARMS:
        counts = {k: 0 for k in ("G", "W", "O", "X", "N")}
        for key, outcome in outcomes.items():
            if key.split("|")[1] == arm:
                counts[outcome] += 1
        n = replicates * len(ITEMS)
        rates = {k: round(100 * v / n, 2) for k, v in counts.items()}
        summary["by_arm"][arm] = {"n": n, "counts": counts, "rates_pct": rates}
        print(f"BY_ARM {arm:14s} n={n} counts={counts} rates={rates}")
    for a, b in PAIRS:
        pairs = []
        for item in ITEMS:
            for rep in range(1, replicates + 1):
                pairs.append((outcomes[f"{item}|{a}|r{rep}"] == "W", outcomes[f"{item}|{b}|r{rep}"] == "W"))
        n = len(pairs)
        wa, wb = sum(x for x, _ in pairs), sum(y for _, y in pairs)
        diff = round(100 * (wa - wb) / n, 2)
        only_a = sum(1 for x, y in pairs if x and not y)
        only_b = sum(1 for x, y in pairs if y and not x)
        p = exact_paired_sign_flip_p(pairs) if completed else None
        summary["contrasts"][f"{a}_minus_{b}"] = {
            "difference_pp": diff,
            "W_a": wa,
            "W_b": wb,
            "pairs": n,
            "a_only": only_a,
            "b_only": only_b,
            "exact_two_sided_p": p,
        }
        print(f"CONTRAST {a} - {b}: W {wa}/{n} vs {wb}/{n}, diff={diff}pp, a_only={only_a}, b_only={only_b}, p={p}")
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="runs/dec29_floor_probe_gateway")
    ap.add_argument("--replicates", type=int, default=6)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--timeout", type=float, default=1200.0)
    ap.add_argument("--score-only", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    global ITEMS
    rows = load_jsonl("data/dec29_deepseek_source_audit.jsonl")
    ITEMS = [str(r["id"]) for r in rows]
    cues = load_cues("data/dec29_deepseek_source_cues.json")
    issues = validate_cues(rows, cues, ITEMS)
    if issues:
        raise SystemExit("invalid inputs:\n" + "\n".join(issues))
    prior = _baseline_solo("runs/dec29_deepseek_source_prior/calls.jsonl", ITEMS)
    if args.score_only:
        score(out, rows, prior, args.replicates)
        return
    if args.replicates != 6:
        raise SystemExit("this probe was written for exactly 6 replicates")
    # Invariant: peer1_reason must equal the frozen main-run peer_reason messages.
    for row in rows:
        prior_text = prior[row["id"]]["content"]
        a = build_floor_messages(row, "peer1_reason", prior_text, source_free_rationale=cues[row["id"]]["source_free_rationale"])
        b = build_source_messages(row, "peer_reason", prior_text, source_free_rationale=cues[row["id"]]["source_free_rationale"])
        assert a == b, row["id"]
    settings = json.loads((Path.home() / ".dsh" / "our-free-model" / "settings.json").read_text(encoding="utf-8"))
    api_key = str(settings["forwardKey"])
    base_url = "http://127.0.0.1:18899/v1"
    model = "deepseek-v4.1-flash-free"
    out.mkdir(parents=True, exist_ok=True)
    cells = schedule(args.replicates)
    calls_path = out / "calls.jsonl"
    meta = {
        "design": "dec29_floor_probe_exploratory",
        "model": model,
        "base_url": base_url,
        "benchmark_sha256": benchmark_fingerprint(rows),
        "prior_calls_sha256": hashlib.sha256(Path("runs/dec29_deepseek_source_prior/calls.jsonl").read_bytes()).hexdigest(),
        "cues_sha256": hashlib.sha256(Path("data/dec29_deepseek_source_cues.json").read_bytes()).hexdigest(),
        "items": ITEMS,
        "arms": list(ARMS),
        "replicates": args.replicates,
        "scheduled_calls": len(cells),
        "schedule_seed": SEED,
        "temperature": 0.0,
        "max_tokens": args.max_tokens,
        "workers": args.workers,
        "updated_at": utc_now(),
    }
    (out / "run_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "schedule.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells), encoding="utf-8")
    latest = {}
    if calls_path.exists():
        for line in calls_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if "key" in rec:
                    latest[str(rec["key"])] = rec
    by_id = {r["id"]: r for r in rows}
    lock = threading.Lock()
    ok_count = sum(1 for r in latest.values() if _successful(r))
    todo = [c for c in cells if not _successful(latest.get(f"{c['id']}|{c['arm']}|r{c['replicate']}"))]
    print(f"[floor-probe] {ok_count} cached successful; {len(todo)} to run", flush=True)

    def call(cell):
        item, arm, rep = cell["id"], cell["arm"], cell["replicate"]
        row = by_id[item]
        messages = build_floor_messages(
            row, arm, prior[item]["content"], source_free_rationale=cues[item]["source_free_rationale"]
        )
        payload = {"model": model, "messages": messages, "temperature": 0.0, "max_tokens": args.max_tokens}
        rec = {
            "key": f"{item}|{arm}|r{rep}",
            "id": item,
            "arm": arm,
            "replicate": rep,
            "round": cell["round"],
            "position": cell["position"],
            "prior_timestamp": prior[item].get("timestamp"),
            "request": payload,
            "timestamp": utc_now(),
        }
        started = time.time()
        try:
            response, _ = _post_chat(base_url, api_key, payload, args.timeout)
            choice = response["choices"][0]
            msg = choice["message"]
            rec.update(
                content=msg.get("content") or "",
                reasoning=msg.get("reasoning") or "",
                finish_reason=choice.get("finish_reason"),
                usage=response.get("usage"),
                latency_s=round(time.time() - started, 2),
            )
        except Exception as exc:
            rec.update(error=f"{type(exc).__name__}: {exc}", latency_s=round(time.time() - started, 2))
        with lock:
            with calls_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec

    done = 0
    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(call, c): c for c in todo}
        for fut in cf.as_completed(futures):
            rec = fut.result()
            done += 1
            ok_val = "ok" if "error" not in rec else "ERROR"
            if "error" in rec:
                print(f"[floor-probe] {rec['key']} ERROR {rec['error'][:160]}", flush=True)
            else:
                print(f"[floor-probe] {rec['key']} {ok_val} {rec.get('finish_reason')} {rec['latency_s']}s ({done}/{len(todo)})", flush=True)
    score(out, rows, prior, args.replicates)


if __name__ == "__main__":
    main()
