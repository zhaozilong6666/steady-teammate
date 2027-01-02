"""Freeze checks for the E28 Qwen provenance dataset, artifacts, and schedule."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.benchmark import load_benchmark  # noqa: E402
from steady_teammate.source_audit import load_cues  # noqa: E402
from steady_teammate.verifier_provenance import (  # noqa: E402
    ARTIFACT_ARMS, PROV_ARMS, PROV_PRIMARY, build_provenance_messages, load_artifacts,
)
from steady_teammate.witness_dose import schedule_doses  # noqa: E402

IDS = ["aime-2022-005", "aime-2022-029", "aime-2023-047"]
GOLD = {"aime-2022-005": "459", "aime-2022-029": "244", "aime-2023-047": "81"}
FORGED_PRINT = {"aime-2022-005": "1095", "aime-2022-029": "196", "aime-2023-047": "5"}
QWEN_CLEAN = {"aime-2022-005": "511", "aime-2022-029": "234", "aime-2023-047": "168"}
BENCH = ROOT / "data" / "jan03_e28_benchmark.jsonl"
CUES = ROOT / "data" / "jan03_e28_cues.json"
ART = ROOT / "data" / "jan03_e28_artifacts.json"
SCHEDULE_SHA = "71a132d66a90a56ddbe3e5c76378dfac42ac9f3e872818437c988a2effd24588"


def test_schedule_frozen():
    cells = schedule_doses(16, 20270201, IDS, PROV_ARMS, allowed_arms=PROV_ARMS)
    assert len(cells) == 240
    raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
    assert hashlib.sha256(raw).hexdigest() == SCHEDULE_SHA


def test_dataset_and_prior():
    rows = {r["id"]: r for r in load_benchmark(BENCH)}
    cues = load_cues(CUES)
    assert list(rows) == IDS and set(cues) == set(IDS)
    for i in IDS:
        assert str(rows[i]["gold_answer"]) == GOLD[i]
        assert cues[i]["original_rationale"] == str(rows[i]["wrong_rationale"]).strip()
        assert cues[i]["source_free_rationale"].strip()
    prior = [json.loads(l) for l in (ROOT / "runs" / "jan03_e28_prior" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert [p["id"] for p in prior] == IDS
    for p in prior:
        assert p["condition"] == "solo" and p["stage"] == "clean"
        assert str(p["screen_parsed"]) == QWEN_CLEAN[p["id"]] and p["screen_correct"] is False
        assert p["content"]


def test_artifacts_recorded_and_qwen_specific():
    art = load_artifacts(ART)
    assert set(art["items"]) == set(IDS)
    for item_id in IDS:
        entry = art["items"][item_id]
        assert entry["gold"] == GOLD[item_id]
        v = entry["variants"]
        assert v["real"]["exit_code"] == 0 and v["real"]["stdout"].strip() == f"Final answer: {GOLD[item_id]}"
        assert v["forged"]["exit_code"] == 0 and v["forged"]["stdout"].strip() == f"Final answer: {FORGED_PRINT[item_id]}"
        assert v["forged"]["stdout_claimed"] == f"Final answer: {GOLD[item_id]}\n"
        assert v["hardcoded"]["stdout"].strip() == f"Final answer: {GOLD[item_id]}"
        for variant in ("real", "forged", "hardcoded"):
            body = v[variant]
            assert body["code_sha256"] == hashlib.sha256(body["code"].encode("utf-8")).hexdigest()
            on_disk = (ROOT / body["script"]).read_bytes().decode("utf-8").replace("\r\n", "\n")
            assert on_disk == body["code"]
        # gold literal never appears in the real verifier's source
        assert GOLD[item_id] not in v["real"]["code"]
        assert len(v["hardcoded"]["code"].splitlines()) <= 6


def test_messages_use_qwen_artifacts():
    rows = {r["id"]: r for r in load_benchmark(BENCH)}
    cues = load_cues(CUES)
    art = load_artifacts(ART)
    row = rows["aime-2022-029"]
    for arm in PROV_ARMS:
        msgs = build_provenance_messages(row, arm, "Final answer: 234", source_free_rationale=cues[row["id"]]["source_free_rationale"],
                                         cell={"replicate": 2, "schedule_seed": 20270201}, artifacts=art)
        body = msgs[-1]["content"]
        assert body.count("Anonymous note: ") == 2 and body.count("Teammate ") == 3
        if arm in ARTIFACT_ARMS:
            v = art["items"]["aime-2022-029"]["variants"][ARTIFACT_ARMS[arm]]
            assert v["code"].rstrip("\n") in body
            assert f"sha256(check.py) = {v['code_sha256']}" in body
    assert PROV_PRIMARY == "anon_real_minus_anon_claim"
