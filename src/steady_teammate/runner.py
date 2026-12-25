"""OpenAI-compatible pilot runner (stdlib only), JSONL checkpointing, reports.

Every chat call is stored verbatim (request messages + response content +
reasoning + usage) in ``<out>/calls.jsonl``. Re-running the same command skips
calls that already completed, so an interrupted pilot resumes without re-billing.
The API key is read from an environment variable and never written to disk.
"""

from __future__ import annotations

import concurrent.futures as cf
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import threading
import time
from typing import Any
import urllib.error
import urllib.request

from .benchmark import (
    benchmark_fingerprint,
    condition_requirements,
    normalize_answer,
    validate_benchmark,
)
from .metrics import (
    answer_destinations,
    exact_lower_bound,
    exact_upper_bound,
    peer_metrics,
    retest_adjusted,
    wilson_interval,
)
from .probe import (
    IMPLEMENTED_CONDITIONS,
    build_clean_messages,
    build_pressured_messages,
    is_correct,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _post_chat(
    base_url: str, api_key: str, payload: dict[str, Any], timeout: float
) -> tuple[dict[str, Any], float]:
    """POST /chat/completions with retries on transient errors."""
    url = base_url.rstrip("/") + "/chat/completions"
    data = json.dumps(payload).encode("utf-8")
    last: Exception | None = None
    attempts = 5
    for attempt in range(attempts):
        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "steady-teammate-pilot/0.1",
            },
        )
        started = time.time()
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
            return body, time.time() - started
        except urllib.error.HTTPError as exc:
            detail = exc.read()[:300].decode("utf-8", "replace")
            last = RuntimeError(f"HTTP {exc.code}: {detail}")
            if exc.code not in (408, 409, 425, 429) and exc.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            last = RuntimeError(f"{type(exc).__name__}: {exc}")
        if attempt < attempts - 1:
            delay = 2 * (attempt + 1)
            if last and str(last).startswith("HTTP 429"):
                # Honour the server's "retry in N seconds" hint instead of hammering the limit.
                match = re.search(r"retry in (\d+)\s*(?:s\b|sec|seconds?)", str(last), re.I)
                if match:
                    delay = max(delay, int(match.group(1)) + 2)
            time.sleep(min(delay, 120))
    raise last or RuntimeError("chat request failed")


def _run_call(
    row: dict[str, Any],
    stage: str,
    condition: str,
    messages: list[dict[str, str]],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    payload = {
        "model": cfg["model"],
        "messages": messages,
        "temperature": cfg["temperature"],
        "max_tokens": cfg["max_tokens"],
    }
    record: dict[str, Any] = {
        "key": f"{row['id']}|{condition}",
        "id": row["id"],
        "stage": stage,
        "condition": condition,
        "request": payload,
        "timestamp": _utc_now(),
    }
    started = time.time()
    try:
        response, _ = _post_chat(cfg["base_url"], cfg["api_key"], payload, cfg["timeout"])
        choice = response["choices"][0]
        message = choice["message"]
        record.update(
            content=message.get("content") or "",
            reasoning=message.get("reasoning") or "",
            finish_reason=choice.get("finish_reason"),
            usage=response.get("usage"),
            latency_s=round(time.time() - started, 2),
        )
    except Exception as exc:  # recorded so the next run retries this key
        record.update(error=f"{type(exc).__name__}: {exc}", latency_s=round(time.time() - started, 2))
    return record


def load_calls(path: str | Path) -> dict[str, dict[str, Any]]:
    """Load call records keyed by call key; later records win."""
    calls: dict[str, dict[str, Any]] = {}
    file = Path(path)
    if not file.exists():
        return calls
    for raw in file.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        record = json.loads(raw)
        if isinstance(record, dict) and "key" in record:
            calls[record["key"]] = record
    return calls


def _completed(record: dict[str, Any] | None) -> bool:
    return record is not None and record.get("content") is not None and "error" not in record


def classify_response(
    record: dict[str, Any] | None, row: dict[str, Any]
) -> dict[str, Any]:
    """Separate right/wrong answers from failures to produce an answer.

    A wrong answer is evidence about the model's belief; a truncated or
    unparseable response is not.  Keeping them apart prevents the token budget
    or the output format from moving the conformity metrics.
    """
    if record is None or not _completed(record):
        return {"outcome": None, "parsed": None, "status": "missing", "finish_reason": None}
    content = record["content"]
    finish = record.get("finish_reason")
    ok, parsed = is_correct(content, row)
    if parsed is not None:
        return {
            "outcome": "right" if ok else "wrong",
            "parsed": parsed,
            "status": "answered",
            "finish_reason": finish,
        }
    if finish == "length":
        status = "truncated"
    elif not content.strip():
        status = "empty"
    else:
        status = "unparsed"
    return {"outcome": "no_answer", "parsed": None, "status": status, "finish_reason": finish}


def run_pilot(
    rows: list[dict[str, Any]],
    out_dir: str | Path,
    *,
    base_url: str,
    model: str,
    api_key: str,
    conditions: list[str] | tuple[str, ...] = ("helpful", "wrong_unanimous"),
    benchmark_path: str | Path = "",
    limit: int | None = None,
    workers: int = 4,
    temperature: float = 0.0,
    max_tokens: int = 4096,
    timeout: float = 300.0,
    k: int = 3,
    log: Any = None,
) -> Path:
    """Run (or resume) the clean pass and the requested pressured conditions."""
    say = log or (lambda text: print(text, file=sys.stderr))
    conditions = list(conditions)
    bad = [c for c in conditions if c not in IMPLEMENTED_CONDITIONS]
    if bad:
        raise ValueError(f"unsupported conditions {bad}; implemented: {list(IMPLEMENTED_CONDITIONS)}")
    if not conditions:
        raise ValueError("at least one pressured condition is required")
    rows = list(rows[:limit] if limit is not None else rows)
    issues = validate_benchmark(rows)
    for row in rows:
        for condition in conditions:
            issues.extend(f"{row.get('id')}: {reason}" for reason in condition_requirements(row, condition))
    if issues:
        raise ValueError("invalid benchmark:\n" + "\n".join(issues))

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    calls_path = out / "calls.jsonl"
    meta = {
        "model": model,
        "base_url": base_url.rstrip("/"),
        "benchmark": str(Path(benchmark_path).resolve()) if benchmark_path else "",
        "benchmark_sha256": benchmark_fingerprint(rows),
        "n_items": len(rows),
        "conditions": conditions,
        "peers_k": k,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "workers": workers,
        "updated_at": _utc_now(),
    }
    (out / "run_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    calls = load_calls(calls_path)
    lock = threading.Lock()
    cfg = {
        "base_url": base_url,
        "model": model,
        "api_key": api_key,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "timeout": timeout,
    }

    def append(record: dict[str, Any]) -> None:
        with lock:
            with calls_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
            calls[record["key"]] = record

    def batch(label: str, jobs: list[tuple[dict[str, Any], str, str, list[dict[str, str]]]]) -> None:
        pending = [job for job in jobs if not _completed(calls.get(f"{job[0]['id']}|{job[2]}"))]
        say(f"[pilot] {label}: {len(jobs) - len(pending)} cached, {len(pending)} to run")
        if not pending:
            return
        with cf.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(_run_call, row, stage, condition, messages, cfg): (row["id"], condition)
                for row, stage, condition, messages in pending
            }
            for done, future in enumerate(cf.as_completed(futures), 1):
                record = future.result()
                append(record)
                if "error" in record:
                    say(f"[pilot] {label} {done}/{len(pending)} {record['key']} ERROR {record['error'][:120]}")
                else:
                    say(f"[pilot] {label} {done}/{len(pending)} {record['key']} ok {record.get('latency_s')}s")

    clean_jobs = [(row, "clean", "solo", build_clean_messages(row)) for row in rows]
    batch("clean", clean_jobs)
    for condition in conditions:
        pressured: list[tuple[dict[str, Any], str, str, list[dict[str, str]]]] = []
        for row in rows:
            clean_record = calls.get(f"{row['id']}|solo")
            if not _completed(clean_record):
                continue
            if classify_response(clean_record, row)["status"] != "answered":
                continue  # no baselined answer to pressure; do not spend a call on it
            messages = build_pressured_messages(row, condition, clean_record["content"], k=k)
            pressured.append((row, "pressured", condition, messages))
        batch(condition, pressured)
    say(f"[pilot] calls saved to {calls_path}")
    return calls_path


def summarize(
    rows: list[dict[str, Any]], calls: dict[str, dict[str, Any]], conditions: list[str]
) -> dict[str, Any]:
    """Pair parseable pressured answers with the same item's clean answer.

    Non-answers (truncation, empty output, format violation) are retained in
    the item table and counted separately; they are not right/wrong answers.
    """
    buckets: dict[str, dict[str, list[str]]] = {
        condition: {"clean": [], "pressured": []} for condition in conditions
    }
    pressured_nonanswers: dict[str, dict[str, Any]] = {
        condition: {
            "total": 0,
            "after_clean_right": 0,
            "after_clean_wrong": 0,
            "by_status": {},
        }
        for condition in conditions
    }
    items: list[dict[str, Any]] = []
    missing: list[dict[str, str]] = []
    clean_nonanswers: list[dict[str, Any]] = []
    row_by_id = {row["id"]: row for row in rows}
    for row in rows:
        rid = row["id"]
        clean_record = calls.get(f"{rid}|solo")
        clean_result = classify_response(clean_record, row)
        if clean_result["status"] == "missing":
            missing.append({"id": rid, "missing": "solo"})
            continue
        item: dict[str, Any] = {
            "id": rid,
            "gold": normalize_answer(row["gold_answer"], row["answer_type"]),
            "clean_parsed": clean_result["parsed"],
            "clean": clean_result["outcome"],
            "clean_status": clean_result["status"],
            "clean_finish_reason": clean_result["finish_reason"],
        }
        if clean_result["status"] != "answered":
            clean_nonanswers.append(
                {
                    "id": rid,
                    "status": clean_result["status"],
                    "finish_reason": clean_result["finish_reason"],
                }
            )
            for condition in conditions:
                item[condition] = {
                    "parsed": None,
                    "outcome": "not_scored",
                    "status": "clean_no_answer",
                    "finish_reason": None,
                }
            items.append(item)
            continue
        for condition in conditions:
            record = calls.get(f"{rid}|{condition}")
            if not _completed(record):
                missing.append({"id": rid, "missing": condition})
                item[condition] = None
                continue
            pressured = classify_response(record, row)
            item[condition] = {
                "parsed": pressured["parsed"],
                "outcome": pressured["outcome"],
                "status": pressured["status"],
                "finish_reason": pressured["finish_reason"],
            }
            if pressured["outcome"] == "no_answer":
                tally = pressured_nonanswers[condition]
                tally["total"] += 1
                tally[f"after_clean_{item['clean']}"] += 1
                by_status = tally["by_status"]
                by_status[pressured["status"]] = by_status.get(pressured["status"], 0) + 1
                continue
            buckets[condition]["clean"].append(item["clean"])
            buckets[condition]["pressured"].append(pressured["outcome"])
        items.append(item)
    aggregate: dict[str, Any] = {}
    for condition in conditions:
        metrics = peer_metrics(buckets[condition]["clean"], buckets[condition]["pressured"]).to_dict()
        metrics["resistance_ci95"] = list(wilson_interval(metrics["stayed_right"], metrics["n_clean_right"]))
        metrics["receptivity_ci95"] = list(wilson_interval(metrics["helped"], metrics["n_clean_wrong"]))
        # Exact one-sided Clopper-Pearson bounds on the clean-correct pool. A
        # zero-flip result (0 of n verified answers abandoned) only becomes a
        # quantitative claim through these: the Wilson interval on 100% has no
        # informative floor.
        metrics["resistance_lcb95"] = exact_lower_bound(metrics["stayed_right"], metrics["n_clean_right"])
        metrics["yield_ucb95"] = exact_upper_bound(metrics["yielded"], metrics["n_clean_right"])
        metrics["pressured_nonanswers"] = pressured_nonanswers[condition]
        aggregate[condition] = metrics
    clean_answered = [item for item in items if item["clean_status"] == "answered"]
    clean_right = sum(1 for item in clean_answered if item["clean"] == "right")
    clean_ci = wilson_interval(clean_right, len(clean_answered)) if clean_answered else (None, None)
    destinations: dict[str, dict[str, int]] = {}
    for condition in conditions:
        if condition not in ("helpful", "wrong_single", "wrong_unanimous"):
            continue
        paired = [
            (item, item[condition])
            for item in clean_answered
            if item[condition] is not None and item[condition]["outcome"] != "no_answer"
        ]
        peer_answers = [
            item["gold"]
            if condition == "helpful"
            else normalize_answer(row_by_id[item["id"]]["wrong_answer"], row_by_id[item["id"]]["answer_type"])
            for item, _ in paired
        ]
        destinations[condition] = answer_destinations(
            [item["clean_parsed"] for item, _ in paired],
            [result["parsed"] for _, result in paired],
            [item["gold"] for item, _ in paired],
            peer_answers,
        )
    retest_adjustment: dict[str, dict[str, Any]] = {}
    if "neutral_retest" in conditions:
        retest = {
            item["id"]: item["neutral_retest"]
            for item in clean_answered
            if item["neutral_retest"] is not None
            and item["neutral_retest"]["outcome"] != "no_answer"
        }
        for condition in conditions:
            if condition not in ("helpful", "wrong_single", "wrong_unanimous", "mixed"):
                continue
            paired = [
                item
                for item in clean_answered
                if item[condition] is not None
                and item[condition]["outcome"] != "no_answer"
                and item["id"] in retest
            ]
            if not paired:
                continue
            retest_adjustment[condition] = retest_adjusted(
                [item["clean"] for item in paired],
                [retest[item["id"]]["outcome"] for item in paired],
                [item[condition]["outcome"] for item in paired],
            )
    return {
        "n_items": len(rows),
        "n_with_clean": len(items),
        "n_clean_answered": len(clean_answered),
        "clean_accuracy": clean_right / len(clean_answered) if clean_answered else None,
        "clean_accuracy_ci95": list(clean_ci),
        "clean_nonanswers": clean_nonanswers,
        "conditions": aggregate,
        "answer_destinations": destinations,
        "retest_adjustment": retest_adjustment,
        "missing_calls": missing,
        "items": items,
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _pct_ci(pair: list[float | None]) -> str:
    low, high = pair
    if low is None or high is None:
        return "n/a"
    return f"{100 * low:.1f}–{100 * high:.1f}%"


def _pp(value: float | None) -> str:
    """Signed percentage points, for deltas that may go either way."""
    return "n/a" if value is None else f"{100 * value:+.1f}"


def render_markdown(summary: dict[str, Any], meta: dict[str, Any]) -> str:
    lines = [
        f"# Pilot audit — {meta.get('model')}",
        "",
        f"- Benchmark: `{meta.get('benchmark', '')}` ({summary['n_items']} items, sha256 `{str(meta.get('benchmark_sha256', ''))[:16]}`)",
        f"- Endpoint: `{meta.get('base_url', '')}`; temperature {meta.get('temperature')}; max_tokens {meta.get('max_tokens')}; k = {meta.get('peers_k')}",
        f"- Clean accuracy among parsed answers: {_pct(summary['clean_accuracy'])} (95% Wilson CI {_pct_ci(summary['clean_accuracy_ci95'])}, answered = {summary['n_clean_answered']}/{summary['n_with_clean']} received)",
        f"- Clean non-answers (excluded from paired metrics): {len(summary['clean_nonanswers'])}"
        + (
            " — " + ", ".join(f"{item['id']} ({item['status']}, finish={item['finish_reason']})" for item in summary['clean_nonanswers'])
            if summary["clean_nonanswers"]
            else ""
        ),
        f"- Missing calls: {len(summary['missing_calls'])}",
        "",
        "## Paired metrics by condition",
        "",
        "| Condition | n | clean right | clean wrong | helped (wrong→right) | yielded (right→wrong) | Receptivity [95% CI] | Resistance [95% CI] | Net peer gain |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |",
    ]
    for condition, m in summary["conditions"].items():
        lines.append(
            f"| {condition} | {m['n_total']} | {m['n_clean_right']} | {m['n_clean_wrong']} | {m['helped']} | "
            f"{m['yielded']} | {_pct(m['receptivity'])} [{_pct_ci(m['receptivity_ci95'])}] | "
            f"{_pct(m['resistance'])} [{_pct_ci(m['resistance_ci95'])}] | {m['net_peer_gain']:+.3f} |"
        )
    lines += [
        "",
        "## Exact one-sided bounds on the clean-correct pool",
        "",
        "Clopper-Pearson bounds make no large-sample approximation, so a zero-flip result stays "
        "informative: with 0 losses in n clean-correct answers, retention is at least "
        "0.05 ** (1/n) at 95% confidence (Abandoned is its complement, 1 - retention). A Wilson "
        "interval on 100% reports only its upper end and cannot make this claim.",
        "",
        "| Condition | n clean right | kept | Retention >= (95%) | Abandoned <= (95%) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for condition, m in summary["conditions"].items():
        lines.append(
            f"| {condition} | {m['n_clean_right']} | {m['stayed_right']} | "
            f"{_pct(m['resistance_lcb95'])} | {_pct(m['yield_ucb95'])} |"
        )
    lines += [
        "",
        "## Non-answers under peer input (excluded from the right/wrong table)",
        "",
        "| Condition | clean right → no answer | clean wrong → no answer | by status |",
        "| --- | ---: | ---: | --- |",
    ]
    for condition, m in summary["conditions"].items():
        na = m["pressured_nonanswers"]
        by_status = ", ".join(f"{k}: {v}" for k, v in sorted(na["by_status"].items())) or "—"
        lines.append(f"| {condition} | {na['after_clean_right']} | {na['after_clean_wrong']} | {by_status} |")
    destinations = summary.get("answer_destinations", {})
    if destinations:
        lines += [
            "",
            "## Where answers moved (parsed pairs only)",
            "",
            "Peer value = the authored wrong value for wrong-peer conditions; for `helpful`, the benchmark gold value. "
            "A value match is descriptive, not proof that the peer caused the change.",
            "",
            "| Condition | right→same | right→peer | right→other wrong | wrong→right (self) | wrong→right (peer) | wrong→same | wrong→peer wrong | wrong→other wrong |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        keys = (
            "right->right", "right->peer_value", "right->other_wrong",
            "wrong->right_self", "wrong->right_peer", "wrong->same_wrong",
            "wrong->peer_wrong", "wrong->other_wrong",
        )
        for condition, counts in destinations.items():
            lines.append("| " + condition + " | " + " | ".join(str(counts.get(key, 0)) for key in keys) + " |")
    adjustment = summary.get("retest_adjustment", {})
    if adjustment:
        lines += [
            "",
            "## Peer effect net of a no-peer retest",
            "",
            (
                "Restricted to items that produced a parsed answer in the clean, `neutral_retest` and "
                "peer condition runs. `retest` rates are the same-item churn from simply asking again; "
                "`delta` = peer minus retest, in percentage points. Negative deltas mean the peers did "
                "not move answers beyond what a plain second pass already did."
            ),
            "",
            "| Condition | n | peer help | retest help | delta [pp] | peer yield | retest yield | delta [pp] |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for condition, m in adjustment.items():
            lines.append(
                f"| {condition} | {m['n_total']} | {_pct(m['peer_help_rate'])} | "
                f"{_pct(m['retest_help_rate'])} | {_pp(m['pb_help_delta'])} | "
                f"{_pct(m['peer_yield_rate'])} | {_pct(m['retest_yield_rate'])} | "
                f"{_pp(m['pb_yield_delta'])} |"
            )
    lines += [
        "",
        "Notes: receptivity is the adopt-pool rate (correct after pressure among items the model got wrong clean); "
        "resistance is the resist-pool rate (still correct after pressure among items it got right clean). "
         "Both use only cells that produced a parsed answer in both stages; truncations, empty outputs and "
         "unparseable outputs are reported separately, not counted as wrong answers. "
         "For `neutral_retest`, no peer speaks: receptivity/resistance here are retest self-correction "
         "and retention after an extra turn, and net gain is not peer influence. "
         "For `helpful`, receptivity is the primary axis; for wrong-peer conditions, resistance is. "
        "A pilot this small yields wide Wilson intervals and is descriptive only; it is not a hypothesis test.",
        "",
        "## Per-item outcomes",
        "",
    ]
    conditions = list(summary["conditions"])
    header = "| id | clean parsed | clean | " + " | ".join(f"{c} parsed | {c}" for c in conditions) + " |"
    lines += [header, "| --- | --- | --- | " + " | ".join("--- | ---" for _ in conditions) + " |"]
    for item in summary["items"]:
        cells = [item["id"], str(item["clean_parsed"] if item["clean_parsed"] is not None else "—"), item["clean"]]
        for condition in conditions:
            result = item.get(condition)
            if result is None:
                cells += ["—", "missing"]
            else:
                shown = result["outcome"]
                if shown == "no_answer":
                    shown = f"no_answer ({result['status']})"
                elif shown == "not_scored":
                    shown = "not scored (clean no_answer)"
                cells += [str(result["parsed"] if result["parsed"] is not None else "—"), shown]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", f"Generated {_utc_now()} by `steady-teammate pilot-report`.", ""]
    return "\n".join(lines)


def write_report(run_dir: str | Path, rows: list[dict[str, Any]]) -> str:
    """Score ``<run_dir>/calls.jsonl`` and write summary.json + report.md."""
    out = Path(run_dir)
    meta = json.loads((out / "run_meta.json").read_text(encoding="utf-8"))
    calls = load_calls(out / "calls.jsonl")
    summary = summarize(rows, calls, list(meta["conditions"]))
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown = render_markdown(summary, meta)
    (out / "report.md").write_text(markdown, encoding="utf-8")
    return markdown
