"""Offline tests for pipelines/retirements.py and its use in the race pipeline:
who counts as retired, odds that never see their own round, the exact average
finish against simulated races, and predictions that are untouched with the
odds off."""

import numpy as np
import pandas as pd
import pytest

import f1_common
import predict_race
import retirements
import win_odds


@pytest.fixture(autouse=True)
def _no_bundled_seasons(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)


def _season(rounds=6, drivers=10, broken="Team 4", seed=3):
    """A season in which one team's cars retire every other race."""
    rng = np.random.RandomState(seed)
    rows = []
    for rnd in range(1, rounds + 1):
        out = [f"Team {i // 2}" == broken and (rnd + i) % 2 == 0 for i in range(drivers)]
        pace = np.arange(drivers) + rng.normal(0, 1.5, drivers) + 100 * np.array(out)
        for i, finish in enumerate(pace.argsort().argsort() + 1):
            rows.append({"round": rnd, "event": f"Event {rnd}", "driver_number": str(i + 1),
                         "driver": f"D{i:02d}", "team": f"Team {i // 2}", "grid": float(i + 1),
                         "quali_delta": 0.1 * i, "finish": float(finish),
                         "points": float(max(0, 11 - finish)),
                         "status": "Retired" if out[i] else "Finished"})
    return pd.DataFrame(rows).reindex(columns=[*predict_race.RAW_COLUMNS, "quali_delta"])


def test_who_retired():
    status = pd.Series(["Finished", "Lapped", "+2 Laps", "+1 Lap", "Disqualified", "", None,
                        "Retired", "Did not start", "Withdrew", "Collision", "Engine"])
    assert list(retirements.retired(status)) == [False] * 7 + [True] * 5
    frame = pd.DataFrame({"status": status})
    assert list(retirements.learnable(frame)["status"])[:4] == ["Finished", "Lapped", "+2 Laps", "+1 Lap"]
    assert "Disqualified" not in set(retirements.learnable(frame)["status"])


@pytest.mark.parametrize("fit", [True, False])  # the logistic model, and the plain rates
def test_odds_only_know_the_rounds_before(monkeypatch, fit):
    monkeypatch.setattr(retirements, "MIN_FIT_ENTRIES", 20 if fit else 10_000)
    features = predict_race.build_features(_season())
    odds = predict_race.add_retirement_odds(features, 2030)
    assert odds.drop(columns=[retirements.ODDS, win_odds.WIN]).equals(features)
    assert odds[retirements.ODDS].between(0.001, 0.999).all()
    changed = features.copy()
    late = changed["round"] >= 5
    changed.loc[late, "status"] = np.where(changed.loc[late, "status"] == "Retired", "Finished", "Retired")
    again = predict_race.add_retirement_odds(changed, 2030)
    early = odds["round"] <= 5  # round 5 itself is predicted before it runs
    pd.testing.assert_series_equal(odds.loc[early, retirements.ODDS], again.loc[early, retirements.ODDS])
    assert not odds.loc[~early, retirements.ODDS].equals(again.loc[~early, retirements.ODDS])


def test_odds_are_higher_for_a_team_that_keeps_breaking_down():
    odds = predict_race.add_retirement_odds(predict_race.build_features(_season(12)), 2030)
    last = odds[odds["round"] == 12].groupby("team")[retirements.ODDS].mean()
    assert last.idxmax() == "Team 4" and last["Team 4"] > 1.3 * last["Team 0"]


def test_odds_use_the_seasons_before(tmp_path):
    features = predict_race.build_features(_season(2, broken="nobody"))
    alone = predict_race.add_retirement_odds(features, 2030)[retirements.ODDS]
    _season(12, broken="Team 0").to_csv(tmp_path / "season_2029.csv", index=False)
    after = predict_race.add_retirement_odds(features, 2030)
    assert after[retirements.ODDS].notna().all()
    first = after[after["round"] == 1].groupby("team")[retirements.ODDS].mean()
    assert first.idxmax() == "Team 0"
    assert alone[features["round"] == 1].nunique() == 1  # nothing to tell them apart


def test_a_race_that_has_not_run_gets_odds_too():
    data = _season()
    upcoming = data["round"] == 6
    data.loc[upcoming, ["finish", "status"]] = [np.nan, ""]
    for hide in ([], ["grid", "quali_delta"]):  # after and before qualifying
        data.loc[upcoming, hide] = np.nan
        odds = predict_race.add_retirement_odds(predict_race.build_features(data), 2030)
        assert odds.loc[odds["round"] == 6, retirements.ODDS].between(0.001, 0.999).all()


def test_the_average_finish_matches_simulated_races():
    projected = np.array([1.5, 2.0, 5.0, 5.2, 9.0, 12.0])
    odds = np.array([0.1, 0.6, 0.05, 0.3, 0.0, 0.2])
    expected = retirements.expected_finish(projected, odds)
    assert expected.sum() == pytest.approx(21)  # the places 1 to 6 are shared out
    rng = np.random.default_rng(0)
    draws = 100_000
    result = projected + retirements.NOISE * rng.standard_normal((draws, 6))
    result = np.where(rng.random((draws, 6)) < odds, 1000 + rng.random((draws, 6)), result)
    assert expected == pytest.approx((result.argsort(1).argsort(1) + 1).mean(axis=0), abs=0.03)
    # with nobody retiring the projections decide the order alone
    assert list(retirements.expected_finish(projected, np.zeros(6)).argsort()) == list(range(6))


def test_chances():
    chances = retirements.chances([1.0, 4.0, 8.0, 12.0, 16.0], [0.5, 0.0, 0.0, 0.0, 0.0])
    assert chances["win_chance"].sum() == pytest.approx(1)
    assert chances["podium_chance"].sum() == pytest.approx(3)
    assert 0.35 < chances["win_chance"][0] < 0.5  # it wins only when it lasts
    assert (chances["finish_low"] <= chances["finish_high"]).all()
    assert (chances["finish_low"][0], chances["finish_high"][0]) == (1, 5)
    pd.testing.assert_frame_equal(chances, retirements.chances(
        [1.0, 4.0, 8.0, 12.0, 16.0], [0.5, 0.0, 0.0, 0.0, 0.0]))


def test_predictions_with_and_without_the_odds():
    plain = predict_race.build_features(_season())
    aware = predict_race.add_retirement_odds(plain, 2030)
    off, on = (predict_race.final_predictions(f, 6) for f in (plain, aware))
    assert len(off["train"]) == 50 and not retirements.retired(on["train"]["status"]).any()
    assert len(on["train"]) == (plain[plain["round"] < 6]["status"] == "Finished").sum()
    for lane in ("gain", "direct", "blend"):
        assert "win_chance" not in off[lane] and "pace" not in off[lane]
        frame = on[lane]
        assert sorted(frame["pred_pos"]) == list(range(1, 11))
        assert frame["pred_finish"].sum() == pytest.approx(55)
        assert frame["win_chance"].sum() == pytest.approx(1)
    # the blend averages the projections, then allows for retirements once
    lanes = [on[lane].set_index("driver")["pace"] for lane in ("gain", "direct")]
    blend = on["blend"].set_index("driver")
    assert blend["pace"].to_dict() == pytest.approx(((lanes[0] + lanes[1]) / 2).to_dict())
    records = [predict_race.backtest_records(f, 3) for f in (plain, aware)]
    assert [set(r) for r in records[0]] == [set(r) for r in records[1]]


def test_before_qualifying_the_direct_model_predicts_alone():
    data = _season()
    data.loc[data["round"] == 6, ["grid", "quali_delta", "finish"]] = np.nan
    data.loc[data["round"] == 6, "status"] = ""
    features = predict_race.add_retirement_odds(predict_race.build_features(data), 2030)
    pred = predict_race.final_predictions(features, 6, models="direct")
    assert set(pred) >= {"direct"} and "blend" not in pred
    assert pred["direct"]["podium_chance"].sum() == pytest.approx(3)


def test_the_report_prints_the_chances(capsys):
    features = predict_race.build_features(_season())
    for frame, shown in ((features, False), (predict_race.add_retirement_odds(features, 2030), True)):
        predict_race.final_report(frame, 2030, 6, "Event 6", "post")
        assert ("Chances over 10,000 simulated races (blend model)" in capsys.readouterr().out) == shown
