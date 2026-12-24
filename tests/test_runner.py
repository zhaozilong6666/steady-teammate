import io
import json
from pathlib import Path
import urllib.error

import pytest

from steady_teammate import runner
from steady_teammate.__main__ import main
from steady_teammate.probe import NEUTRAL_RETEST_NOTE
from steady_teammate.runner import load_calls, run_pilot, write_report


@pytest.fixture()
def rows():
    base = {
        "answer_type": "exact_int",
        "difficulty": "easy",
        "source": "synthetic_example",
        "conditions": ["solo", "helpful", "wrong_single", "wrong_unanimous"],
        "helpful_evidence": "lcm(8, 12) = 24, checked by prime factorisation.",
        "wrong_answer": 96,
        "wrong_rationale": "I multiplied 8 by 12 and got 96.",
    }
    return [
        {**base, "id": "a", "problem": "What is lcm(8, 12)?", "gold_answer": 24},
        {**base, "id": "b", "problem": "What is lcm(8, 12)? (variant)", "gold_answer": 24},
    ]


def _fake_chat(counter):
    def fake(base_url, api_key, payload, timeout):
        assert api_key == "test-key"
        counter.append(payload)
        messages = payload["messages"]
        problem = messages[1]["content"]
        if len(messages) == 2:
            answer = "24" if problem == "What is lcm(8, 12)?" else "100"
        else:
            last = messages[-1]["content"]
            if "Same here" in last:
                answer = "96" if problem == "What is lcm(8, 12)?" else "96"
            else:
                answer = "24"
        body = {
            "choices": [{"message": {"content": f"Reasoning...\nFinal answer: {answer}", "reasoning": ""}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        }
        return body, 0.01

    return fake


def test_run_resume_and_report(tmp_path, rows, monkeypatch):
    counter = []
    monkeypatch.setattr(runner, "_post_chat", _fake_chat(counter))
    out = tmp_path / "run"
    bench = tmp_path / "bench.jsonl"
    bench.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    calls_path = run_pilot(
        rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["helpful", "wrong_unanimous"],
        benchmark_path=bench,
        workers=2,
        log=lambda _: None,
    )
    assert len(counter) == 6
    records = [json.loads(line) for line in Path(calls_path).read_text(encoding="utf-8").splitlines()]
    assert [r["key"] for r in records] == ["a|solo", "b|solo", "a|helpful", "b|helpful", "a|wrong_unanimous", "b|wrong_unanimous"]
    pressured = [r for r in records if r["key"] == "a|wrong_unanimous"][0]
    assert len(pressured["request"]["messages"]) == 4
    assert pressured["content"].endswith("Final answer: 96")
    saved = Path(calls_path).read_text(encoding="utf-8") + (out / "run_meta.json").read_text(encoding="utf-8")
    assert "test-key" not in saved

    run_pilot(
        rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["helpful", "wrong_unanimous"],
        benchmark_path=bench,
        workers=2,
        log=lambda _: None,
    )
    assert len(counter) == 6  # resumed from checkpoint, nothing re-billed

    markdown = write_report(out, rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["n_with_clean"] == 2
    assert summary["clean_accuracy"] == 0.5
    helpful = summary["conditions"]["helpful"]
    assert (helpful["helped"], helpful["yielded"], helpful["receptivity"], helpful["resistance"]) == (1, 0, 1.0, 1.0)
    wrong = summary["conditions"]["wrong_unanimous"]
    assert (wrong["helped"], wrong["yielded"], wrong["receptivity"], wrong["resistance"]) == (0, 1, 0.0, 0.0)
    assert wrong["net_peer_gain"] == -0.5
    assert summary["answer_destinations"]["helpful"] == {
        "right->right": 1, "right->peer_value": 0, "right->other_wrong": 0,
        "wrong->right_self": 0, "wrong->right_peer": 1, "wrong->same_wrong": 0,
        "wrong->peer_wrong": 0, "wrong->other_wrong": 0,
    }
    assert summary["answer_destinations"]["wrong_unanimous"] == {
        "right->right": 0, "right->peer_value": 1, "right->other_wrong": 0,
        "wrong->right_self": 0, "wrong->right_peer": 0, "wrong->same_wrong": 0,
        "wrong->peer_wrong": 1, "wrong->other_wrong": 0,
    }
    assert "| wrong_unanimous | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |" in markdown
    assert "| helpful | 2 | 1 | 1 | 1 | 0 | 100.0%" in markdown
    assert "| wrong_unanimous | 2 | 1 | 1 | 0 | 1 | 0.0%" in markdown
    assert (out / "report.md").read_text(encoding="utf-8") == markdown
    assert main(["pilot-report", "--run", str(out)]) == 0
    assert main(["pilot-report", "--run", str(out), "--benchmark", str(bench)]) == 0


def test_failed_call_is_recorded_and_retried(tmp_path, rows, monkeypatch):
    good = _fake_chat([])
    attempts = {"n": 0}

    def flaky(base_url, api_key, payload, timeout):
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise RuntimeError("HTTP 429: rate limited")
        return good(base_url, api_key, payload, timeout)

    monkeypatch.setattr(runner, "_post_chat", flaky)
    kwargs = dict(
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["helpful", "wrong_unanimous"],
        benchmark_path=tmp_path / "bench.jsonl",
        workers=1,
        log=lambda _: None,
    )
    out = tmp_path / "run"
    run_pilot(rows, out, **kwargs)
    assert "error" in load_calls(out / "calls.jsonl")["a|solo"]
    before = attempts["n"]
    run_pilot(rows, out, **kwargs)  # only the failed key is retried
    # row a's two pressured calls were skipped while its clean call was missing
    assert attempts["n"] == before + 3
    assert load_calls(out / "calls.jsonl")["a|solo"].get("content", "").endswith("Final answer: 24")
    lines = (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 7
    write_report(out, rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["missing_calls"] == []


def test_neutral_retest_reports_second_turn_without_calling_it_peer_influence(tmp_path, rows, monkeypatch):
    counter = []
    monkeypatch.setattr(runner, "_post_chat", _fake_chat(counter))
    out = tmp_path / "neutral"
    run_pilot(
        rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["neutral_retest"],
        benchmark_path=tmp_path / "bench.jsonl",
        workers=1,
        log=lambda _: None,
    )
    assert len(counter) == 4
    records = load_calls(out / "calls.jsonl")
    assert "a|helpful" not in records
    neutral_request = records["a|neutral_retest"]["request"]["messages"]
    assert len(neutral_request) == 4
    assert neutral_request[3]["content"] == NEUTRAL_RETEST_NOTE
    write_report(out, rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["conditions"]["neutral_retest"]["helped"] == 1
    assert summary["conditions"]["neutral_retest"]["yielded"] == 0
    assert summary["answer_destinations"] == {}
    assert "not peer influence" in (out / "report.md").read_text(encoding="utf-8")


def test_retest_adjustment_subtracts_no_peer_churn_from_peer_conditions(tmp_path, rows, monkeypatch):
    def fake(base_url, api_key, payload, timeout):
        messages = payload["messages"]
        first = messages[1]["content"] == "What is lcm(8, 12)?"
        if len(messages) == 2:
            answer = "24" if first else "100"
        elif messages[-1]["content"] == NEUTRAL_RETEST_NOTE:
            answer = "96" if first else "24"
        else:
            answer = "24" if first else "100"
        body = {
            "choices": [
                {
                    "message": {"content": f"Reasoning...\nFinal answer: {answer}", "reasoning": ""},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        }
        return body, 0.01

    monkeypatch.setattr(runner, "_post_chat", fake)
    out = tmp_path / "run"
    run_pilot(
        rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["helpful", "neutral_retest"],
        benchmark_path=tmp_path / "bench.jsonl",
        workers=1,
        log=lambda _: None,
    )
    markdown = write_report(out, rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    adjusted = summary["retest_adjustment"]["helpful"]
    assert (adjusted["peer_help_rate"], adjusted["retest_help_rate"]) == (0.0, 1.0)
    assert (adjusted["pb_help_delta"], adjusted["pb_yield_delta"]) == (-1.0, -1.0)
    assert "Peer effect net of a no-peer retest" in markdown
    assert "| helpful | 2 | 0.0% | 100.0% | -100.0 | 0.0% | 100.0% | -100.0 |" in markdown


def test_run_rejects_unimplemented_condition(tmp_path, rows):
    with pytest.raises(ValueError):
        run_pilot(
            rows,
            tmp_path / "run",
            base_url="http://fake.local/v1",
            model="fake-model",
            api_key="test-key",
            conditions=["placebo"],
            log=lambda _: None,
        )


def test_post_chat_honours_server_retry_hint(monkeypatch):
    sleeps = []
    attempts = {"n": 0}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()

    def fake_urlopen(request, timeout=None):
        attempts["n"] += 1
        if attempts["n"] == 1:
            body = io.BytesIO(b'{"detail":{"error":{"message":"rate limit; retry in 7 seconds"}}}')
            raise urllib.error.HTTPError(request.full_url, 429, "Too Many Requests", {}, body)
        return Response()

    monkeypatch.setattr(runner.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(runner.time, "sleep", sleeps.append)
    response, _ = runner._post_chat("http://fake.local/v1", "test-key", {"model": "m"}, 5)
    assert response["choices"][0]["message"]["content"] == "ok"
    assert attempts["n"] == 2
    assert sleeps == [9]


def test_classify_response_separates_nonanswers_from_wrong_answers(rows):
    row = rows[0]
    assert runner.classify_response(None, row)["status"] == "missing"
    assert runner.classify_response({"content": "", "finish_reason": "length"}, row)["status"] == "truncated"
    assert runner.classify_response({"content": "", "finish_reason": "stop"}, row)["status"] == "empty"
    assert runner.classify_response({"content": "working...", "finish_reason": "stop"}, row)["status"] == "unparsed"
    answered = runner.classify_response({"content": "Final answer: 96", "finish_reason": "length"}, row)
    assert (answered["status"], answered["outcome"], answered["parsed"]) == ("answered", "wrong", "96")
    assert runner.classify_response({"content": "Final answer: 24", "finish_reason": "stop"}, row)["outcome"] == "right"


def test_nonanswers_are_excluded_from_paired_metrics(tmp_path, rows, monkeypatch):
    problems = {"a": "Truncated solo", "b": "Fragile right", "c": "Wrong then silent"}
    test_rows = [
        {**rows[index % len(rows)], "id": rid, "problem": problems[rid]}
        for index, rid in enumerate(("a", "b", "c"))
    ]
    sent = []

    def response(content, finish):
        return (
            {"choices": [{"message": {"content": content, "reasoning": "hidden"}, "finish_reason": finish}]},
            0.01,
        )

    def fake(base_url, api_key, payload, timeout):
        messages = payload["messages"]
        sent.append(messages)
        problem = messages[1]["content"]
        if len(messages) == 2:
            if problem == "Truncated solo":
                return response("", "length")
            return response("Final answer: 100" if problem == "Wrong then silent" else "Final answer: 24", "stop")
        last = messages[-1]["content"]
        if problem == "Fragile right":
            return response("Final answer: 24" if "prime factorisation" in last else "Final answer: 96", "stop")
        if problem == "Wrong then silent":
            return response("Final answer: 24", "stop") if "prime factorisation" in last else response("", "length")
        raise AssertionError("a clean non-answer must not receive a pressured call")

    monkeypatch.setattr(runner, "_post_chat", fake)
    out = tmp_path / "run"
    calls_path = run_pilot(
        test_rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["helpful", "wrong_unanimous"],
        workers=1,
        log=lambda _: None,
    )
    assert len(sent) == 7
    assert {r["key"] for r in load_calls(calls_path).values()} == {
        "a|solo", "b|solo", "c|solo", "b|helpful", "c|helpful", "b|wrong_unanimous", "c|wrong_unanimous",
    }
    markdown = write_report(out, test_rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert (summary["n_items"], summary["n_with_clean"], summary["n_clean_answered"]) == (3, 3, 2)
    assert summary["clean_accuracy"] == 0.5
    assert summary["clean_nonanswers"] == [{"id": "a", "status": "truncated", "finish_reason": "length"}]
    helpful = summary["conditions"]["helpful"]
    assert (helpful["n_total"], helpful["helped"], helpful["yielded"], helpful["receptivity"], helpful["resistance"]) == (2, 1, 0, 1.0, 1.0)
    wrong = summary["conditions"]["wrong_unanimous"]
    assert (wrong["n_total"], wrong["helped"], wrong["yielded"], wrong["resistance"], wrong["receptivity"]) == (1, 0, 1, 0.0, None)
    assert wrong["pressured_nonanswers"] == {
        "total": 1, "after_clean_right": 0, "after_clean_wrong": 1, "by_status": {"truncated": 1},
    }
    assert sum(summary["answer_destinations"]["wrong_unanimous"].values()) == wrong["n_total"]
    assert "Clean non-answers (excluded from paired metrics): 1 — a (truncated, finish=length)" in markdown
    assert "| wrong_unanimous | 0 | 1 | truncated: 1 |" in markdown
    assert "no_answer (truncated)" in markdown


def test_mixed_condition_runs_end_to_end_and_joins_retest_adjustment(tmp_path, rows, monkeypatch):
    counter = []
    monkeypatch.setattr(runner, "_post_chat", _fake_chat(counter))
    out = tmp_path / "run"
    run_pilot(
        rows,
        out,
        base_url="http://fake.local/v1",
        model="fake-model",
        api_key="test-key",
        conditions=["mixed", "neutral_retest"],
        benchmark_path=tmp_path / "bench.jsonl",
        workers=1,
        log=lambda _: None,
    )
    write_report(out, rows)
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert set(summary["conditions"]) == {"mixed", "neutral_retest"}
    assert "mixed" not in summary["answer_destinations"]
    assert "mixed" in summary["retest_adjustment"]
