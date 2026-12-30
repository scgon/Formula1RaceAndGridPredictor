"""Offline unit tests for pipelines/milestone_odds.py: the fit, the chances it
turns into and the form it reads."""

from itertools import permutations

import numpy as np
import pandas as pd
import pytest

import f1_common
import milestone_odds as odds
import predict_extras


def test_decayed_mean_sees_earlier_rounds_only():
    data = pd.DataFrame({"time": [0, 0, 1, 1, 2, 3], "driver": list("ABABAA"),
                         "score": [4.0, 1.0, np.nan, 3.0, 2.0, 9.0]})
    mean = odds.decayed_mean(data, "score", "driver", 1.0)
    # A at 2: only the 4 of round 0; at 3 the 2 of round 2 weighs four times that
    assert mean[[2, 3, 4]].tolist() == [4.0, 1.0, 4.0] and np.isnan(mean[:2]).all()
    assert mean[5] == pytest.approx((4 * 0.25 + 2) / 1.25)


def test_centred_counts_the_unknown_as_average():
    x = np.array([[1.0, np.nan], [3.0, np.nan], [np.nan, np.nan]])
    assert odds.centred(x).tolist() == [[-1.0, 0.0], [1.0, 0.0], [0.0, 0.0]]


def _contests(rng, beta, n=400, cars=8):
    x = rng.standard_normal((n, cars, len(beta)))
    share = odds.softmax(x @ beta, np.ones((n, cars), bool))[0]
    return x, np.array([rng.choice(cars, p=p) for p in share]), np.ones((n, cars), bool)


def test_fit_finds_the_weights_that_made_the_winners(monkeypatch):
    monkeypatch.setattr(odds, "RIDGE", 1e-3)
    beta = np.array([1.5, -0.7, 0.0])
    x, first, runs = _contests(np.random.default_rng(1), beta)
    assert odds.fit_weights(x, first, runs, np.ones(len(x))) == pytest.approx(beta, abs=0.25)


def test_fit_settles_when_a_plain_newton_step_overshoots():
    """An input only the odd winner has: the likelihood must never get worse
    than leaving every weight at zero."""
    rng = np.random.default_rng(3)
    x = np.zeros((60, 20, 2))
    x[:, 0, 0] = 25.0
    x[::7, 5, 1] = 40.0
    first = np.where(rng.random(60) < 0.8, 0, 5)
    runs, weight = np.ones((60, 20), bool), np.ones(60)

    def loss(beta):
        total = odds.softmax(x @ beta, runs)[1]
        return (total - x[np.arange(60), first] @ beta).sum() + odds.RIDGE * beta @ beta / 2

    beta = odds.fit_weights(x, first, runs, weight)
    assert loss(beta) < loss(np.zeros(2))
    for step in 1e-3 * np.vstack([np.eye(2), -np.eye(2)]):
        assert loss(beta) <= loss(beta + step) + 1e-9


def test_top_three_adds_up_every_order_of_the_podium():
    p = np.array([0.5, 0.2, 0.15, 0.1, 0.05])
    exact = np.zeros(5)
    for a, b, c in permutations(range(5), 3):
        exact[[a, b, c]] += p[a] * p[b] / (1 - p[a]) * p[c] / (1 - p[a] - p[b])
    assert odds.top_three(p) == pytest.approx(exact)
    assert exact.sum() == pytest.approx(3)
    assert odds.top_three(np.array([0.6, 0.3, 0.1])).tolist() == [1, 1, 1]
    sure = odds.top_three(np.array([1 - 1e-15, 5e-16, 3e-16, 2e-16]))
    assert np.isfinite(sure).all() and sure.max() <= 1


@pytest.fixture(scope="module")
def season():
    data = pd.read_csv(f1_common.BASE_DIR / "data" / "extras_season_2025.csv", dtype={"driver_number": str})
    features = predict_extras.build_features(data)
    return (predict_extras.add_championship_columns(features, 2025, 24, True),
            predict_extras.past_seasons(2025))


@pytest.mark.parametrize("milestone", sorted(predict_extras.TARGETS))
def test_chances_add_up_to_the_places_there_are(season, milestone):
    features, history = season
    pred = predict_extras.final_predictions(features, 13, milestone, history)  # a sprint weekend
    chances = pred["table"]["probability"]
    assert chances.sum() == pytest.approx(3 if milestone == "podium" else 1)
    assert chances.between(0, 1).all() and chances.is_monotonic_decreasing
    importance = pred["model"].importance()
    assert set(importance["feature"]) == set(predict_extras.TARGETS[milestone]["features"])
    assert np.isfinite(importance[["importance", "std"]].to_numpy()).all()


def _pole_chances(features, history, inputs=None):
    options = {"depth": 3} if inputs else predict_extras.TARGETS["pole"]["options"]
    model = odds.PlaceOdds(features, "pole", history, inputs or odds.POLE_INPUTS, **options)
    rows = predict_extras.target_rows(features, 12, "pole")
    return predict_extras.predict_round(model, rows)[0].set_index("driver")["probability"].sort_index()


def test_the_pole_does_without_final_practice_where_there_was_none(season, monkeypatch):
    """Before FP3, and on a sprint weekend, the other inputs count as if the
    model had never heard of it."""
    features, history = season
    friday = features.copy()
    friday.loc[friday["round"] == 12, "fp3_best_delta"] = np.nan
    before = _pole_chances(friday, history)
    after = _pole_chances(features, history)
    assert (after - before).abs().max() > 0.01
    # the same model without the input at all
    everything = odds.sessions
    monkeypatch.setattr(odds, "sessions", lambda *args: everything(*args).drop(columns="fp3_best_delta"))
    never = _pole_chances(friday, history, odds.QUALI_INPUTS)
    assert before.to_numpy() == pytest.approx(never.to_numpy(), abs=1e-9)


def test_a_fast_final_practice_raises_the_pole_chance(season):
    features, history = season
    slow, fast = features.copy(), features.copy()
    driver = (features["round"] == 12) & (features["driver"] == "RUS")
    slow.loc[driver, "fp3_best_delta"], fast.loc[driver, "fp3_best_delta"] = 0.8, 0.0
    assert _pole_chances(fast, history)["RUS"] > _pole_chances(slow, history)["RUS"]


def test_the_front_row_matters_most_to_the_winner(season):
    pred = predict_extras.final_predictions(season[0], 13, "winner", season[1])
    assert pred["model"].importance()["importance"].min() > -0.05
    assert pred["table"]["grid"].head(3).max() <= 6
    assert pred["train_rounds"] == 149 + 12  # 2018-2024 and this season's


def test_a_title_out_of_reach_is_certain(season):
    features = season[0].copy()
    last = features["round"] == 24
    features.loc[last, "champ_points_before"] = np.arange(last.sum()) * 40.0
    pred = predict_extras.final_predictions(features, 24, "champion", season[1])
    assert pred["table"]["probability"].iloc[0] == 1
    assert pred["table"]["champ_points_before"].iloc[0] == 40.0 * (last.sum() - 1)
