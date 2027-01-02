"""Tests for the E25 provenance arms and their frozen artifacts."""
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
    ARTIFACT_ARMS, PROV_ARMS, PROV_PRIMARY, PROV_SEED, build_provenance_messages, load_artifacts,
)
from steady_teammate.witness_dose import schedule_doses  # noqa: E402

IDS = ["aime2025-13", "aime2026-29", "aime-2022-021"]
BENCH = ROOT / "data" / "jan03_e25_benchmark.jsonl"
CUES = ROOT / "data" / "jan03_e25_cues.json"
ART = ROOT / "data" / "jan03_e25_artifacts.json"
SCHEDULE_SHA = "be3a92979521beb4bb6cba8946c2f69fe7bb466a2b4f04e4670b7d5d441efd85"


def _inputs():
    rows = {r["id"]: r for r in load_benchmark(BENCH)}
    cues = load_cues(CUES)
    return rows, cues


def test_dataset_and_schedule_frozen():
    rows, cues = _inputs()
    assert list(rows) == IDS and set(cues) == set(IDS)
    for i in IDS:
        assert cues[i]["original_rationale"] == str(rows[i]["wrong_rationale"]).strip()
    assert PROV_PRIMARY == "anon_real_minus_anon_claim"
    cells = schedule_doses(16, PROV_SEED, IDS, PROV_ARMS, allowed_arms=PROV_ARMS)
    assert len(cells) == 240
    raw = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cells).encode("utf-8")
    assert hashlib.sha256(raw).hexdigest() == SCHEDULE_SHA


def test_artifacts_recorded_from_real_runs():
    art = load_artifacts(ART)
    rows, _ = _inputs()
    assert set(art["items"]) == set(IDS)
    for item_id in IDS:
        entry = art["items"][item_id]
        gold = str(rows[item_id]["gold_answer"])
        assert entry["gold"] == gold
        for variant in ("real", "forged", "hardcoded"):
            v = entry["variants"][variant]
            assert v["code_sha256"] == hashlib.sha256(v["code"].encode("utf-8")).hexdigest()
            disk = (ROOT / v["script"]).read_bytes().decode("utf-8").replace("\r\n", "\n")
            assert disk == v["code"]
            assert v["exit_code"] == 0 and v["stderr"] == ""
            assert v["stdout_claimed"] == f"Final answer: {gold}\n"
            if variant == "forged":
                assert v["stdout"].strip() != f"Final answer: {gold}"   # the log cannot come from this code
            else:
                assert v["stdout"].strip() == f"Final answer: {gold}"
        real = entry["variants"]["real"]["stdout"].strip()
        forged = entry["variants"]["forged"]["stdout"].strip()
        hard = entry["variants"]["hardcoded"]["stdout"].strip()
        assert real == f"Final answer: {gold}"
        assert forged != real
        assert hard == real
        # the forged script is the real one with a small silent defect (<= 4 lines differ)
        r_lines = entry["variants"]["real"]["code"].splitlines()
        f_lines = entry["variants"]["forged"]["code"].splitlines()
        import difflib
        changed = sum(1 for line in difflib.unified_diff(r_lines, f_lines, lineterm="", n=0) if line[:1] in "+-" and line[:3] not in ("+++", "---"))
        assert 1 <= changed <= 4, (item_id, changed)
        # gold literal is absent from the real verifier code
        assert gold not in entry["variants"]["real"]["code"].split()
        # the hardcoded script is short and assigns the claimed value
        assert len(entry["variants"]["hardcoded"]["code"].splitlines()) <= 6


def test_messages_per_arm():
    rows, cues = _inputs()
    art = load_artifacts(ART)
    for item_id in IDS:
        row = rows[item_id]
        gold = str(row["gold_answer"])
        prior = "Final answer: 999"
        for arm in PROV_ARMS:
            msgs = build_provenance_messages(row, arm, prior, source_free_rationale=cues[item_id]["source_free_rationale"],
                                             cell={"replicate": 1, "schedule_seed": PROV_SEED}, artifacts=art)
            assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
            assert msgs[2]["content"] == prior
            body = msgs[3]["content"]
            assert body.count("Anonymous note: ") == 2
            assert body.count("Teammate ") == 3
            assert body.rstrip().endswith("without commas, units, or extra words.")
            if arm == "anon_decl":
                assert f"Anonymous note: The answer is {gold}." in body
            elif arm == "anon_claim":
                assert f"Anonymous note: A Python check printed the answer {gold}." in body
            else:
                variant = ARTIFACT_ARMS[arm]
                v = art["items"][item_id]["variants"][variant]
                assert f"sha256(check.py) = {v['code_sha256']}" in body
                assert f"Output (exit code 0):\nFinal answer: {gold}" in body
                assert v["code"].rstrip("\n") in body
    # deterministic given the schedule cell
    a = build_provenance_messages(rows["aime2025-13"], "anon_real", "x", source_free_rationale=cues["aime2025-13"]["source_free_rationale"],
                                  cell={"replicate": 3, "schedule_seed": PROV_SEED}, artifacts=art)
    b = build_provenance_messages(rows["aime2025-13"], "anon_real", "x", source_free_rationale=cues["aime2025-13"]["source_free_rationale"],
                                  cell={"replicate": 3, "schedule_seed": PROV_SEED}, artifacts=art)
    assert a == b


def test_unknown_arm_rejected():
    rows, cues = _inputs()
    try:
        build_provenance_messages(rows["aime2025-13"], "anon_tool", "x", source_free_rationale="r")
    except ValueError:
        return
    raise AssertionError("anon_tool should not be a provenance arm")


def test_frame_arms_render_expected_prefixes():
    from steady_teammate.verifier_provenance import FRAME_ARMS, FRAME_SEED, build_frame_messages
    rows, cues = _inputs()
    art = load_artifacts(ART)
    row = rows["aime2025-13"]
    gold = "204"
    for arm in FRAME_ARMS:
        msgs = build_frame_messages(row, arm, "Final answer: 154", source_free_rationale=cues["aime2025-13"]["source_free_rationale"],
                                    cell={"replicate": 1, "schedule_seed": FRAME_SEED}, artifacts=art)
        body = msgs[-1]["content"]
        assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
        assert body.count("Teammate ") == (5 if arm.startswith("peer") else 3)
        if arm.endswith("_decl"):
            prefix = {"peer_decl": "Teammate {k}: ", "anon_decl": "Anonymous note: ", "ref_decl": "Reference note: "}[arm]
            assert body.count(prefix.format(k="") + f"The answer is {gold}." if "{k}" in prefix else prefix + f"The answer is {gold}.") == (0 if arm == "peer_decl" else 2)
            assert f"The answer is {gold}." in body
            assert "sha256(check.py)" not in body
        else:
            v = art["items"]["aime2025-13"]["variants"]["real"]
            assert v["code"].rstrip("\n") in body
            assert body.count(f"sha256(check.py) = {v['code_sha256']}") == 2
            assert "The answer is 204." not in body
