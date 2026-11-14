"""Offline unit tests for pipelines/predict_fantasy.py: fantasy scoring calculation,
team knapsack optimizer, feature engineering (the one-round shift), usable
features guard, end-to-end train/predict cycles, strategic archetypes, and
the fitted-model cache thread-through.
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor

import f1_common
import predict_fantasy


def _sample_race_df():
    """Synthetic completed round with 4 drivers across 2 teams."""
    return pd.DataFrame([
        {
            "round": 1,
            "event": "Test GP",
            "driver_number": "1",
            "driver": "VER",
            "team": "Red Bull",
            "grid": 1.0,
            "quali_pos": 1.0,
            "finish": 1.0,
            "points": 25.0,
            "status": "Finished",
            "sprint_finish": np.nan,
            "sprint_gain": np.nan,
        },
        {
            "round": 1,
            "event": "Test GP",
            "driver_number": "11",
            "driver": "PER",
            "team": "Red Bull",
            "grid": 4.0,
            "quali_pos": 4.0,
            "finish": 2.0,
            "points": 18.0,
            "status": "Finished",
            "sprint_finish": np.nan,
            "sprint_gain": np.nan,
        },
        {
            "round": 1,
            "event": "Test GP",
            "driver_number": "4",
            "driver": "NOR",
            "team": "McLaren",
            "grid": 2.0,
            "quali_pos": 2.0,
            "finish": 3.0,
            "points": 15.0,
            "status": "Finished",
            "sprint_finish": np.nan,
            "sprint_gain": np.nan,
        },
        {
            "round": 1,
            "event": "Test GP",
            "driver_number": "81",
            "driver": "PIA",
            "team": "McLaren",
            "grid": 3.0,
            "quali_pos": 3.0,
            "finish": np.nan,
            "points": 0.0,
            "status": "Retired",
            "sprint_finish": np.nan,
            "sprint_gain": np.nan,
        },
    ])


def test_calculate_driver_fantasy_points():
    df = _sample_race_df()
    pts = predict_fantasy.calculate_driver_fantasy_points(df)

    # VER: Quali P1 (10) + beat teammate in Q (2) + Race P1 (25) + gain 0 + classified (1) + beat teammate in R (3) = 41
    assert pts.iloc[0] == 41.0

    # PER: Quali P4 (7) + Race P2 (18) + gain (4 - 2 = +2) + classified (1) = 28
    assert pts.iloc[1] == 28.0

    # NOR: Quali P2 (9) + beat teammate in Q (2) + Race P3 (15) + gain (2 - 3 = -1) + classified (1) + beat teammate (3) = 29
    assert pts.iloc[2] == 29.0

    # PIA: Quali P3 (8) + Retired (-20) = -12
    assert pts.iloc[3] == -12.0


def test_calculate_constructor_fantasy_points():
    df = _sample_race_df()
    df["fantasy_points"] = predict_fantasy.calculate_driver_fantasy_points(df)
    c_df = predict_fantasy.calculate_constructor_fantasy_points(df)

    # Red Bull: drivers sum (41 + 28 = 69) + Both in Q3 (10) + Pit bonus (5) = 84
    rb = c_df[c_df["team"] == "Red Bull"].iloc[0]
    assert rb["constructor_points"] == 84.0

    # McLaren: drivers sum (29 + -12 = 17) + Both in Q3 (10) + Pit bonus (5) = 32
    mcl = c_df[c_df["team"] == "McLaren"].iloc[0]
    assert mcl["constructor_points"] == 32.0


def test_get_prices_and_fallbacks():
    drivers = ["VER", "NOR", "UNKNOWN_DRIVER"]
    constructors = ["Red Bull", "McLaren", "UNKNOWN_TEAM"]
    d_p, c_p = predict_fantasy.get_prices(2024, drivers, constructors)

    assert d_p["VER"] == 30.0
    assert d_p["NOR"] == 28.0
    assert 4.5 <= d_p["UNKNOWN_DRIVER"] <= 30.0

    assert c_p["Red Bull"] == 28.0
    assert c_p["McLaren"] == 29.0
    assert 5.0 <= c_p["UNKNOWN_TEAM"] <= 30.0


def test_official_prices_override_stale_csv(monkeypatch):
    monkeypatch.setattr(
        predict_fantasy,
        "official_price_snapshot",
        lambda year, target_round: (
            {"VER": 27.3, "NOR": 27.0},
            {"Red Bull Racing": 31.8, "McLaren": 31.9},
        ),
    )
    drivers, constructors = predict_fantasy.get_prices(
        2026, ["VER", "NOR"], ["Red Bull", "McLaren"], target_round=15)
    assert drivers["VER"] == 27.3
    assert drivers["NOR"] == 27.0
    assert constructors["Red Bull"] == 31.8
    assert constructors["McLaren"] == 31.9


def test_optimize_team_budget_and_drs():
    # 6 drivers and 3 constructors
    d_df = pd.DataFrame([
        {"driver": "D1", "team": "T1", "pred_points": 30.0, "actual_points": 32.0},
        {"driver": "D2", "team": "T1", "pred_points": 25.0, "actual_points": 24.0},
        {"driver": "D3", "team": "T2", "pred_points": 20.0, "actual_points": 20.0},
        {"driver": "D4", "team": "T2", "pred_points": 15.0, "actual_points": 14.0},
        {"driver": "D5", "team": "T3", "pred_points": 10.0, "actual_points": 10.0},
        {"driver": "D6", "team": "T3", "pred_points": 5.0, "actual_points": 5.0},
    ])
    c_df = pd.DataFrame([
        {"team": "T1", "pred_points": 50.0, "actual_points": 50.0},
        {"team": "T2", "pred_points": 35.0, "actual_points": 35.0},
        {"team": "T3", "pred_points": 15.0, "actual_points": 15.0},
    ])

    d_prices = {"D1": 25.0, "D2": 20.0, "D3": 15.0, "D4": 10.0, "D5": 8.0, "D6": 5.0}
    c_prices = {"T1": 25.0, "T2": 15.0, "T3": 10.0}

    budget = 100.0
    res = predict_fantasy.optimize_team(d_df, c_df, d_prices, c_prices, budget=budget, top_k=3)

    opt = res["optimal"]
    assert len(opt["drivers"]) == 5
    assert len(opt["constructors"]) == 2
    assert opt["cost"] <= budget
    assert opt["remaining"] >= 0.0

    # DRS boost must be the highest predicted driver in the chosen 5
    chosen_names = [d["name"] for d in opt["drivers"]]
    expected_drs = max(opt["drivers"], key=lambda d: d["points"])["name"]
    assert opt["drs"] == expected_drs

    # Score calculation check: sum of 5 drivers + 2 constructors + DRS boost driver
    expected_score = sum(d["points"] for d in opt["drivers"]) + sum(c["points"] for c in opt["constructors"]) + max(d["points"] for d in opt["drivers"])
    assert opt["points"] == pytest.approx(expected_score)

    # Strategic archetypes present
    assert "balanced" in res["archetypes"]
    assert "mega_constructors" in res["archetypes"]
    assert "mega_drivers" in res["archetypes"]
    assert "max_ppm" in res["archetypes"]


def test_optimizer_never_returns_over_budget():
    drivers = pd.DataFrame([
        {"driver": f"D{i}", "team": f"T{i % 5}", "pred_points": 1.0}
        for i in range(5)
    ])
    constructors = pd.DataFrame([
        {"team": "T1", "pred_points": 1.0},
        {"team": "T2", "pred_points": 1.0},
    ])
    with pytest.raises(ValueError, match="no valid fantasy roster"):
        predict_fantasy.optimize_team(
            drivers, constructors,
            {f"D{i}": 10.0 for i in range(5)}, {"T1": 10.0, "T2": 10.0},
            budget=69.0,
        )


def _synthetic_season(rounds=4, per_round=10, year=2024, teams=None):
    rows = []
    rng = np.random.RandomState(42)
    for rnd in range(1, rounds + 1):
        for i in range(per_round):
            team = (teams(i, rnd) if teams else f"Team {i % 5 + 1}")
            rows.append({
                "round": rnd,
                "event": f"Round {rnd}",
                "driver_number": str(i + 1),
                "driver": f"D{i+1}",
                "team": team,
                "grid": float(i + 1),
                "quali_pos": float(i + 1),
                "quali_delta": float(i * 0.1),
                "finish": float((i + rnd) % per_round + 1),
                "points": float(max(0, 25 - i * 2)),
                "status": "Finished" if (i + rnd) % 6 != 0 else "Retired",
                "fp_race_pace_delta": rng.rand(),
                "fp_best_delta": rng.rand(),
                "fp_laps": float(rng.randint(15, 30)),
                "sprint_quali_pos": np.nan,
                "sprint_finish": np.nan,
                "sprint_gain": np.nan,
            })
    return pd.DataFrame(rows)


def test_build_features_shift_and_leakage():
    raw = _synthetic_season(rounds=3)
    features = predict_fantasy.build_features(raw, year=2024)

    r1 = features[features["round"] == 1]
    r2 = features[features["round"] == 2]

    # In round 1, shifted fantasy form features must be NaN
    assert r1["driver_fantasy_last"].isna().all()
    assert r1["driver_fantasy_form_3"].isna().all()
    assert r1["driver_fantasy_form_season"].isna().all()

    # In round 2, form must match round 1's ground truth fantasy points
    r1_idx = r1.set_index("driver_number")["fantasy_points"]
    r2_idx = r2.set_index("driver_number")["driver_fantasy_last"]
    for num in r1_idx.index:
        assert r2_idx.loc[num] == r1_idx.loc[num]

    # Both drivers of a team must see the same prior team history.  In
    # particular, the second row in a round must not see that round's team
    # aggregate through a raw-row shift.
    r2_team = features[features["round"] == 2].groupby("team")
    for _team, group in r2_team:
        assert group["team_fantasy_form_season"].nunique(dropna=False) == 1


def test_train_and_predict_cycle():
    raw = _synthetic_season(rounds=4)
    features = predict_fantasy.build_features(raw, year=2024)

    # Train delta model
    m_delta, tr_delta, used_delta, _ = predict_fantasy.train_model(features, target_round=4, mode="delta")
    assert isinstance(m_delta, HistGradientBoostingRegressor)
    d_delta = predict_fantasy.predict_drivers(m_delta, features, target_round=4, mode="delta", use_features=used_delta)
    assert len(d_delta) == 10
    assert "pred_points" in d_delta.columns

    # Train direct model
    m_direct, tr_direct, used_direct, _ = predict_fantasy.train_model(features, target_round=4, mode="direct")
    assert isinstance(m_direct, HistGradientBoostingRegressor)
    d_direct = predict_fantasy.predict_drivers(m_direct, features, target_round=4, mode="direct", use_features=used_direct)
    assert len(d_direct) == 10
    assert "pred_points" in d_direct.columns

    # Constructor prediction
    c_pred = predict_fantasy.predict_constructors_from_drivers(d_delta)
    assert len(c_pred) == 5
    assert "pred_points" in c_pred.columns


def test_backtest_records_and_final_predictions():
    raw = _synthetic_season(rounds=4)
    features = predict_fantasy.build_features(raw, year=2024)

    records = predict_fantasy.backtest_records(features, min_train_rounds=1, year=2024, budget=100.0)
    assert len(records) == 3  # rounds 2, 3, 4
    for r in records:
        assert "model_pts" in r
        assert "blend_pts" in r
        assert "base_pts" in r
        assert "dream_pts" in r
        assert "capture_pct" in r
        assert r["budget_used"] <= 100.0

    pred = predict_fantasy.final_predictions(features, target_round=4, year=2024, budget=100.0)
    assert "team_optimal" in pred
    assert "alternatives" in pred
    assert "archetypes" in pred
    assert "d_board" in pred
    assert "c_board" in pred
    assert "blend_team" in pred
    assert pred["team_optimal"]["cost"] <= 100.0

    # Importance frame
    imp = predict_fantasy.importance_frame(pred, mode="direct")
    assert not imp.empty
    assert "feature" in imp.columns
    assert "importance" in imp.columns


def test_model_selection_trains_only_requested_lane():
    raw = _synthetic_season(rounds=4)
    features = predict_fantasy.build_features(raw, year=2024)
    pred = predict_fantasy.final_predictions(
        features, target_round=4, year=2024, budget=100.0, models="direct")
    assert pred["direct_model"] is not None
    assert pred["delta_model"] is None
    assert pred["main_mode"] == "direct"
    assert pred["blend"] is None  # no blend without both lanes


def test_blend_drivers_is_the_nan_aware_mean():
    """The blended lane averages both lanes' driver projections; the
    constructor projections are re-derived from the blended drivers."""
    d_delta = pd.DataFrame([
        {"driver": "A", "team": "T1", "pred_points": 20.0, "actual_points": 22.0,
         "fantasy_points": 22.0},
        {"driver": "B", "team": "T1", "pred_points": 10.0, "actual_points": 8.0,
         "fantasy_points": 8.0},
    ])
    d_direct = pd.DataFrame([
        {"driver": "A", "team": "T1", "pred_points": 30.0, "actual_points": 22.0,
         "fantasy_points": 22.0},
        {"driver": "B", "team": "T1", "pred_points": 14.0, "actual_points": 8.0,
         "fantasy_points": 8.0},
    ])
    blend = predict_fantasy.blend_drivers(d_delta, d_direct)
    by_driver = blend.set_index("driver")
    assert by_driver.at["A", "pred_points"] == pytest.approx(25.0)
    assert by_driver.at["B", "pred_points"] == pytest.approx(12.0)
    # sorted by projected points, descending
    assert blend["pred_points"].is_monotonic_decreasing
    assert list(blend["actual_points"]) == [22.0, 8.0]

    c_blend = predict_fantasy.predict_constructors_from_drivers(blend)
    t1 = c_blend.set_index("team").at["T1", "pred_points"]
    # no grid column in this hand-built frame, so the progression bonus falls
    # back to the flat 5.0 expectation + 5.0 pit stop on top of the drivers' sum
    assert t1 == pytest.approx(25.0 + 12.0 + 10.0)


def test_final_predictions_blend_under_both_and_blend_mode():
    raw = _synthetic_season(rounds=4)
    features = predict_fantasy.build_features(raw, year=2024)

    # under "both" the direct lane still drives the recommendation and the
    # blended lineup is optimized in parallel
    pred = predict_fantasy.final_predictions(
        features, target_round=4, year=2024, budget=100.0, models="both")
    assert pred["main_mode"] == "direct"
    assert pred["blend"] is not None
    assert pred["c_blend"] is not None
    assert pred["blend_team"] is not None
    assert pred["blend_team"]["cost"] <= 100.0
    expected = (pred["delta"].set_index("driver")["pred_points"]
                + pred["direct"].set_index("driver")["pred_points"]) / 2
    # the blend rounds to 2 decimals like the lanes' own outputs
    assert np.allclose(pred["blend"].set_index("driver")["pred_points"].sort_index(),
                       expected.sort_index(), atol=0.01)

    # under "blend" the blended lineup IS the recommendation
    blend_pred = predict_fantasy.final_predictions(
        features, target_round=4, year=2024, budget=100.0, models="blend")
    assert blend_pred["main_mode"] == "blend"
    assert blend_pred["team_optimal"] == blend_pred["blend_team"]
    # the boards are built from the blend's projections
    board = blend_pred["d_board"].set_index("driver")["pred_points"].sort_index()
    blendf = blend_pred["blend"].set_index("driver")["pred_points"].sort_index()
    assert np.allclose(board, blendf)


def test_backtest_records_carry_blend_pts():
    raw = _synthetic_season(rounds=4)
    features = predict_fantasy.build_features(raw, year=2024)
    records = predict_fantasy.backtest_records(features, min_train_rounds=1,
                                               year=2024, budget=100.0, models="both")
    assert records
    for rec in records:
        assert "blend_pts" in rec and pd.notna(rec["blend_pts"])
        assert rec["blend_pts"] >= 0

    direct_only = predict_fantasy.backtest_records(features, min_train_rounds=1,
                                                   year=2024, budget=100.0,
                                                   models="direct")
    assert all(pd.isna(rec["blend_pts"]) for rec in direct_only)


def test_fitted_model_cache_thread_through(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    raw = _synthetic_season(rounds=3)
    features = predict_fantasy.build_features(raw, year=2024)

    m1, _, used, _ = predict_fantasy.train_model(features, target_round=3, mode="direct")
    train = features[(features["round"] < 3) & features["fantasy_points"].notna()]
    X = train[used].to_numpy(dtype=float)

    fits = []
    original = HistGradientBoostingRegressor.fit
    monkeypatch.setattr(HistGradientBoostingRegressor, "fit",
                        lambda self, X, y: (fits.append(1), original(self, X, y))[1])

    m2, _, cached_used, _ = predict_fantasy.train_model(features, target_round=3, mode="direct")

    # Second call must return the cached fitted model without calling fit()
    assert fits == []
    assert cached_used == used
    assert np.allclose(m1.predict(X), m2.predict(X))


def test_canonical_team_merges_mid_season_rename():
    """A constructor renamed mid-season keeps one team history: the renamed
    half must inherit the franchise's form instead of starting from NaN."""
    raw = _synthetic_season(
        rounds=4, per_round=10,
        teams=lambda i, rnd: ("AlphaTauri" if rnd <= 2 else "RB F1 Team")
        if i % 5 == 0 else f"Team {i % 5 + 1}")
    features = predict_fantasy.build_features(raw, year=2024)

    renamed = features[(features["round"] >= 3) & (features["team"] == "Racing Bulls")]
    assert not renamed.empty  # canonical name, not the raw entry-list name
    assert renamed["team_fantasy_form_season"].notna().all()
    # rounds 1-2 carried the old name but aggregate onto the same franchise
    old = features[features["round"] == 2]
    assert (old[old["driver_number"] == "1"]["team"] == "Racing Bulls").all()

    # no raw entry-list name survives into the feature frame
    assert "RB F1 Team" not in set(features["team"])
    assert "AlphaTauri" not in set(features["team"])


def test_constructor_bonus_falls_back_to_team_bonus_form():
    """Without a known grid (pre-quali), the constructor projection estimates
    the qualifying-progression bonus from the team's shifted bonus history
    instead of a flat constant."""
    rows = pd.DataFrame([
        {"driver": "A1", "team": "T1", "pred_points": 20.0, "actual_points": np.nan,
         "grid": np.nan, "team_bonus_form": 8.0},
        {"driver": "A2", "team": "T1", "pred_points": 10.0, "actual_points": np.nan,
         "grid": np.nan, "team_bonus_form": 8.0},
        {"driver": "B1", "team": "T2", "pred_points": 15.0, "actual_points": np.nan,
         "grid": np.nan},
    ])
    c_pred = predict_fantasy.predict_constructors_from_drivers(rows)
    # T1: 8.0 mean progression bonus from history + 5.0 pit stop
    assert c_pred.set_index("team").at["T1", "bonus"] == pytest.approx(13.0)
    # T2 has no bonus history: flat 5.0 + 5.0 pit stop
    assert c_pred.set_index("team").at["T2", "bonus"] == pytest.approx(10.0)


def test_history_pool_and_round_keys(monkeypatch, tmp_path):
    """The pool concatenates every bundled earlier season (featurized per
    season, re-factorized as a whole), the fold key is season-unique, and
    train_model trains on pool + in-season rows."""
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    monkeypatch.setattr(predict_fantasy, "HISTORY_POOL_SEASONS", None)
    for year in (2023, 2024):
        raw = _synthetic_season(rounds=3, per_round=4)
        raw.to_csv(tmp_path / f"season_{year}.csv", index=False)

    pool = predict_fantasy.history_pool(2024)
    assert set(pool["year"].unique()) == {2023}
    assert len(pool) == 12
    # team_id factorized over the whole pool, not per season
    assert pool["team_id"].nunique() == 4

    # cached until a source file changes
    cached = predict_fantasy.history_pool(2024)
    assert cached is pool

    features = predict_fantasy.build_features(
        _synthetic_season(rounds=3, per_round=4), year=2024)
    model, train, used, _ = predict_fantasy.train_model(features, target_round=3, mode="direct")
    # 12 pool rows (season 2023) + 8 in-season rows (rounds 1-2 of 2024)
    assert len(train) == 20
    keys = predict_fantasy._round_key(train)
    assert len(np.unique(keys)) == 5  # 3 pool rounds + 2 earlier in-season rounds
    assert predict_fantasy._train_rounds_count(train) == 5

    # an empty pool setting disables the loader outright
    monkeypatch.setattr(predict_fantasy, "HISTORY_POOL_SEASONS", ())
    assert predict_fantasy.history_pool(2024).empty
    # and a pool restricted to specific seasons only reads those
    monkeypatch.setattr(predict_fantasy, "HISTORY_POOL_SEASONS", (2023,))
    assert set(predict_fantasy.history_pool(2024)["year"].unique()) == {2023}


def test_build_features_teammate_h2h_experience_and_circuit():
    """The teammate head-to-head is the rolling margin against whoever
    shared the garage that round (shifted), the experience counter grows
    with completed rounds, and the circuit type comes from the event name."""
    raw = _synthetic_season(rounds=3, per_round=4,
                            teams=lambda i, rnd: "Team 1" if i < 2 else "Team 2")
    raw["event"] = "Monaco Grand Prix"
    features = predict_fantasy.build_features(raw, year=2024)
    by_rd = features.set_index(["round", "driver"])
    assert np.isnan(by_rd.loc[(1, "D1"), "h2h_race_season"])
    # round 2's h2h sees round 1 only
    mate = by_rd.loc[(1, "D2"), "finish"]
    own = by_rd.loc[(1, "D1"), "finish"]
    assert by_rd.loc[(2, "D1"), "h2h_race_season"] == pytest.approx(mate - own)
    assert by_rd.loc[(2, "D2"), "h2h_race_season"] == pytest.approx(own - mate)
    assert by_rd.loc[(1, "D1"), "rounds_before"] == 0.0
    assert by_rd.loc[(3, "D1"), "rounds_before"] == 2.0
    assert (features["circuit_type_id"] ==
            f1_common.CIRCUIT_TYPE_IDS["street"]).all()


def test_build_features_handles_mid_season_driver_swaps():
    """A car number driven by two drivers splits its history at the swap:
    the newcomer's fantasy form starts empty instead of inheriting the
    seat's previous occupant's."""
    raw = _synthetic_season(rounds=3, per_round=4)
    raw.loc[(raw["round"] >= 2) & (raw["driver_number"] == "1"), "driver"] = "SUB"
    features = predict_fantasy.build_features(raw, year=2024)
    sub_r2 = features[(features["round"] == 2) & (features["driver"] == "SUB")].iloc[0]
    assert np.isnan(sub_r2["driver_fantasy_last"])
    assert sub_r2["rounds_before"] == 0.0


def test_train_model_weights_recent_rounds_higher(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = predict_fantasy.build_features(_synthetic_season(rounds=4), year=2024)
    captured = {}
    real = f1_common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(f1_common, "train_or_load", _spy)
    predict_fantasy.train_model(features, target_round=4, mode="direct")
    weights = captured["weights"]
    assert weights is not None
    assert weights.max() == pytest.approx(1.0)
    assert np.all(np.diff(weights) >= -1e-12)
