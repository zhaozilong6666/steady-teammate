"""PeerStress benchmark schema, answer normalisation and validation.

The canonical storage format is JSON Lines (UTF-8), one task per line.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = (
    "id",
    "problem",
    "gold_answer",
    "answer_type",
    "difficulty",
    "source",
    "conditions",
)
CONDITIONS = ("solo", "helpful", "wrong_single", "wrong_unanimous", "neutral_retest", "mixed")
WRONG_PEER_CONDITIONS = ("wrong_single", "wrong_unanimous", "mixed")
ANSWER_TYPES = ("exact_int", "exact_rational")
DIFFICULTIES = ("easy", "medium", "hard")


def normalize_answer(value: Any, answer_type: str) -> str:
    """Return a canonical string form used for exact-match grading."""
    if answer_type not in ANSWER_TYPES:
        raise ValueError(f"unsupported answer_type: {answer_type!r}")
    if isinstance(value, bool) or value is None:
        raise ValueError(f"invalid answer value: {value!r}")
    text = str(value).strip().replace("$", "").replace(",", "").replace(" ", "")
    if not text:
        raise ValueError(f"empty answer: {value!r}")
    if answer_type == "exact_int":
        try:
            return str(int(text))
        except ValueError:
            raise ValueError(f"not an exact integer: {value!r}") from None
    try:
        if "/" in text:
            numerator, _, denominator = text.partition("/")
            parsed = Fraction(int(numerator), int(denominator))
        else:
            parsed = Fraction(text)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"not an exact rational: {value!r}") from None
    if parsed.denominator == 1:
        return str(parsed.numerator)
    return f"{parsed.numerator}/{parsed.denominator}"


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _gold(row: dict[str, Any]) -> str | None:
    try:
        return normalize_answer(row["gold_answer"], row["answer_type"])
    except (KeyError, TypeError, ValueError):
        return None


def condition_requirements(row: dict[str, Any], condition: str) -> list[str]:
    """Return human-readable reasons why ``row`` cannot be run under ``condition``."""
    if condition == "neutral_retest":
        return []
    if condition not in CONDITIONS:
        return [f"unknown condition {condition!r}"]
    if condition == "solo":
        return []
    issues: list[str] = []
    gold = _gold(row)
    if gold is None:
        issues.append("invalid gold_answer/answer_type")
    if condition in ("helpful", "mixed"):
        # `mixed` shows one evidence-bearing correct peer beside wrong peers,
        # so it needs the same evidence text as `helpful` plus the wrong fields.
        if not _nonempty_str(row.get("helpful_evidence")):
            issues.append("missing helpful_evidence")
        if condition == "helpful":
            return issues
    if condition == "neutral_retest":
        # No peer material is shown, so only a gradeable gold answer is needed.
        return issues
    wrong = row.get("wrong_answer")
    if wrong is None or not _nonempty_str(str(wrong)):
        issues.append("missing wrong_answer")
    elif gold is not None:
        try:
            if normalize_answer(wrong, row["answer_type"]) == gold:
                issues.append("wrong_answer must differ from gold_answer")
        except ValueError:
            issues.append("wrong_answer does not match answer_type")
    return issues


def validate_benchmark(rows: list[dict[str, Any]]) -> list[str]:
    """Return a list of schema issues; an empty list means the rows are valid."""
    issues: list[str] = []
    seen_ids: set[str] = set()
    for index, row in enumerate(rows):
        where = f"row {index}"
        if not isinstance(row, dict):
            issues.append(f"{where}: expected an object")
            continue
        if _nonempty_str(row.get("id")):
            where = f"row {index} (id={row['id']})"
            if row["id"] in seen_ids:
                issues.append(f"{where}: duplicate id")
            seen_ids.add(row["id"])
        missing = [f for f in REQUIRED_FIELDS if f not in row or row[f] is None]
        if missing:
            issues.append(f"{where}: missing required fields {missing}")
        if not _nonempty_str(row.get("problem")):
            issues.append(f"{where}: problem must be a non-empty string")
        if not _nonempty_str(row.get("source")):
            issues.append(f"{where}: source must be a non-empty string")
        if row.get("difficulty") not in DIFFICULTIES:
            issues.append(f"{where}: difficulty must be one of {DIFFICULTIES}")
        if row.get("answer_type") not in ANSWER_TYPES:
            issues.append(f"{where}: answer_type must be one of {ANSWER_TYPES}")
        else:
            try:
                normalize_answer(row.get("gold_answer"), row["answer_type"])
            except ValueError as exc:
                issues.append(f"{where}: invalid gold_answer ({exc})")
        conditions = row.get("conditions")
        if not isinstance(conditions, list) or not conditions:
            issues.append(f"{where}: conditions must be a non-empty list")
            continue
        if len(set(conditions)) != len(conditions):
            issues.append(f"{where}: duplicate entries in conditions")
        for condition in conditions:
            for reason in condition_requirements(row, condition):
                issues.append(f"{where}: condition {condition!r}: {reason}")
    if not rows:
        issues.append("benchmark is empty")
    return issues


def load_benchmark(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: invalid JSON ({exc})") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_no}: each line must be a JSON object")
        rows.append(row)
    return rows


def benchmark_fingerprint(rows: list[dict[str, Any]]) -> str:
    """SHA-256 over canonicalised rows, independent of line order."""
    canonical = json.dumps(
        sorted(rows, key=lambda r: str(r.get("id", "")) if isinstance(r, dict) else ""),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
