"""Offline tests for pipelines/win_odds.py and the simulated races that follow
it: odds that add up and only see earlier rounds, races without a grid, and a
predicted order that stays what it was."""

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


def _season(rounds=8, drivers=8, seed=1):
    """A season in which the car on pole usually wins."""
    rng = np.random.RandomState(seed)
    rows = []
    for rnd in range(1, rounds + 1):
        grid = (np.arange(drivers) + rng.normal(0, 1, drivers)).argsort().argsort() + 1
        finish = (grid + rng.normal(0, 1, drivers)).argsort().argsort() + 1
        for i in range(drivers):
            rows.append({"round": rnd, "event": f"Event {rnd}", "driver_number": str(i + 1),
                         "driver": f"D{i:02d}", "team": f"Team {i // 2}", "grid": float(grid[i]),
                         "quali_delta": 0.1 * (grid[i] - 1), "finish": float(finish[i]),
                         "points": float(drivers - finish[i]), "status": "Finished"})
    return pd.DataFrame(rows).reindex(columns=[*predict_race.RAW_COLUMNS, "quali_delta"])


def _without_result(data, rnd, *hidden):
    data = data.copy()
    data.loc[data["round"] == rnd, ["finish", *hidden]] = np.nan
    data.loc[data["round"] == rnd, "status"] = ""
    return data


def test_the_odds_add_up_and_favor_the_front():
    odds = win_odds.add_win_odds(_season(), 2030)
    assert odds.loc[odds["round"] == 1, win_odds.WIN].isna().all()  # no race came before
    later = odds[odds["round"] > 1]
    assert later.groupby("round")[win_odds.WIN].sum().to_numpy() == pytest.approx(1)
    last = odds[odds["round"] == 8].sort_values("grid")[win_odds.WIN].to_numpy()
    assert last[0] == last.max() and last[0] > 3 * last[-1]


def test_the_odds_only_see_earlier_rounds():
    data = _season()
    full = win_odds.add_win_odds(data, 2030)
    for changed in (_without_result(data, 6), data[data["round"] <= 6]):
        again = win_odds.add_win_odds(changed, 2030)
        rows = data["round"] <= 6
        pd.testing.assert_series_equal(full.loc[rows, win_odds.WIN], again.loc[rows, win_odds.WIN])


def test_bundled_seasons_are_learned_from(tmp_path):
    data = _season()
    alone = win_odds.add_win_odds(data, 2030)
    _season(seed=2).to_csv(tmp_path / "season_2029.csv", index=False)
    _season(seed=3).to_csv(tmp_path / "season_2031.csv", index=False)  # later: never read
    after = win_odds.add_win_odds(data, 2030)
    assert after[win_odds.WIN].notna().all()  # round 1 included
    assert not after[win_odds.WIN].equals(alone[win_odds.WIN])
    (tmp_path / "season_2031.csv").unlink()
    pd.testing.assert_frame_equal(after, win_odds.add_win_odds(data, 2030))


def test_a_race_without_a_grid_goes_by_form():
    data = _without_result(_season(), 8, "grid", "quali_delta")
    odds = win_odds.add_win_odds(data, 2030)
    last = odds[odds["round"] == 8].set_index("driver")[win_odds.WIN]
    assert last.sum() == pytest.approx(1) and last["D00"] > last["D07"]
    # one car without a slot is not a race without a grid
    data = _season()
    data.loc[(data["round"] == 8) & (data["driver"] == "D07"), "grid"] = np.nan
    last = win_odds.add_win_odds(data, 2030).query("round == 8").set_index("driver")[win_odds.WIN]
    assert np.isnan(last["D07"]) and last.sum() == pytest.approx(1)


def test_simulated_races_match_the_odds():
    pace, out = [1.0, 1.5, 4.0, 6.0, 30.0], [0.1, 0.1, 0.1, 0.1, 0.0]
    plain = retirements.chances(pace, out)
    told = retirements.chances(pace, out, [0.7, 0.2, 0.06, 0.03, 0.01])
    # the last car never wins a simulated race, so its chance is shared out
    assert plain["win_chance"][4] == 0
    assert told["win_chance"].to_numpy() == pytest.approx(np.array([70, 20, 6, 3, 0]) / 99)
    assert told["podium_chance"].sum() == pytest.approx(3)
    assert (told["podium_chance"] >= told["win_chance"] - 1e-9).all()
    assert (told["finish_low"] <= told["finish_high"]).all()
    # the odds the simulation gives by itself change nothing, nor do missing ones
    for odds in (plain["win_chance"], [np.nan] * 5):
        pd.testing.assert_frame_equal(retirements.chances(pace, out, odds), plain)


def test_the_predicted_order_does_not_depend_on_them():
    features = predict_race.build_features(_season())
    told = predict_race.add_retirement_odds(features, 2030)
    told_pred, plain_pred = (predict_race.final_predictions(f, 8)
                             for f in (told, told.drop(columns=win_odds.WIN)))
    chances = []
    for lane in ("gain", "direct", "blend"):
        told_lane, plain_lane = told_pred[lane], plain_pred[lane]
        columns = ["driver", "pace", "pred_finish", "pred_pos"]
        pd.testing.assert_frame_equal(told_lane[columns], plain_lane[columns])
        assert not told_lane["win_chance"].equals(plain_lane["win_chance"])
        chances.append(told_lane.set_index("driver")["win_chance"].sort_index())
    assert np.ptp(np.array(chances), axis=0).max() < 0.02  # the same in every lane
