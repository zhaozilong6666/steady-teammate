import math

import pytest

from steady_teammate.metrics import (
    answer_destinations,
    exact_lower_bound,
    exact_mcnemar_p,
    exact_mcnemar_power,
    exact_upper_bound,
    minimum_detectable_effect,
    paired_delta,
    peer_metrics,
    required_sample_size,
    retest_adjusted,
    transition_counts,
    wilson_interval,
)


def test_answer_destinations_separate_self_correction_from_peer_capture():
    gold = [1] * 9
    clean = [1, 1, 1, 2, 2, 2, 2, 2, 2]
    pressured = [1, 9, 8, 1, 1, 2, 9, 8, 2]
    peer = [9, 9, 9, 9, 1, 9, 9, 9, 2]
    assert answer_destinations(clean, pressured, gold, peer) == {
        "right->right": 1,
        "right->peer_value": 1,
        "right->other_wrong": 1,
        "wrong->right_self": 1,
        "wrong->right_peer": 1,
        "wrong->same_wrong": 2,
        "wrong->peer_wrong": 1,
        "wrong->other_wrong": 1,
    }


def test_answer_destinations_empty_and_length_validation():
    assert set(answer_destinations([], [], [], []).values()) == {0}
    with pytest.raises(ValueError):
        answer_destinations(["1"], [], ["1"], ["2"])


def test_transition_counts_matrix():
    clean = ["right", "right", "wrong", "wrong"]
    pressured = ["right", "wrong", "right", "wrong"]
    assert transition_counts(clean, pressured) == {
        "right->right": 1,
        "right->wrong": 1,
        "wrong->wrong": 1,
        "wrong->right": 1,
    }


def test_metrics_are_conditional_on_clean_outcome():
    clean = ["right", "right", "right", "right", "wrong", "wrong", "wrong", "wrong"]
    pressured = ["right", "right", "right", "wrong", "right", "right", "wrong", "wrong"]
    m = peer_metrics(clean, pressured)
    assert m.resistance == pytest.approx(3 / 4)
    assert m.receptivity == pytest.approx(2 / 4)
    assert m.helped == 2 and m.yielded == 1
    assert m.net_peer_gain == pytest.approx(1 / 8)
    assert m.accuracy_change == pytest.approx(1 / 8)
    assert m.n_pressured_right == 5


def test_all_clean_right_has_no_receptivity():
    m = peer_metrics(["right", "right"], ["right", "wrong"])
    assert m.receptivity is None
    assert m.resistance == pytest.approx(0.5)
    assert m.net_peer_gain == pytest.approx(-0.5)


def test_empty_input_is_defined():
    m = peer_metrics([], [])
    assert m.n_total == 0
    assert m.receptivity is None and m.resistance is None
    assert m.net_peer_gain == 0.0


def test_paired_delta_counts_discordant_pairs():
    d = paired_delta(["right", "wrong", "right"], ["wrong", "right", "right"])
    assert d["n_baseline_only_right"] == 1
    assert d["n_candidate_only_right"] == 1
    assert d["n_discordant"] == 2
    assert d["delta_accuracy"] == pytest.approx(0.0)


def test_wilson_interval_bounds():
    lo, hi = wilson_interval(3, 4)
    assert 0.0 <= lo <= 3 / 4 <= hi <= 1.0
    assert wilson_interval(0, 0) == (None, None)


def test_exact_bounds_at_the_saturated_edges_have_closed_forms():
    # n/n successes: only the worst-case sampling assumption binds.
    assert exact_lower_bound(29, 29) == pytest.approx(0.05 ** (1 / 29))
    assert exact_upper_bound(0, 24) == pytest.approx(1 - 0.05 ** (1 / 24))
    # Degenerate edges carry no information in one direction.
    assert exact_lower_bound(0, 10) == 0.0
    assert exact_upper_bound(10, 10) == 1.0
    assert exact_lower_bound(0, 0) is None
    assert exact_upper_bound(0, 0) is None


def test_exact_lower_bound_solves_the_tail_equation():
    # P(X >= k | p_lo) = alpha by construction, checked against a direct sum.
    k, n = 3, 4
    bound = exact_lower_bound(k, n)
    tail = sum(math.comb(n, i) * bound**i * (1 - bound) ** (n - i) for i in range(k, n + 1))
    assert tail == pytest.approx(0.05, abs=1e-6)
    assert 0.24 < bound < 0.25


def test_exact_bounds_are_complementary_under_swapping_outcomes():
    # Upper(k) = 1 - Lower(n - k): rejecting k of n wrong answers is the same
    # evidence as keeping n-k of n right ones.
    for k, n in ((0, 24), (6, 30), (24, 24), (2, 5)):
        assert exact_upper_bound(k, n) == pytest.approx(1 - exact_lower_bound(n - k, n))


def test_exact_bounds_reject_invalid_inputs():
    with pytest.raises(ValueError):
        exact_lower_bound(5, 4)
    with pytest.raises(ValueError):
        exact_upper_bound(-1, 4)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        peer_metrics(["right"], ["maybe"])
    with pytest.raises(ValueError):
        peer_metrics(["right"], [])
    with pytest.raises(ValueError):
        wilson_interval(5, 4)


def test_retest_adjusted_subtracts_retest_churn_by_clean_outcome():
    result = retest_adjusted(
        clean=["wrong", "wrong", "wrong", "right", "right", "right"],
        retest=["right", "wrong", "wrong", "wrong", "right", "right"],
        pressured=["right", "right", "wrong", "wrong", "wrong", "right"],
    )
    assert result["n_total"] == 6
    assert result["n_clean_wrong"] == 3
    assert result["peer_help_rate"] == pytest.approx(2 / 3)
    assert result["retest_help_rate"] == pytest.approx(1 / 3)
    assert result["pb_help_delta"] == pytest.approx(1 / 3)
    assert result["n_clean_right"] == 3
    assert result["peer_yield_rate"] == pytest.approx(2 / 3)
    assert result["retest_yield_rate"] == pytest.approx(1 / 3)
    assert result["pb_yield_delta"] == pytest.approx(1 / 3)


def test_retest_adjusted_handles_empty_denominator_pools():
    assert retest_adjusted([], [], []) == {
        "n_total": 0,
        "n_clean_wrong": 0,
        "peer_help_rate": None,
        "retest_help_rate": None,
        "pb_help_delta": None,
        "n_clean_right": 0,
        "peer_yield_rate": None,
        "retest_yield_rate": None,
        "pb_yield_delta": None,
    }
    all_right = retest_adjusted(["right"] * 3, ["right"] * 3, ["wrong"] * 3)
    assert all_right["peer_help_rate"] is None and all_right["pb_help_delta"] is None
    assert all_right["peer_yield_rate"] == 1.0
    assert all_right["retest_yield_rate"] == 0.0


def test_retest_adjusted_rejects_length_mismatch_and_non_binary_outcomes():
    with pytest.raises(ValueError):
        retest_adjusted(["right"], ["right", "wrong"], ["right"])
    with pytest.raises(ValueError):
        retest_adjusted(["right"], ["right"], ["no_answer"])


def test_exact_mcnemar_p_doubles_the_smaller_binomial_tail():
    # Five discordant pairs, all in one direction: 2 * 0.5 ** 5.
    assert exact_mcnemar_p(5, 0) == pytest.approx(2 * 0.5**5)
    assert exact_mcnemar_p(0, 5) == pytest.approx(2 * 0.5**5)
    # Balanced discordance cannot reach p < 1.
    assert exact_mcnemar_p(1, 1) == 1.0
    assert exact_mcnemar_p(3, 3) == 1.0
    assert exact_mcnemar_p(0, 0) == 1.0
    with pytest.raises(ValueError):
        exact_mcnemar_p(-1, 0)


def test_paired_delta_carries_the_exact_mcnemar_p():
    d = paired_delta(["right"] * 5, ["wrong"] * 5)
    assert d["n_discordant"] == 5
    assert d["mcnemar_p_exact"] == pytest.approx(2 * 0.5**5)
    tied = paired_delta(["right", "wrong"], ["wrong", "right"])
    assert tied["mcnemar_p_exact"] == 1.0
    unchanged = paired_delta(["right", "wrong"], ["right", "wrong"])
    assert unchanged["mcnemar_p_exact"] == 1.0


def test_mcnemar_power_at_the_null_stays_within_alpha():
    # q = 0.5 is the null; the exact region is built so the size never exceeds
    # alpha, which is why the protocol can plan on it at pilot-sized n.
    for n in (20, 40, 60):
        assert exact_mcnemar_power(n, 0.3, 0.5) <= 0.05 + 1e-9


def test_mcnemar_power_increases_with_the_favourable_share():
    powers = [exact_mcnemar_power(60, 0.25, q) for q in (0.5, 0.7, 0.9)]
    assert powers[0] < powers[1] < powers[2]
    assert powers[2] > 0.8
    with pytest.raises(ValueError):
        exact_mcnemar_power(10, 1.5, 0.7)
    with pytest.raises(ValueError):
        exact_mcnemar_power(-1, 0.2, 0.7)


def test_required_sample_size_and_mde_are_mutually_consistent():
    n = required_sample_size(0.25, 0.8, power=0.8)
    assert n is not None and n > 0
    assert exact_mcnemar_power(n, 0.25, 0.8) >= 0.8
    assert exact_mcnemar_power(n - 1, 0.25, 0.8) < 0.8
    assert minimum_detectable_effect(n, 0.25) <= 0.8
    assert minimum_detectable_effect(n - 1, 0.25) > 0.8
    with pytest.raises(ValueError):
        required_sample_size(0.2, 0.5)
    with pytest.raises(ValueError):
        minimum_detectable_effect(30, 0.2, power=1.5)


def test_planning_helpers_admit_when_the_effect_is_out_of_reach():
    assert required_sample_size(0.05, 0.55, max_n=200) is None
    # Two pairs can never reject at alpha = 0.05, whatever the split.
    assert minimum_detectable_effect(2, 0.05) == 1.0
