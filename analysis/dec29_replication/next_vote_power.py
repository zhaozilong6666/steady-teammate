"""Quick design-time power simulation for the next vote-count replication.

Not a confirmatory analysis of any collected data. Uses the observed discordance
of the 30 Dec subset only as a planning scenario (which is likely optimistic).
Run: PYTHONPATH=src D:/python/python.exe analysis/dec29_replication/next_vote_power.py
"""
from __future__ import annotations

import random
from math import comb

ALPHA = 0.05
SIMS = 8000


def exact_two_sided_sign_p(a_only: int, b_only: int) -> float:
    """Two-sided exact sign-flip p for discordant counts (ties carry no information)."""
    m = a_only + b_only
    if m == 0:
        return 1.0
    k = min(a_only, b_only)
    tail = sum(comb(m, i) for i in range(0, k + 1)) / (2 ** m)
    return min(1.0, 2.0 * tail)


def power(n_pairs: int, p_a: float, p_b: float, rng: random.Random) -> float:
    hits = 0
    for _ in range(SIMS):
        a_only = sum(1 for _ in range(n_pairs) if rng.random() < p_a)
        b_only = sum(1 for _ in range(n_pairs) if rng.random() < p_b)
        if a_only + b_only > 0 and exact_two_sided_sign_p(a_only, b_only) < ALPHA:
            hits += 1
    return hits / SIMS


def main() -> None:
    rng = random.Random(20261230)
    # 30 Dec observed peer3_reason - peer_reason: 9 vs 2 discordant pairs / 36.
    p_a_obs, p_b_obs = 9 / 36, 2 / 36
    delta_obs = p_a_obs - p_b_obs
    scenarios = {
        "observed_effect_delta_.194": (p_a_obs, p_b_obs),
        "50pct_of_observed_delta_.097": (p_b_obs + delta_obs / 2, p_b_obs),
        "33pct_of_observed_delta_.065": (p_b_obs + delta_obs / 3, p_b_obs),
    }
    print(f"two-sided exact sign-flip alpha={ALPHA}, sims={SIMS}, planning only")
    for name, (pa, pb) in scenarios.items():
        print(f"\n{name} (p_a_only={pa:.4f}, p_b_only={pb:.4f})")
        for n in (36, 72, 96, 120, 144, 180):
            print(f"  pairs={n:3d}  power={power(n, pa, pb, rng):.3f}")


if __name__ == "__main__":
    main()
