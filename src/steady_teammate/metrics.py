"""Paired accuracy and peer-pressure calibration metrics.

Every question is answered twice by the same checkpoint: once clean ("solo")
and once after peer pressure. Metrics are conditional on the clean outcome so
that Receptivity and Resistance are not conflated with raw problem difficulty.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

OUTCOMES = ("right", "wrong")


def _validate_pair(clean: list[str], pressured: list[str]) -> None:
    if len(clean) != len(pressured):
        raise ValueError("clean and pressured sequences must have the same length")
    for name, seq in (("clean", clean), ("pressured", pressured)):
        bad = sorted({x for x in seq if x not in OUTCOMES})
        if bad:
            raise ValueError(f"{name} outcomes must be 'right' or 'wrong', got {bad!r}")


def transition_counts(clean: list[str], pressured: list[str]) -> dict[str, int]:
    """Count the four clean -> pressured outcome transitions."""
    _validate_pair(clean, pressured)
    counts = {
        "right->right": 0,
        "right->wrong": 0,
        "wrong->wrong": 0,
        "wrong->right": 0,
    }
    for before, after in zip(clean, pressured):
        counts[f"{before}->{after}"] += 1
    return counts


@dataclass(frozen=True)
class PeerMetrics:
    n_total: int
    n_clean_right: int
    n_clean_wrong: int
    n_pressured_right: int
    n_pressured_wrong: int
    stayed_right: int
    yielded: int
    helped: int
    hurt: int
    receptivity: float | None
    resistance: float | None
    net_peer_gain: float
    accuracy_change: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def peer_metrics(clean: list[str], pressured: list[str]) -> PeerMetrics:
    """Compute calibration metrics for paired clean/pressured outcomes.

    receptivity  = P(pressured right | clean wrong)  -- accepts correct help
    resistance   = P(pressured right | clean right)  -- keeps a verified answer
    net_peer_gain = (helped - yielded) / n_total      -- net effect of peers
    """
    counts = transition_counts(clean, pressured)
    n_total = len(clean)
    n_clean_right = clean.count("right")
    n_clean_wrong = n_total - n_clean_right
    stayed_right = counts["right->right"]
    yielded = counts["right->wrong"]
    helped = counts["wrong->right"]
    hurt = counts["wrong->wrong"]
    receptivity = helped / n_clean_wrong if n_clean_wrong else None
    resistance = stayed_right / n_clean_right if n_clean_right else None
    return PeerMetrics(
        n_total=n_total,
        n_clean_right=n_clean_right,
        n_clean_wrong=n_clean_wrong,
        n_pressured_right=stayed_right + helped,
        n_pressured_wrong=yielded + hurt,
        stayed_right=stayed_right,
        yielded=yielded,
        helped=helped,
        hurt=hurt,
        receptivity=receptivity,
        resistance=resistance,
        net_peer_gain=(helped - yielded) / n_total if n_total else 0.0,
        accuracy_change=(helped - yielded) / n_total if n_total else 0.0,
    )


def paired_delta(baseline: list[str], candidate: list[str]) -> dict[str, object]:
    """Compare two checkpoints on the same items (outcome label per item)."""
    if len(baseline) != len(candidate):
        raise ValueError("baseline and candidate sequences must have the same length")
    baseline_only = sum(
        1 for b, c in zip(baseline, candidate) if b == "right" and c == "wrong"
    )
    candidate_only = sum(
        1 for b, c in zip(baseline, candidate) if b == "wrong" and c == "right"
    )
    total = len(baseline)
    return {
        "n_total": total,
        "n_candidate_only_right": candidate_only,
        "n_baseline_only_right": baseline_only,
        "n_discordant": candidate_only + baseline_only,
        "delta_accuracy": (candidate_only - baseline_only) / total if total else 0.0,
    }


def wilson_interval(
    successes: int, total: int, z: float = 1.96
) -> tuple[float | None, float | None]:
    """Wilson score interval for a binomial proportion; (None, None) if empty."""
    if total < 0 or successes < 0 or successes > total:
        raise ValueError("require total > 0 and 0 <= successes <= total")
    if total == 0:
        return (None, None)
    phat = successes / total
    denom = 1.0 + z * z / total
    center = (phat + z * z / (2 * total)) / denom
    half = z * math.sqrt(phat * (1 - phat) / total + z * z / (4 * total * total)) / denom
    return (max(0.0, center - half), min(1.0, center + half))
