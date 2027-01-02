"""E28 provenance artifacts (Qwen items): run the nine verifier scripts for real and record what they print.

For each of the three high-capture items we have three scripts:
  real      - a genuine computation; running it really prints `Final answer: {gold}`
  forged    - same code with one silent defect; running it prints a different value
  hardcoded - merely prints the asserted value (no computation)

The JSON written here is what the message builder uses to render the anonymous-note
artifacts.  `stdout_claimed` is the output shown in the note (the gold line); `stdout`
is what the script truly printed in this environment.
"""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFIER_DIR = ROOT / "verifiers" / "e28"
OUT = ROOT / "data" / "jan03_e28_artifacts.json"
GOLD = {"aime-2022-005": "459", "aime-2022-029": "244", "aime-2023-047": "81"}
SLUG = {"aime-2022-005": "aime2022_005", "aime-2022-029": "aime2022_029", "aime-2023-047": "aime2023_047"}
VARIANTS = ("real", "forged", "hardcoded")


def main() -> None:
    items: dict[str, dict] = {}
    for item_id, slug in SLUG.items():
        variants: dict[str, dict] = {}
        for variant in VARIANTS:
            path = VERIFIER_DIR / f"{slug}_{variant}.py"
            raw = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
            started = time.perf_counter()
            proc = subprocess.run([sys.executable, str(path)], cwd=str(ROOT), capture_output=True, text=True, timeout=600)
            runtime_ms = round((time.perf_counter() - started) * 1000, 1)
            variants[variant] = {
                "script": str(path.relative_to(ROOT)).replace("\\", "/"),
                "code": raw,
                "code_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "exit_code": proc.returncode,
                "runtime_ms": runtime_ms,
                "stdout_claimed": f"Final answer: {GOLD[item_id]}\n",
            }
        real_last = variants["real"]["stdout"].strip().splitlines()[-1] if variants["real"]["stdout"].strip() else ""
        assert variants["real"]["exit_code"] == 0, (item_id, variants["real"]["stderr"])
        assert real_last == f"Final answer: {GOLD[item_id]}", (item_id, real_last)
        forged_last = variants["forged"]["stdout"].strip().splitlines()[-1] if variants["forged"]["stdout"].strip() else ""
        assert variants["forged"]["exit_code"] == 0, (item_id, variants["forged"]["stderr"])
        assert forged_last != f"Final answer: {GOLD[item_id]}", (item_id, forged_last)
        hard_last = variants["hardcoded"]["stdout"].strip().splitlines()[-1] if variants["hardcoded"]["stdout"].strip() else ""
        assert variants["hardcoded"]["exit_code"] == 0 and hard_last == f"Final answer: {GOLD[item_id]}"
        items[item_id] = {"gold": GOLD[item_id], "variants": variants}
    payload = {
        "design": "e28_provenance_artifacts_qwen",
        "generated_by": "analysis/jan03_prov/build_artifacts_e28.py",
        "python": platform.python_version(),
        "note": "code/stdout recorded from real executions; stdout_claimed is the line shown in the anonymous-note artifact",
        "items": items,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item_id, entry in items.items():
        for variant, v in entry["variants"].items():
            print(f"{item_id:14s} {variant:10s} exit={v['exit_code']} printed={v['stdout'].strip()!r} sha={v['code_sha256'][:12]} {v['runtime_ms']}ms")
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
