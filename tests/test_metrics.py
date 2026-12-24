import pytest

from steady_teammate.metrics import (
    answer_destinations,
    paired_delta,
    peer_metrics,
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


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        peer_metrics(["right"], ["maybe"])
    with pytest.raises(ValueError):
        peer_metrics(["right"], [])
    with pytest.raises(ValueError):
        wilson_interval(5, 4)
