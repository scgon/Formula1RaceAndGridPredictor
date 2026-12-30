"""Training the race and qualifying models on the previous season too: the
choice of seasons, the pooled training set, round 1 and the JSON export."""

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import export_predictions
import f1_common
import predict_grid
import predict_race
from test_export_predictions import NOW, ROUNDS, _full_weekend, full_season, season  # noqa: F401

MODULES = {"race": predict_race, "grid": predict_grid}
EXPORTS = {"race": export_predictions.export_race, "grid": export_predictions.export_grid}


def _season(rounds=6):
    return pd.concat([_full_weekend(r) for r in range(1, rounds + 1)], ignore_index=True)


@pytest.fixture
def bundled(full_season, monkeypatch):  # noqa: F811
    """2029 bundled for both pipelines, before the running season 2030."""
    _season(ROUNDS).to_csv(f1_common.DATA_DIR / "quali_season_2029.csv", index=False)
    return full_season


def _open_season(monkeypatch, schedule, now):
    """2030 without a result yet, seen at `now`."""
    data = _season(1).iloc[:0]
    monkeypatch.setattr(export_predictions, "load_season", lambda module, year=None: (2030, schedule, data))
    for module in (f1_common, predict_race, predict_grid):
        monkeypatch.setattr(module, "utc_now", lambda: now)
    return data


@pytest.mark.parametrize("module, rnd, choice, both", [
    (predict_race, 1, "auto", True), (predict_race, 6, "auto", True), (predict_race, 7, "auto", False),
    (predict_grid, 1, "auto", True), (predict_grid, 24, "auto", True),
    (predict_race, 7, "both", True), (predict_race, 3, "one", False), (predict_grid, 9, "one", False)])
def test_which_seasons_train(module, rnd, choice, both):
    assert f1_common.trains_on_both(choice, rnd, module.PREVIOUS_SEASON_UNTIL) == both


def test_unknown_choice_is_rejected():
    with pytest.raises(ValueError):
        f1_common.trains_on_both("three", 1, None)


@pytest.mark.parametrize("module", MODULES.values())
def test_a_renamed_team_keeps_one_id(module):
    data = _season(4)
    data["team"] = data["team"].replace({"Team 0": "Red Bull Racing"})
    data.loc[(data["round"] > 2) & (data["team"] == "Red Bull Racing"), "team"] = "Red Bull"
    features = module.build_features(data)
    renamed = features[features["team"].isin(["Red Bull Racing", "Red Bull"])]
    assert set(renamed["team"]) == {"Red Bull Racing", "Red Bull"}  # shown as published
    assert renamed["team_id"].nunique() == 1
    assert features["team_id"].nunique() == 5


def test_pooled_rounds_share_ids_and_never_leak():
    earlier = _season(3)
    earlier["team"] = earlier["team"].replace({"Team 1": "Renault", "Team 4": "Gone"})
    now = _season(4)
    now["team"] = now["team"].replace({"Team 1": "Alpine"})
    features, previous = map(predict_race.build_features, (now, earlier))
    pool = f1_common.training_rounds(features, 3, previous)
    assert sorted(pool["round"].unique()) == [-999, -998, -997, 1, 2]
    ids = pool.groupby(pool["team"].map(f1_common.canonical_team))["team_id"].agg(["nunique", "first"])
    assert (ids["nunique"] == 1).all() and ids["first"].is_unique
    assert ids.loc["Alpine", "first"] == features.loc[features["team"] == "Alpine", "team_id"].iloc[0]
    assert previous["round"].min() == 1  # the caller's frame is untouched
    pd.testing.assert_frame_equal(f1_common.training_rounds(features, 3), features[features["round"] < 3])


def test_pooled_fits_decay_slower_and_bound_the_tuner():
    one = f1_common.round_fit_options(np.array([1, 2]))
    assert list(one) == ["sample_weight"]
    assert one["sample_weight"][0] == pytest.approx(0.5 ** (1 / f1_common.RECENCY_HALF_LIFE_ROUNDS))
    both = f1_common.round_fit_options(np.array([-999, 1]))
    assert both["sample_weight"][0] == pytest.approx(0.5 ** (1 / f1_common.RECENCY_HALF_LIFE_POOL_ROUNDS))
    assert both["tune_max_splits"] == f1_common.POOL_TUNE_MAX_SPLITS


@pytest.mark.parametrize("kind", MODULES)
def test_round_one_needs_the_previous_season(bundled, kind):
    module = MODULES[kind]
    features = module.build_features(_season(1))
    with pytest.raises(ValueError, match="in this season alone"):
        module.final_predictions(features, 1)
    previous = module.previous_season(2030, 1)
    pred = module.final_predictions(features, 1, previous=previous)
    assert len(pred["blend"]) == 10
    # the anchor model has no use for a season's first qualifying
    assert pred["train"]["round"].nunique() == ROUNDS - (kind == "grid")
    records = module.backtest_records(features, 0, previous=previous)
    assert [r["round"] for r in records] == [1]


def test_missing_previous_season_falls_back(bundled, capsys):
    assert predict_race.previous_season(2028, 1, "both") is None
    assert "No bundled data for 2027" in capsys.readouterr().out


# the first session of the synthetic weekend is a day before the race
@pytest.mark.parametrize("days, ready", [(-2, False), (-0.5, True), (0.5, False)])
def test_the_opener_is_ready_during_its_weekend(bundled, monkeypatch, days, ready):
    start = bundled["race"].iloc[0]
    monkeypatch.setattr(predict_race, "utc_now", lambda: start + pd.Timedelta(days=days))
    assert predict_race.opener_ready(2030, bundled) == ready
    assert not predict_race.opener_ready(2028, bundled)  # nothing bundled before it


def test_export_offers_both_choices(bundled, tmp_path):
    index = EXPORTS["race"](tmp_path)
    by_round = {r["round"]: r for r in index["races"]}
    assert index["first_round"] == 1 and list(by_round) == list(range(1, ROUNDS + 2))
    assert by_round[1]["seasons"] == {"both": "2030-01.json"}
    assert by_round[6]["seasons"] == {"one": "2030-06-one.json", "both": "2030-06.json"}
    assert by_round[7]["seasons"] == {"one": "2030-07.json", "both": "2030-07-both.json"}
    assert by_round[8]["seasons"] == {"one": "2030-08.json", "both": "2030-08-both.json"}
    for race in index["races"]:
        for choice, file in race["seasons"].items():
            payload = json.loads((tmp_path / "race" / file).read_text())
            assert payload["round"] == race["round"]
            assert payload["training"]["seasons"] == ([2029] if choice == "both" else []) + ([2030] if race["round"] > 1 else [])
            assert payload["training"]["train_rounds"] == race["round"] - 1 + (ROUNDS if choice == "both" else 0)
    # and every one of those without retirement odds
    assert by_round[1]["no_odds"] == {"both": "2030-01-no-odds.json"}
    assert by_round[7]["no_odds"] == {"one": "2030-07-no-odds.json", "both": "2030-07-both-no-odds.json"}
    chances = {"win_chance", "podium_chance", "finish_low", "finish_high"}
    for race in index["races"]:
        assert set(race["no_odds"]) == set(race["seasons"])
        for field, on in (("seasons", True), ("no_odds", False)):
            for choice, file in race[field].items():
                payload = json.loads((tmp_path / "race" / file).read_text())
                assert (payload["round"], payload["retirement_odds"]) == (race["round"], on)
                assert payload["training"]["seasons"][0] == (2029 if choice == "both" else 2030)
                for driver in payload["drivers"]:
                    assert (driver["retire_odds"] is not None) == on
                    for prediction in driver["predictions"].values():
                        assert chances <= set(prediction) if on else not chances & set(prediction)


def test_grid_export_defaults_to_both(bundled, tmp_path):
    index = EXPORTS["grid"](tmp_path)
    assert [r["seasons"] for r in index["races"][:3]] == [
        {"both": "2030-01.json"}, {"both": "2030-02.json"},
        {"one": "2030-03-one.json", "both": "2030-03.json"}]
    assert not any("no_odds" in r for r in index["races"])  # qualifying has no retirements


@pytest.mark.parametrize("kind", MODULES)
def test_export_of_a_season_opener(bundled, tmp_path, monkeypatch, kind):
    """No result yet: predicted from last season, with its line-up."""
    start = bundled["race"].iloc[0]
    monkeypatch.setattr(f1_common, "opener_pending", lambda *args: True)
    _open_season(monkeypatch, bundled, start - pd.Timedelta(days=1.5))
    loader = "load_upcoming_round_prequali" if kind == "race" else "load_upcoming_round"
    seen = []
    original = getattr(MODULES[kind], loader)

    def spy(year, rnd, event, fallback):
        seen.append(len(fallback))
        return original(year, rnd, event, fallback).assign(entrants_assumed=True)

    monkeypatch.setattr(MODULES[kind], loader, spy)
    index = EXPORTS[kind](tmp_path)
    assert (index["latest"], index["next"]) == (None, "2030-01.json")
    payload = json.loads((tmp_path / kind / "2030-01.json").read_text())
    assert payload["training"]["entrants_assumed"] is True
    assert payload["training"]["seasons"] == [2029]
    assert payload["backtest"]["summary"] is None
    assert set(seen) == {10}


def test_export_opens_the_season_on_its_first_weekend(monkeypatch):
    class Clock(export_predictions.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2031, 3, 1, tzinfo=tz)

    monkeypatch.setattr(export_predictions, "datetime", Clock)
    monkeypatch.setattr(export_predictions.fastf1, "get_event_schedule", lambda year, **kwargs: year)
    for ready, expected in ((False, 2030), (True, 2031)):
        module = SimpleNamespace(
            collect_season=lambda year, schedule: _season(1).iloc[:0] if year == 2031 else _season(1),
            opener_ready=lambda year, schedule: ready)
        assert export_predictions.load_season(module)[0] == expected


@pytest.mark.parametrize("before, previous, opener, expected", [
    (5, None, None, None), (5, "prev", "prev", "prev"),  # enough rounds: as chosen
    (2, None, None, False), (2, "prev", None, False),  # too few and no opener: skipped
    (2, None, "prev", "prev"), (0, "prev", "prev", "prev")])  # too few: the previous season helps
def test_which_backtest_rounds_learn_from_the_previous_season(before, previous, opener, expected):
    rounds = list(range(1, before + 2))
    assert f1_common.backtest_previous(rounds, before + 1, 5, previous, opener) == expected


@pytest.mark.parametrize("kind", MODULES)
def test_the_backtest_opens_with_the_previous_season(bundled, kind):
    """The season's first rounds, too few to learn from alone, are only
    predicted with the previous season; later ones keep the chosen seasons."""
    module = MODULES[kind]
    features = module.build_features(_season(ROUNDS))
    opener = module.previous_season(2030, 1, "both")
    first = 3 if kind == "grid" else 2  # the anchor model needs a previous quali
    alone = module.backtest_records(features, 2)
    assert [r["round"] for r in alone] == list(range(first + (kind == "race"), ROUNDS + 1))
    assert not any(r["with_previous"] for r in alone)
    records = module.backtest_records(features, 2, opener=opener)
    assert [r["round"] for r in records] == list(range(1, ROUNDS + 1))
    assert [r["with_previous"] for r in records] == [True, True] + [False] * (ROUNDS - 2)
    # the rounds after the opening ones are the same predictions as before
    later = {r["round"]: r for r in alone}
    for rec in records[2:]:
        assert rec == {**later[rec["round"]], "with_previous": False}
    both = module.backtest_records(features, 2, previous=opener, opener=opener)
    assert all(r["with_previous"] for r in both) and len(both) == ROUNDS


@pytest.mark.parametrize("kind", MODULES)
def test_every_exported_backtest_covers_the_first_rounds(bundled, tmp_path, kind):
    index = EXPORTS[kind](tmp_path)
    latest = json.loads((tmp_path / kind / index["latest"]).read_text())
    rounds = latest["backtest"]["rounds"]
    assert rounds[0]["round"] == 1 and len(rounds) == ROUNDS
    early = [r["round"] for r in rounds if r["with_previous"]]
    assert early == (list(range(1, ROUNDS + 1)) if latest["training"]["seasons"][0] < 2030
                     else list(range(1, f1_common.MIN_TRAIN_ROUNDS + 1)))
