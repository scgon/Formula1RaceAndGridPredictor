"""Offline unit tests for pipelines/predict_extras.py: the TARGETS specs,
retirement classification, candidate/baseline/actual selection, sprint
weekend detection, the championship standings/pool machinery and an
end-to-end classifier train+score on synthetic data."""

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier

import f1_common
import predict_extras


EXPECTED_MILESTONES = {"pole", "winner", "podium", "first_dnf", "fastest_lap",
                       "sprint_pole", "sprint_win", "champion"}


def test_targets_cover_the_eight_milestones():
    assert set(predict_extras.TARGETS) == EXPECTED_MILESTONES
    required_spec = {"label", "column", "rows_column", "train_columns",
                     "features", "baseline_sort", "baseline_note"}
    for name, spec in predict_extras.TARGETS.items():
        assert required_spec <= set(spec), name
        assert spec["features"], name
        assert isinstance(spec["train_columns"], tuple), name
        assert len({col for col, _ in spec["baseline_sort"]}) == len(spec["baseline_sort"])
        for col, ascending in spec["baseline_sort"]:
            assert isinstance(col, str) and isinstance(ascending, bool), name


def test_prequali_capable_milestones():
    prequali = {name for name, spec in predict_extras.TARGETS.items()
                if spec.get("prequali")}
    pre_scored = {name for name, spec in predict_extras.TARGETS.items()
                  if spec.get("pre_scored")}
    # decided before the race: pole on any weekend, both sprint milestones on
    # sprint weekends (their sessions run before GP qualifying). The
    # champion model also predicts before quali (the standings exist by
    # then), but its call is only scored once the season completes —
    # prequali-capable, not pre-scored.
    assert prequali == {"pole", "sprint_pole", "sprint_win", "champion"}
    assert pre_scored == {"pole", "sprint_pole", "sprint_win"}


def test_champion_is_the_only_season_history_target():
    cross_season = {name for name, spec in predict_extras.TARGETS.items()
                    if spec.get("season_history")}
    assert cross_season == {"champion"}


@pytest.mark.parametrize("status,expected", [
    ("Finished", True), ("Lapped", True), ("Disqualified", True),
    ("+1 Lap", True), ("+3 Laps", True),
    ("Retired", False), ("Did not start", False), ("Damage", False),
    ("nan", False),
])
def test_finished_like(status, expected):
    assert predict_extras._finished_like(status) is expected


def test_usable_features_drops_all_nan_columns():
    names = ["a", "b", "team_id"]
    frame = pd.DataFrame({"a": [1.0, np.nan, 2.0], "b": [np.nan] * 3,
                          "team_id": [0.0, 1.0, 0.0]})
    assert predict_extras.usable_features(frame, names) == ["a", "team_id"]


def test_make_classifier_profiles():
    names = ["a", "b", "team_id"]
    model = predict_extras.make_classifier(names)
    assert isinstance(model, HistGradientBoostingClassifier)
    assert model.random_state == 42
    assert model.categorical_features == [names.index("team_id")]
    assert model.min_samples_leaf == 10  # positives are ~1/20 of the rows
    with pytest.raises(ValueError):
        predict_extras.make_classifier(names, profile="turbo")


def test_baseline_picks_sort_by_the_milestone_spec():
    rows = pd.DataFrame({
        "driver": ["Alpha", "Bravo", "Charlie", "Delta"],
        "quali_form_season": [3.2, 2.1, np.nan, 4.0],
        "driver_number": ["1", "4", "16", "12"],
    })
    # pole: best season quali form wins, NaN sorts last
    assert predict_extras.baseline_picks(rows, "pole") == ["Bravo"]


def test_baseline_picks_grid_p1_for_the_winner_and_qualifying_for_the_podium():
    # Alpha was fastest in qualifying and starts last after a penalty
    rows = pd.DataFrame({
        "driver": ["Alpha", "Bravo", "Charlie", "Delta", "Echo"],
        "quali_pos": [1.0, 2.0, 4.0, 3.0, np.nan],
        "grid": [5.0, 1.0, 3.0, 2.0, 4.0],
        "driver_number": ["1", "4", "16", "12", "20"],
    })
    assert predict_extras.baseline_picks(rows, "winner") == ["Bravo"]
    assert predict_extras.baseline_picks(rows, "podium") == ["Alpha", "Bravo", "Delta"]


def test_only_the_podium_has_three_picks():
    assert {name: predict_extras.pick_count(name) for name in predict_extras.TARGETS} == {
        name: 3 if name == "podium" else 1 for name in EXPECTED_MILESTONES}


def test_share_right():
    podium = {"A", "B", "C"}
    assert predict_extras.share_right(["C", "A", "B"], podium) == 1  # any order
    assert predict_extras.share_right(["A", "D", "B"], podium) == pytest.approx(2 / 3)
    assert predict_extras.share_right(["D", "E", "F"], podium) == 0
    assert predict_extras.share_right(["A"], {"A"}) == 1
    assert np.isnan(predict_extras.share_right(["A"], set()))  # not decided yet


def _podium_run(monkeypatch, milestone):
    """One scored and one upcoming round with fixed chances: the model likes
    A, B, C, D in that order, qualifying went D, A, B, C, and A, C and D
    finished on the podium with D the winner."""
    order = ["A", "B", "C", "D"]
    chances = [0.9, 0.6, 0.3, 0.2]
    rows = [{"round": r, "event": f"Race {r}", "driver_number": str(i), "driver": d, "team": "T",
             "grid": 1.0 + i, "quali_pos": 1.0 + "DABC".index(d), "dnf": 0,
             "finish": {"D": 1.0, "A": 2.0, "C": 3.0, "B": 4.0}[d] if r == 2 else np.nan,
             "winner": int(r == 2 and d == "D"), "podium": int(r == 2 and d != "B")}
            for r in (1, 2, 3) for i, d in enumerate(order)]
    train = pd.DataFrame({"round": [1]})
    monkeypatch.setattr(predict_extras, "train_model", lambda *_a, **_k: (None, train, [], None))
    monkeypatch.setattr(predict_extras, "predict_round", lambda _m, features, r, *_a: (
        features[features["round"] == r].assign(probability=chances, pred_rank=[1, 2, 3, 4])))
    features = pd.DataFrame(rows)
    return features, predict_extras.backtest_records(features, 1, milestone=milestone)


def test_podium_backtest_scores_three_picks_on_both_sides(monkeypatch, capsys):
    features, (scored, upcoming) = _podium_run(monkeypatch, "podium")
    assert scored["picks"] == "A / B / C" and scored["baseline"] == "D / A / B"
    assert scored["actual"] == "A / C / D"
    assert scored["hit"] == scored["base"] == pytest.approx(2 / 3)
    assert scored["top3"] == 1.0
    assert scored["pick_proba"] == pytest.approx(0.6)            # A, B and C
    assert scored["actual_proba"] == pytest.approx(1.4 / 3)      # A, C and D
    assert upcoming["picks"] == "A / B / C" and upcoming["actual"] is None
    assert np.isnan(upcoming["hit"]) and np.isnan(upcoming["base"])

    capsys.readouterr()
    predict_extras.backtest_report([scored, upcoming], "podium")
    report = capsys.readouterr().out
    assert "2/3" in report and "model drivers right          67%" in report

    pred = predict_extras.final_predictions(features, 2, milestone="podium")
    assert pred["picks"] == ["A", "B", "C"] and pred["baseline"] == ["D", "A", "B"]
    assert pred["hit"] == pytest.approx(2 / 3)
    assert predict_extras.final_predictions(features, 3, milestone="podium")["hit"] is None


def test_single_pick_milestones_still_score_one_driver(monkeypatch):
    _, (scored, upcoming) = _podium_run(monkeypatch, "winner")
    assert scored["picks"] == scored["baseline"] == "A" and scored["actual"] == "D"
    assert scored["hit"] == scored["base"] == scored["top3"] == 0.0
    assert scored["pick_proba"] == 0.9 and scored["actual_proba"] == 0.2
    assert np.isnan(upcoming["hit"])


def _extras_features():
    rows = []
    # round 1: a completed sprint weekend
    for i, driver in enumerate(["A", "B", "C"]):
        rows.append({"round": 1, "driver": driver, "quali_pos": float(i + 1),
                     "grid": float(i + 1), "sprint_quali_pos": float(i + 1),
                     "pole": int(i == 0), "winner": int(i == 1),
                     "sprint_pole": int(i == 2), "sprint_win": 0})
    # round 2: a completed non-sprint round
    for i, driver in enumerate(["A", "B", "C"]):
        rows.append({"round": 2, "driver": driver, "quali_pos": float(i + 1),
                     "grid": float(i + 1), "sprint_quali_pos": np.nan,
                     "pole": int(i == 1), "winner": int(i == 0),
                     "sprint_pole": 0, "sprint_win": 0})
    # round 3: an upcoming round before its qualifying
    for i, driver in enumerate(["A", "B", "C"]):
        rows.append({"round": 3, "driver": driver, "quali_pos": np.nan,
                     "grid": np.nan, "sprint_quali_pos": np.nan,
                     "pole": 0, "winner": 0, "sprint_pole": 0, "sprint_win": 0})
    return pd.DataFrame(rows)


def test_target_rows_selects_the_milestones_candidates():
    features = _extras_features()
    assert set(predict_extras.target_rows(features, 1, "pole")["driver"]) == {"A", "B", "C"}
    assert predict_extras.target_rows(features, 2, "sprint_pole").empty
    # a pre-quali round has no quali positions at all, so a prequali-capable
    # milestone scores every entrant instead
    assert set(predict_extras.target_rows(features, 3, "pole")["driver"]) == {"A", "B", "C"}
    assert set(predict_extras.target_rows(features, 3, "sprint_win")["driver"]) == {"A", "B", "C"}


def test_actual_drivers_is_a_set_of_achievers():
    features = _extras_features()
    assert predict_extras.actual_drivers(features, 1, "winner") == {"B"}
    assert predict_extras.actual_drivers(features, 1, "pole") == {"A"}
    assert predict_extras.actual_drivers(features, 3, "pole") == set()  # unknown yet


def test_is_sprint_weekend_keys_on_the_session_names():
    assert predict_extras.is_sprint_weekend(pd.Series({
        "Session1": "Practice 1", "Session2": "Sprint Qualifying",
        "Session3": "Sprint", "Session4": "Qualifying", "Session5": "Race"}))
    assert not predict_extras.is_sprint_weekend(pd.Series({
        "Session1": "Practice 1", "Session2": "Practice 2",
        "Session3": "Qualifying", "Session4": "Race"}))


def _milestone_features(rounds=4, per_round=10, seed=2):
    spec_cols = predict_extras.TARGETS["pole"]["features"]
    rng = np.random.RandomState(seed)
    rows = []
    for rnd in range(1, rounds + 1):
        for i in range(per_round):
            row = {"round": rnd, "driver_number": str(i + 1), "driver": f"D{i}",
                   "team": f"T{i % 3}", "quali_pos": float(i + 1),
                   "pole": int(i == 0)}
            for col in spec_cols:
                row[col] = rng.rand()
            rows.append(row)
    return pd.DataFrame(rows)


def test_train_and_score_a_pole_classifier():
    features = _milestone_features()
    # one spec feature stays all-NaN: usable_features must drop it for the fit
    nan_col = next(c for c in predict_extras.TARGETS["pole"]["features"]
                   if c != "team_id")
    features[nan_col] = np.nan

    model, train, used, tuned = predict_extras.train_model(features, 4, "pole")
    assert tuned is None  # fast profile
    assert sorted(train["round"].unique()) == [1, 2, 3]
    assert "team_id" in used
    assert nan_col not in used

    rows = predict_extras.target_rows(features, 4, "pole")
    proba = model.predict_proba(rows[used].to_numpy(dtype=float))
    assert proba.shape == (10, 2)
    assert np.allclose(proba.sum(axis=1), 1.0)


def test_train_model_rejects_single_class_training_sets():
    features = _milestone_features()
    features["pole"] = 0  # nobody ever took pole in the training window
    with pytest.raises(ValueError):
        predict_extras.train_model(features, 4, "pole")


def test_feature_specs_carry_the_shared_feature_blocks():
    """Every milestone's feature list includes the teammate head-to-head,
    the rookie experience counter and the circuit-type categorical (the
    race-only h2h stays out of the day-before-quali information sets)."""
    for name in ("winner", "podium", "first_dnf", "fastest_lap", "champion"):
        spec = predict_extras.TARGETS[name]["features"]
        assert "h2h_race_season" in spec and "h2h_quali_season" in spec, name
        assert "rounds_before" in spec and "circuit_type_id" in spec, name
    for name in ("pole", "sprint_pole", "sprint_win"):
        spec = predict_extras.TARGETS[name]["features"]
        assert "h2h_race_season" not in spec  # day-before-quali information set
        assert "h2h_quali_season" in spec and "rounds_before" in spec, name


def test_build_features_teammate_h2h_and_experience():
    rows = []
    for rnd in (1, 2):
        for i, driver in enumerate(["A", "B"]):
            rows.append({"round": rnd, "event": "Monaco Grand Prix",
                         "driver_number": str(i + 1), "driver": driver,
                         "team": "Team X", "quali_pos": float(i + 1),
                         "quali_delta": 0.1 * i,
                         "fp12_best_delta": 0.2 * i,
                         "fp12_race_pace_delta": 0.3 * i,
                         "sprint_quali_pos": np.nan,
                         "sprint_finish": np.nan,
                         "sprint_gain": np.nan,
                         "finish": float(i + 1), "points": 25.0 - 7 * i,
                         "status": "Finished", "pole": int(i == 0),
                         "winner": int(i == 0), "dnf": 0, "first_dnf": 0,
                         "fastest_lap": 0})
    features = predict_extras.build_features(pd.DataFrame(rows))
    by_rd = features.set_index(["round", "driver"])
    assert np.isnan(by_rd.loc[(1, "A"), "h2h_race_season"])
    # round 2's h2h sees round 1 only: mate finish 2 - own 1 = +1 for A
    assert by_rd.loc[(2, "A"), "h2h_race_season"] == pytest.approx(1.0)
    assert by_rd.loc[(2, "B"), "h2h_race_season"] == pytest.approx(-1.0)
    assert by_rd.loc[(1, "A"), "rounds_before"] == 0.0
    assert by_rd.loc[(2, "A"), "rounds_before"] == 1.0
    assert (features["circuit_type_id"] ==
            predict_extras.common.CIRCUIT_TYPE_IDS["street"]).all()


def test_champion_pool_and_target_frames_agree_on_circuit_ids(tmp_path, monkeypatch):
    """The champion model trains on history frames and predicts on the
    target frame — its categorical circuit encoding must be identical in
    both (fixed CIRCUIT_TYPE_IDS, not per-frame factorized codes)."""
    monkeypatch.setattr(predict_extras.common, "DATA_DIR", tmp_path)
    _race_season_raw(2022, champion="AAA", rounds=3).to_csv(
        tmp_path / "season_2022.csv", index=False)
    pool = predict_extras.champion_history(2024)
    target = predict_extras.build_features(
        predict_extras._champion_history_frame(_race_season_raw(2024, champion="BBB", rounds=3)))
    ids = predict_extras.common.CIRCUIT_TYPE_IDS
    assert set(pool["circuit_type_id"].unique()) <= set(ids.values())
    assert set(target["circuit_type_id"].unique()) <= set(ids.values())
    # the same event maps to the same id in both frames
    pool_ids = pool.drop_duplicates("event").set_index("event")["circuit_type_id"]
    target_ids = target.drop_duplicates("event").set_index("event")["circuit_type_id"]
    for event in set(pool_ids.index) & set(target_ids.index):
        assert pool_ids[event] == target_ids[event]


def test_train_model_weights_recent_rounds_higher(monkeypatch, tmp_path):
    monkeypatch.setattr(predict_extras.common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = _milestone_features()
    captured = {}
    real = predict_extras.common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(predict_extras.common, "train_or_load", _spy)
    predict_extras.train_model(features, 4, "pole")
    weights = captured["weights"]
    assert weights is not None
    assert weights.max() == pytest.approx(1.0)
    assert np.all(np.diff(weights) >= -1e-12)


def test_champion_model_weights_pool_rounds_season_unique(monkeypatch, tmp_path):
    """The champion model's recency decay spans the cross-season pool with
    season-unique round keys (bare round numbers repeat across seasons)."""
    monkeypatch.setattr(predict_extras.common, "MODEL_CACHE_DIR", tmp_path / "models")
    pool = _champion_pool()
    target = predict_extras.add_championship_columns(_title_features(), 2024, 3,
                                                      complete=True)
    captured = {}
    real = predict_extras.common.train_or_load

    def _spy(tag, X, target_y, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target_y, rounds, **kwargs)

    monkeypatch.setattr(predict_extras.common, "train_or_load", _spy)
    predict_extras.train_model(target, 2, "champion", history=pool)
    weights = captured["weights"]
    assert weights is not None and len(weights) == len(pool)
    # the most recent pool season outweighs the earlier one
    seasons = pool["season"].to_numpy()
    newest = weights[seasons == seasons.max()]
    oldest = weights[seasons == seasons.min()]
    assert newest.min() > oldest.max()


# --- championship model ------------------------------------------------------

# The race-CSV schema predict_race.py writes (what champion_history reads).
RACE_CSV_COLUMNS = [
    "round", "event", "driver_number", "driver", "team", "grid", "quali_time",
    "finish", "points", "status", "fp_race_pace_delta", "fp_best_delta",
    "fp_laps", "sprint_quali_pos", "sprint_finish", "sprint_gain", "quali_delta",
]

_RACE_POINTS = [25.0, 18.0, 15.0, 12.0, 10.0, 8.0]


def _race_season_raw(year, champion="AAA", rounds=4, drivers=("AAA", "BBB", "CCC",
                                                              "DDD", "EEE", "FFF")):
    """A synthetic bundled-race-CSV season: `champion` wins every round, the
    rest keep their positions; the last round is a sprint weekend whose
    finishing order scores the era's sprint points."""
    drivers = (champion,) + tuple(d for d in drivers if d != champion)
    rows = []
    for rnd in range(1, rounds + 1):
        sprint = (rnd == rounds)
        for i, driver in enumerate(drivers):
            rows.append({
                "round": rnd, "event": f"GP {rnd}", "driver_number": str(i + 1),
                "driver": driver, "team": "T1" if driver == champion else "T2",
                "grid": float(i + 1), "quali_time": 60.0 + i,
                "finish": float(i + 1), "points": _RACE_POINTS[i],
                "status": "Finished", "fp_race_pace_delta": 0.5 * i,
                "fp_best_delta": 0.1 * i, "fp_laps": 20.0,
                "sprint_quali_pos": float(i + 1) if sprint else np.nan,
                "sprint_finish": float(i + 1) if sprint else np.nan,
                "sprint_gain": 0.0 if sprint else np.nan,
                "quali_delta": float(i),
            })
    return pd.DataFrame(rows, columns=RACE_CSV_COLUMNS)


@pytest.mark.parametrize("year,expected", [
    (2018, {}), (2020, {}),
    (2021, {1: 3.0, 2: 2.0, 3: 1.0}),
    (2023, {1: 8.0, 2: 7.0, 3: 6.0, 4: 5.0, 5: 4.0, 6: 3.0, 7: 2.0, 8: 1.0}),
    (2025, {1: 8.0, 2: 7.0, 3: 6.0, 4: 5.0, 5: 4.0, 6: 3.0, 7: 2.0, 8: 1.0}),
])
def test_sprint_points_scheme_by_era(year, expected):
    assert predict_extras._sprint_points(year) == expected


def _title_features(year=2024):
    """Minimal feature-frame slice: two rounds where AAA won round 1 (25
    points) ahead of BBB (18) and CCC (15); round 2 is a 2024 sprint weekend
    and BBB took sprint P2 (7 extra title points)."""
    rows = []
    for rnd in (1, 2):
        for i, driver in enumerate(("AAA", "BBB", "CCC")):
            rows.append({
                "round": rnd, "driver_number": str(i + 1), "driver": driver,
                "team": "T1" if driver == "AAA" else "T2",
                "points": _RACE_POINTS[i], "finish": float(i + 1),
                "sprint_finish": 2.0 if (rnd == 2 and driver == "BBB") else np.nan,
                "winner": int(i == 0), "podium": 1,
            })
    return pd.DataFrame(rows)


def test_add_championship_columns_standings_and_label():
    df = predict_extras.add_championship_columns(_title_features(), 2024, 3, complete=True)
    r2 = df[df["round"] == 2].set_index("driver")
    # "before round 2" follows the shift(1) discipline: round 1's race points
    # only — a round's own sessions (its sprint included) never inform its
    # own "before" features
    assert r2.loc["AAA", "champ_points_before"] == 25.0
    assert r2.loc["BBB", "champ_points_before"] == 18.0
    assert r2.loc["CCC", "champ_points_before"] == 15.0
    assert list(r2["champ_standing_before"]) == [1.0, 2.0, 3.0]
    assert list(r2["champ_gap_before"]) == [0.0, 7.0, 10.0]
    assert list(df.loc[df["round"] == 2, "rounds_remaining"]) == [1.0] * 3
    # the round-2 title points themselves DO include its sprint result:
    # BBB banked 18 race + 7 sprint points (P2 in 2024) = 25 for round 3
    assert r2.loc["BBB", "title_points"] == 25.0
    # per-driver accumulated team title points: T1 (AAA alone) vs T2 (BBB+CCC)
    assert r2.loc["AAA", "team_title_points_before"] == 25.0
    assert r2.loc["BBB", "team_title_points_before"] == 33.0
    # AAA took the title: the label rides on every AAA row
    assert list(df.loc[df["driver"] == "AAA", "champion"]) == [1, 1]
    assert list(df.loc[df["driver"] != "AAA", "champion"]) == [0, 0, 0, 0]


def test_add_championship_columns_unknown_label_while_the_season_runs():
    df = predict_extras.add_championship_columns(_title_features(), 2024, 3, complete=False)
    assert not df["champion"].any()  # the champion flag stays unknown


def test_add_championship_columns_2021_sprint_points():
    df = predict_extras.add_championship_columns(_title_features(), 2021, 3, complete=True)
    r2 = df[(df["round"] == 2) & (df["driver"] == "BBB")].iloc[0]
    # round 2's sprint P2 was worth 2 title points in 2021 (7 from 2022 on)
    assert r2["title_points"] == 18.0 + 2.0


def test_add_championship_columns_pre_round_one_standings():
    df = predict_extras.add_championship_columns(_title_features(), 2024, 3, complete=True)
    r1 = df[df["round"] == 1]
    assert list(r1["champ_points_before"]) == [0.0, 0.0, 0.0]
    assert list(r1["champ_standing_before"]) == [1.0, 1.0, 1.0]  # everyone level
    assert list(r1["rounds_remaining"]) == [2.0] * 3


def test_champion_history_pools_earlier_seasons(tmp_path, monkeypatch):
    monkeypatch.setattr(predict_extras.common, "DATA_DIR", tmp_path)
    _race_season_raw(2022, champion="AAA").to_csv(tmp_path / "season_2022.csv", index=False)
    _race_season_raw(2023, champion="BBB").to_csv(tmp_path / "season_2023.csv", index=False)
    # the target year, an extras CSV and an older-schema file are all ignored
    _race_season_raw(2024, champion="CCC").to_csv(tmp_path / "season_2024.csv", index=False)
    _race_season_raw(2023).to_csv(tmp_path / "extras_season_2023.csv", index=False)

    pool = predict_extras.champion_history(2024)
    assert sorted(pool["season"].unique()) == [2022, 2023]
    # each pooled season labels its own champion on every one of their rows
    for year, champion in ((2022, "AAA"), (2023, "BBB")):
        season = pool[pool["season"] == year]
        assert set(season.loc[season["champion"] == 1, "driver"]) == {champion}
        assert season.loc[season["driver"] == champion, "champion"].all()
    # the pool carries every champion-model feature and the standings columns
    for col in predict_extras.TARGETS["champion"]["features"]:
        assert col in pool.columns
    # no history at all -> an empty pool (final_predictions surfaces the error)
    assert predict_extras.champion_history(2022).empty


def _champion_pool(seasons=(2022, 2023), champion="AAA"):
    frames = []
    for year in seasons:
        feats = predict_extras.build_features(
            predict_extras._champion_history_frame(_race_season_raw(year, champion)))
        feats = predict_extras.add_championship_columns(feats, year, 4, complete=True)
        feats["season"] = year
        frames.append(feats)
    return pd.concat(frames, ignore_index=True)


def test_champion_train_model_trains_on_the_pool_not_the_target_season():
    pool = _champion_pool()
    # the target season claims a different (wrong) champion on its own rows —
    # the champion model must ignore them entirely and train on the pool
    target = predict_extras.add_championship_columns(_title_features(), 2024, 3,
                                                      complete=True)
    model, train, used, tuned = predict_extras.train_model(target, 2, "champion",
                                                           history=pool)
    assert "season" in train.columns   # the pool, never the target frame
    assert len(train) == len(pool)     # every pool row has a finish
    assert "team_id" not in used        # no cross-season categorical codes
    assert tuned is None
    with pytest.raises(ValueError):
        predict_extras.train_model(target, 2, "champion", history=None)
    with pytest.raises(ValueError):
        predict_extras.train_model(target, 2, "champion", history=pd.DataFrame())


def test_champion_backtest_and_final_prediction():
    pool = _champion_pool()
    # a completed synthetic 2025 season, again dominated by one driver
    raw = _race_season_raw(2025, champion="AAA", rounds=4,
                           drivers=("AAA", "BBB", "CCC", "DDD"))
    target = predict_extras.build_features(
        predict_extras._champion_history_frame(raw))
    target = predict_extras.add_championship_columns(target, 2025, 4, complete=True)

    records = predict_extras.backtest_records(target, 2, milestone="champion",
                                              history=pool)
    assert [rec["round"] for rec in records] == [3, 4]
    for rec in records:
        assert rec["actual"] == "AAA"           # the completed season's champion
        assert rec["baseline"] == "AAA"        # the points leader
        assert rec["train_rounds"] == 8        # 2 pool seasons x 4 rounds
        assert rec["hit"] in (0.0, 1.0)         # a complete season -> scored

    pred = predict_extras.final_predictions(target, 4, milestone="champion",
                                            history=pool)
    assert "error" not in pred
    assert pred["actual"] == ["AAA"]
    assert pred["top1"] == "AAA"
    assert len(pred["table"]) == 4              # every entrant is scored
    assert pred["table"]["probability"].between(0.0, 1.0).all()
    assert pred["train_rounds"] == 8

    # without history the run surfaces a clean error, not a crash
    failed = predict_extras.final_predictions(target, 4, milestone="champion",
                                              history=None)
    assert "error" in failed


# --- race lap facts (official classification, no live timing) ------------------

def _stub_ergast(monkeypatch, *frames):
    class _Ergast:
        def get_race_results(self, **_kwargs):
            return type("Response", (), {"content": list(frames)})()
    monkeypatch.setattr(predict_extras, "Ergast", _Ergast)


def test_race_lap_facts_reads_laps_and_fastest_lap(monkeypatch):
    _stub_ergast(monkeypatch, pd.DataFrame({
        "number": [1, 44, 16], "laps": [50, 50, 3],
        "fastestLapRank": [2.0, 1.0, np.nan]}))
    assert predict_extras.race_lap_facts(2026, 1) == ({"1": 50, "44": 50, "16": 3}, "44")


@pytest.mark.parametrize("frames", [
    [],
    [pd.DataFrame({"number": [1], "laps": [50]})],
    [pd.DataFrame({"number": [1], "laps": [50], "fastestLapRank": [np.nan]})],
])
def test_race_lap_facts_rejects_an_unpublished_classification(monkeypatch, frames):
    _stub_ergast(monkeypatch, *frames)
    with pytest.raises(predict_extras.DataNotLoadedError):
        predict_extras.race_lap_facts(2026, 1)


def test_first_retirements_handles_ties_and_no_retirements():
    assert predict_extras.first_retirements({}) == set()
    assert predict_extras.first_retirements({"1": 0, "4": 12, "16": 0}) == {"1", "16"}


def _stub_sessions(monkeypatch, quali_positions):
    index = ["1", "44", "16", "4"]
    quali = pd.DataFrame({"Position": quali_positions}, index=index)
    race = pd.DataFrame({
        "Position": [1.0, 2.0, 3.0, np.nan],  # car 4 did not start
        "GridPosition": [1.0, 2.0, 3.0, 4.0],
        "Points": [25.0, 18.0, 0.0, 0.0],
        "Status": ["Finished", "Lapped", "Retired", "Did not start"],
        "Abbreviation": ["AAA", "BBB", "CCC", "DDD"],
        "TeamName": ["X", "X", "Y", "Y"],
    }, index=index)

    class _Session:
        def __init__(self, results):
            self.results = results

        def load(self, laps, **_kwargs):
            assert laps is False  # lap data is behind the live-timing login

    monkeypatch.setattr(predict_extras.fastf1, "get_session",
                        lambda _y, _r, name: _Session({"Q": quali, "R": race}[name]))
    monkeypatch.setattr(predict_extras, "_merge_weekend_features",
                        lambda frame, *_args: frame)
    monkeypatch.setattr(predict_extras, "race_lap_facts",
                        lambda *_args: ({"1": 50, "44": 49, "16": 3, "4": 0}, "44"))


def test_load_completed_round_builds_labels_without_lap_data(monkeypatch):
    _stub_sessions(monkeypatch, [1.0, 2.0, 3.0, 4.0])
    frame = predict_extras.load_completed_round(2026, 1, "Test").set_index("driver")
    assert frame.index[frame["fastest_lap"] == 1].tolist() == ["BBB"]
    # the DNS car has the fewest laps but never retired from the race
    assert frame.index[frame["first_dnf"] == 1].tolist() == ["CCC"]


def test_load_completed_round_waits_for_the_quali_classification(monkeypatch):
    _stub_sessions(monkeypatch, [np.nan] * 4)
    with pytest.raises(predict_extras.DataNotLoadedError):
        predict_extras.load_completed_round(2026, 1, "Test")


def _bundled_rounds(year, rounds):
    """The first rounds of a tracked milestone CSV, as features."""
    data = pd.read_csv(f1_common.BASE_DIR / "data" / f"extras_season_{year}.csv",
                       dtype={"driver_number": str})
    return predict_extras.build_features(data[data["round"] <= rounds])


@pytest.mark.parametrize("milestone", ["pole", "fastest_lap"])
def test_the_backtest_opens_with_the_previous_season(milestone):
    """The season's first rounds, too few to learn from alone, are predicted
    with the previous season; the later ones exactly as before."""
    features, opener = _bundled_rounds(2026, 4), _bundled_rounds(2025, 4)
    alone = predict_extras.backtest_records(features, 2, milestone=milestone)
    assert [r["round"] for r in alone] == [3, 4]
    records = predict_extras.backtest_records(features, 2, milestone=milestone, opener=opener)
    assert [r["round"] for r in records] == [1, 2, 3, 4]
    assert [r["with_previous"] for r in records] == [True, True, False, False]
    assert records[2:] == alone
    model, train, used, _ = predict_extras.train_model(features, 1, milestone, previous=opener)
    assert sorted(train["round"].unique()) == [-999, -998, -997, -996]
