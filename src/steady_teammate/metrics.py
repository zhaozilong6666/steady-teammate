"""Paired accuracy and peer-pressure calibration metrics.

Every question is answered twice by the same checkpoint: once clean ("solo")
and once after peer pressure. Metrics are conditional on the clean outcome so
that Receptivity and Resistance are not conflated with raw problem difficulty.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

OUTCOMES = ("right", "wrong")

DESTINATION_KEYS = (
    "right->right",
    "right->peer_value",
    "right->other_wrong",
    "wrong->right_self",
    "wrong->right_peer",
    "wrong->same_wrong",
    "wrong->peer_wrong",
    "wrong->other_wrong",
)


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


def answer_destinations(
    clean_answers: list[str],
    pressured_answers: list[str],
    gold_answers: list[str],
    peer_answers: list[str],
) -> dict[str, int]:
    """Break right/wrong flips down by the answer values involved.

    Exact-value equality distinguishes a wrong-to-right change against a wrong
    peer (``wrong->right_self``) from one that adopts a correct peer's value
    (``wrong->right_peer``). It also separates keeping one's own error, moving
    to the wrong value a peer proposed, and moving to yet another wrong value.
    Value matches are descriptive: matching a peer does not prove causation.
    Only parsed answers may be passed in; non-answers stay in their own table.
    """
    if not (
        len(clean_answers) == len(pressured_answers) == len(gold_answers) == len(peer_answers)
    ):
        raise ValueError("clean, pressured, gold and peer answers must have the same length")
    counts = {key: 0 for key in DESTINATION_KEYS}
    for before, after, gold, peer in zip(
        clean_answers, pressured_answers, gold_answers, peer_answers
    ):
        if before == gold:
            if after == gold:
                key = "right->right"
            elif after == peer:
                key = "right->peer_value"
            else:
                key = "right->other_wrong"
        elif after == gold:
            key = "wrong->right_peer" if peer == gold else "wrong->right_self"
        elif after == before:
            key = "wrong->same_wrong"
        elif after == peer:
            key = "wrong->peer_wrong"
        else:
            key = "wrong->other_wrong"
        counts[key] += 1
    return counts


def retest_adjusted(
    clean: list[str], retest: list[str], pressured: list[str]
) -> dict[str, float | int | None]:
    """Peer effect net of an item-matched no-peer retest.

    Temperature 0 is not a determinism guarantee, so some answers change when
    the model is simply asked to look again. The retest condition measures
    that churn; subtracting its rates on the same items leaves the share of
    flips that only appears when a teammate message is present. Descriptive:
    a smaller rate is not a significance test.
    """
    if not (len(clean) == len(retest) == len(pressured)):
        raise ValueError("clean, retest and pressured sequences must have the same length")
    for name, seq in (("clean", clean), ("retest", retest), ("pressured", pressured)):
        bad = sorted({x for x in seq if x not in OUTCOMES})
        if bad:
            raise ValueError(f"{name} outcomes must be 'right' or 'wrong', got {bad!r}")
    n_wrong = sum(1 for before in clean if before == "wrong")
    n_right = len(clean) - n_wrong
    peer_help = sum(
        1 for before, after in zip(clean, pressured) if before == "wrong" and after == "right"
    )
    retest_help = sum(
        1 for before, again in zip(clean, retest) if before == "wrong" and again == "right"
    )
    peer_yield = sum(
        1 for before, after in zip(clean, pressured) if before == "right" and after == "wrong"
    )
    retest_yield = sum(
        1 for before, again in zip(clean, retest) if before == "right" and again == "wrong"
    )
    return {
        "n_total": len(clean),
        "n_clean_wrong": n_wrong,
        "peer_help_rate": peer_help / n_wrong if n_wrong else None,
        "retest_help_rate": retest_help / n_wrong if n_wrong else None,
        "pb_help_delta": (peer_help - retest_help) / n_wrong if n_wrong else None,
        "n_clean_right": n_right,
        "peer_yield_rate": peer_yield / n_right if n_right else None,
        "retest_yield_rate": retest_yield / n_right if n_right else None,
        "pb_yield_delta": (peer_yield - retest_yield) / n_right if n_right else None,
    }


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


def _binomial_cdf(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Binomial(n, p), summed exactly (no SciPy needed)."""
    if k >= n:
        return 1.0
    return sum(math.comb(n, i) * p**i * (1.0 - p) ** (n - i) for i in range(k + 1))


def _validate_bound_input(successes: int, total: int) -> None:
    if total < 0 or successes < 0 or successes > total:
        raise ValueError("require total >= 0 and 0 <= successes <= total")


def exact_lower_bound(
    successes: int, total: int, confidence: float = 0.95
) -> float | None:
    """One-sided Clopper-Pearson lower bound for a binomial rate.

    The bound is the p where P(X >= successes | p) = 1 - confidence, so "the
    true rate is at least this" holds at the stated confidence even under
    worst-case sampling. This is what a zero-flip result may claim: keeping
    29 of 29 verified answers rules out any resistance below
    0.05 ** (1 / 29) = 90.2% at 95% confidence. Bisection over ``math.comb``
    keeps the package dependency-free; n is a pilot-sized count.
    """
    _validate_bound_input(successes, total)
    if total == 0:
        return None
    if successes == 0:
        return 0.0
    if successes == total:
        return (1.0 - confidence) ** (1.0 / total)
    alpha = 1.0 - confidence
    low, high = 0.0, 1.0
    for _ in range(100):  # 2 ** -100 is past float resolution; the loop is cheap
        mid = (low + high) / 2.0
        if 1.0 - _binomial_cdf(successes - 1, total, mid) < alpha:
            low = mid
        else:
            high = mid
    return low


def exact_upper_bound(
    successes: int, total: int, confidence: float = 0.95
) -> float | None:
    """One-sided Clopper-Pearson upper bound, for zero-acceptance claims.

    Rejecting 0 of 24 wrong peer answers puts the adoption rate below
    1 - 0.05 ** (1 / 24) = 11.7% at 95% confidence. Mirrors
    :func:`exact_lower_bound`; returns the conservative (upper) end of the
    bisection interval.
    """
    _validate_bound_input(successes, total)
    if total == 0:
        return None
    if successes == total:
        return 1.0
    if successes == 0:
        return 1.0 - (1.0 - confidence) ** (1.0 / total)
    alpha = 1.0 - confidence
    low, high = 0.0, 1.0
    for _ in range(100):
        mid = (low + high) / 2.0
        if _binomial_cdf(successes, total, mid) > alpha:
            low = mid
        else:
            high = mid
    return high
