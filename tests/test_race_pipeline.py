"""Offline unit tests for pipelines/predict_race.py: feature engineering
(the one-round shift), the all-NaN feature guard, an end-to-end train/predict
cycle on synthetic data — including the pre-quali path where no grid exists
and only the direct model can run — and the fitted-model cache thread-through
(a re-run of the same training data reuses the cached model)."""

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor

import f1_common
import predict_race


def _raw_season(rounds=2, drivers=("A", "B", "C", "D")):
    rows = []
    for rnd in range(1, rounds + 1):
        for i, driver in enumerate(drivers):
            rows.append({
                "round": rnd,
                "event": f"Round {rnd}",
                "driver_number": str(i + 1),
                "driver": driver,
                "team": ["Team A", "Team B"][i % 2],
                "grid": float(i + 1),
                "finish": float((rnd + i) % len(drivers) + 1),
                "points": float(25 - 5 * i) if i < 3 else 0.0,
                "quali_delta": 0.1 * i,
                "status": "Finished",
            })
    return pd.DataFrame(rows)


def _features_frame(rounds=4, per_round=10, seed=11):
    """A synthetic season with every FEATURES column present; the sprint
    columns stay all-NaN like a non-sprint season (which is exactly the
    case usable_features exists to survive)."""
    rng = np.random.RandomState(seed)
    rows = []
    for rnd in range(1, rounds + 1):
        for i in range(per_round):
            row = {"round": rnd, "event": f"Round {rnd}", "driver_number": str(i + 1),
                   "driver": f"D{i}", "team": f"T{i % 3}"}
            for col in predict_race.FEATURES:
                row[col] = np.nan
            row.update({
                "grid": float(i + 1),
                "quali_delta": rng.rand(),
                "team_quali_delta": rng.rand(),
                "fp_race_pace_delta": rng.rand(),
                "fp_best_delta": rng.rand(),
                "fp_laps": float(rng.randint(10, 40)),
                "driver_form_3": rng.rand() * 5,
                "driver_form_season": rng.rand() * 5,
                "driver_last_finish": float(rng.randint(1, per_round + 1)),
                "team_form_3": rng.rand() * 5,
                "team_form_season": rng.rand() * 5,
                "driver_points_before": float(rng.randint(0, 100)),
                "team_points_before": float(rng.randint(0, 200)),
                "team_id": float(i % 3),
                "finish": float((i + rnd) % per_round + 1),
            })
            rows.append(row)
    return pd.DataFrame(rows)


def test_build_features_shifts_history_by_one_round():
    features = predict_race.build_features(_raw_season(rounds=2))
    first = features[features["round"] == 1].set_index("driver_number")
    second = features[features["round"] == 2].set_index("driver_number")

    # the form columns must never see the target round itself
    assert first["driver_last_finish"].isna().all()
    assert first["driver_points_before"].eq(0).all()  # nothing before round 1
    for num in second.index:
        assert second.loc[num, "driver_last_finish"] == first.loc[num, "finish"]
        assert second.loc[num, "driver_points_before"] == first.loc[num, "points"]

    # team aggregates stay within one round
    a = second[second["team"] == "Team A"]
    assert a["team_race_mean"].nunique() == 1
    assert a["team_race_mean"].iloc[0] == pytest.approx(a["finish"].mean())

    # team identity is factorized consistently across the whole season
    assert features.groupby("team")["team_id"].nunique().eq(1).all()


def test_build_features_tracks_experience_and_head_to_head():
    """Rookie handling and teammate head-to-head: a debutant carries zero
    prior rounds and no h2h signal, and both grow with completed rounds;
    the h2h margin is the season-so-far average against whoever shared the
    garage that round, shifted so the round never sees itself."""
    rows = []
    for rnd in (1, 2, 3):
        # Team X pairs VET (finishes P1) with ROO (finishes P2)
        rows.append({"round": rnd, "event": f"Round {rnd}", "driver_number": "1",
                     "driver": "VET", "team": "Team X", "finish": 1.0,
                     "points": 25.0, "quali_delta": 0.0, "status": "Finished"})
        rows.append({"round": rnd, "event": f"Round {rnd}", "driver_number": "2",
                     "driver": "ROO", "team": "Team X", "finish": 2.0,
                     "points": 18.0, "quali_delta": 0.5, "status": "Finished"})
    features = predict_race.build_features(pd.DataFrame(rows))
    by_driver = features.set_index(["round", "driver"])

    # experience: rounds completed before this one
    for rnd, expected in ((1, 0.0), (2, 1.0), (3, 2.0)):
        assert by_driver.loc[(rnd, "ROO"), "rounds_before"] == expected

    # h2h round-1 is NaN (no completed round to compare yet); round 2's
    # margin is round 1's mate-finish - finish = 1.0 - 2.0 = -1.0
    assert np.isnan(by_driver.loc[(1, "ROO"), "h2h_race_season"])
    assert by_driver.loc[(2, "ROO"), "h2h_race_season"] == pytest.approx(-1.0)
    # and the round's own result never informs its own h2h
    assert by_driver.loc[(3, "ROO"), "h2h_race_season"] == pytest.approx(-1.0)
    # the faster driver carries the positive margin
    assert by_driver.loc[(2, "VET"), "h2h_race_season"] == pytest.approx(1.0)
    # quali h2h: mate quali_delta 0.0 - own 0.5 = -0.5 for the slower
    # qualifier in round 2
    assert by_driver.loc[(2, "ROO"), "h2h_quali_season"] == pytest.approx(-0.5)

    # a solo entry (no teammate in the round) has no h2h at all
    solo = pd.DataFrame([
        {"round": 1, "event": "Round 1", "driver_number": "1", "driver": "VET",
         "team": "Team X", "finish": 1.0, "points": 25.0, "quali_delta": 0.0,
         "status": "Finished"},
    ])
    assert predict_race.build_features(solo)["h2h_race_season"].isna().all()


def test_build_features_handles_mid_season_driver_swaps():
    """A car number driven by two drivers (a mid-season substitution) must
    split its history at the swap: the newcomer starts with NaN form and
    zero rounds instead of inheriting the seat's previous occupant."""
    rows = [
        {"round": 1, "event": "Round 1", "driver_number": "2", "driver": "OLD",
         "team": "Team X", "grid": 5.0, "finish": 3.0, "points": 15.0,
         "quali_delta": 0.2, "status": "Finished"},
        {"round": 2, "event": "Round 2", "driver_number": "2", "driver": "NEW",
         "team": "Team X", "grid": 5.0, "finish": 3.0, "points": 15.0,
         "quali_delta": 0.2, "status": "Finished"},
    ]
    features = predict_race.build_features(pd.DataFrame(rows))
    new = features[features["driver"] == "NEW"].iloc[0]
    assert new["driver_last_finish"] != 3.0  # OLD's result, not NEW's
    assert np.isnan(new["driver_last_finish"])
    assert new["rounds_before"] == 0.0  # the newcomer's own history is empty


def test_build_features_maps_circuit_types():
    features = predict_race.build_features(pd.DataFrame([
        {"round": 1, "event": "Monaco Grand Prix", "driver_number": "1", "driver": "A",
         "team": "T", "finish": 1.0, "points": 25.0, "quali_delta": 0.0,
         "status": "Finished"},
        {"round": 2, "event": "A Never Heard Of Grand Prix", "driver_number": "1",
         "driver": "A", "team": "T", "finish": 1.0, "points": 25.0,
         "quali_delta": 0.0, "status": "Finished"},
    ]))
    by_round = features.set_index("round")
    assert by_round.loc[1, "circuit_type_id"] == f1_common.CIRCUIT_TYPE_IDS["street"]
    assert by_round.loc[2, "circuit_type_id"] == f1_common.CIRCUIT_TYPE_IDS["balanced"]


def test_usable_features_drops_all_nan_columns():
    features = _features_frame(rounds=3)
    used = predict_race.usable_features(features)
    assert "sprint_gain" in predict_race.FEATURES  # the synthetic season has it
    assert "sprint_gain" not in used  # ... but entirely NaN, so it must be dropped
    assert "grid" in used
    assert set(used) <= set(predict_race.FEATURES)


def test_train_and_predict_round_gain_mode():
    features = _features_frame(rounds=4)
    model, train, used, tuned = predict_race.train_model(features, target_round=4,
                                                          mode="gain")
    assert tuned is None  # fast profile: fixed hyperparameters
    assert sorted(train["round"].unique()) == [1, 2, 3]
    assert "sprint_quali_pos" not in used  # all-NaN training column dropped
    assert "grid" in used

    predicted = predict_race.predict_round(model, features, 4, mode="gain",
                                           use_features=used)
    assert len(predicted) == 10
    assert sorted(predicted["pred_pos"]) == list(range(1, 11))
    # gain mode anchors the model output on the starting grid
    assert np.allclose(predicted["pred_finish"],
                       predicted["grid"] + predicted["model_output"])
    assert predicted["pred_pos"].iloc[0] == 1


def test_train_and_predict_round_direct_mode():
    features = _features_frame(rounds=4)
    model, _, used, _ = predict_race.train_model(features, 4, mode="direct")
    predicted = predict_race.predict_round(model, features, 4, mode="direct",
                                           use_features=used)
    assert np.allclose(predicted["pred_finish"], predicted["model_output"])
    assert sorted(predicted["pred_pos"]) == list(range(1, 11))


def test_train_model_reuses_an_identical_fitted_model(monkeypatch, tmp_path):
    """train_model threads through f1_common's fitted-model cache: a second
    identical call returns the cached model without refitting."""
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = _features_frame(rounds=4)
    model, _, used, _ = predict_race.train_model(features, 4, mode="gain")
    train = features[(features["round"] < 4) & features["finish"].notna()
                     & features["grid"].notna()]
    X = train[used].to_numpy(dtype=float)

    fits = []
    original = HistGradientBoostingRegressor.fit
    monkeypatch.setattr(HistGradientBoostingRegressor, "fit",
                        lambda self, X, y: (fits.append(1), original(self, X, y))[1])
    cached, _, cached_used, _ = predict_race.train_model(features, 4, mode="gain")
    assert fits == []  # the whole fit came from the cache
    assert cached_used == used
    assert np.allclose(model.predict(X), cached.predict(X))


def test_predict_round_prequali_scores_all_entrants():
    """A grid-less (pre-quali) round must still be predictable by the direct
    model over every entrant — the gain model has nothing to anchor to."""
    features = _features_frame(rounds=4)
    prequali = features[features["round"] == 4].copy()
    prequali["grid"] = np.nan
    prequali["round"] = 5
    features = pd.concat([features, prequali], ignore_index=True)

    model, _, used, _ = predict_race.train_model(features, 5, mode="direct")
    predicted = predict_race.predict_round(model, features, 5, mode="direct",
                                            use_features=used)
    assert len(predicted) == 10  # every entrant scored, grid or not
    assert sorted(predicted["pred_pos"]) == list(range(1, 11))


def test_train_model_requires_training_data():
    features = _features_frame(rounds=4)
    with pytest.raises(ValueError):
        predict_race.train_model(features, target_round=1)


def test_train_model_weights_recent_rounds_higher(monkeypatch, tmp_path):
    """train_model passes the recency decay to the fitted-model cache: the
    newest training round weighs 1.0 and the weights never decrease along
    the (round-sorted) training frame."""
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = _features_frame(rounds=4)
    captured = {}
    real = f1_common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(f1_common, "train_or_load", _spy)
    predict_race.train_model(features, target_round=4, mode="gain")
    weights = captured["weights"]
    assert weights is not None
    assert weights.max() == pytest.approx(1.0)   # the newest round
    assert np.all(np.diff(weights) >= -1e-12)    # non-decreasing with recency
    assert len(weights) == len(features[features["round"] < 4])


def test_blend_averages_both_lanes_projections():
    """The blended lane is the element-wise mean of the gain lane's
    grid-anchored projected finish and the direct lane's absolute one,
    re-ranked into finishing positions (and attached to the final bundle)."""
    features = _features_frame(rounds=4)
    bundle = predict_race.final_predictions(features, 4, models="both")
    gain, direct, blend = bundle["gain"], bundle["direct"], bundle["blend"]
    assert set(blend["driver"]) == set(gain["driver"])

    expected_finish = (gain.set_index("driver")["pred_finish"]
                       + direct.set_index("driver")["pred_finish"]) / 2
    blended = blend.set_index("driver")
    assert np.allclose(blended["pred_finish"].sort_index(),
                       expected_finish.sort_index())
    # the blended frame is ranked by its own projected finish
    assert np.allclose(
        blended.sort_values("pred_finish")["pred_pos"], np.arange(1, len(blend) + 1))
    # the gain frame carries the blend's order for the side-by-side table
    assert "blend_pos" in gain.columns
    assert np.allclose(
        gain.set_index("driver")["blend_pos"].sort_index(),
        blended["pred_pos"].sort_index())


def test_backtest_records_carry_blend_fields():
    """Under the default both-lanes run every record also carries the blended
    lane's metrics; the single-lane selections leave them out."""
    features = _features_frame(rounds=4)
    records = predict_race.backtest_records(features, min_train_rounds=1, models="both")
    assert records
    for rec in records:
        for field in ("blend_mae", "blend_podium", "blend_winner", "blend_corr",
                      "blend_points", "blend_top1", "blend_train_rounds"):
            assert field in rec
        assert 0 <= rec["blend_podium"] <= 3
        assert rec["blend_winner"] in (0, 1)
        assert rec["blend_train_rounds"] <= min(rec["gain_train_rounds"],
                                                rec["direct_train_rounds"])

    gain_only = predict_race.backtest_records(features, 1, models="gain")
    assert all("blend_mae" not in rec for rec in gain_only)

    blend_only = predict_race.backtest_records(features, 1, models="blend")
    assert blend_only
    for rec in blend_only:
        assert "blend_mae" in rec
        assert "gain_mae" not in rec and "direct_mae" not in rec
        assert rec["grid_mae"] >= 0  # the shared baseline stays


def test_final_predictions_models_blend_reports_the_blend_alone():
    features = _features_frame(rounds=4)
    both = predict_race.final_predictions(features, 4, models="both")
    only = predict_race.final_predictions(features, 4, models="blend")
    # the blend needs both underlying models, so they train either way
    assert "gain_model" in only and "direct_model" in only
    assert "blend" in only
    assert np.allclose(only["blend"]["pred_finish"].sort_index(),
                       both["blend"]["pred_finish"].sort_index())
    # but no side-by-side columns: the blend is the reported lane
    assert "direct_pos" not in only["gain"].columns
    assert "blend_pos" not in only["gain"].columns


def test_stale_rounds_flags_only_fully_gridless_rounds():
    """A round the provider fetched before publishing its qualifying
    classification carries race results with an all-NaN grid — flagged for
    re-fetch; a round with any grid value at all is not."""
    frame = _raw_season(rounds=2)
    frame.loc[frame["round"] == 2, "grid"] = np.nan  # provider-lag round
    assert predict_race.stale_rounds(frame) == [2]

    partially = frame.copy()
    partially.loc[partially.index[-1], "grid"] = 4.0  # one grid value counts
    assert predict_race.stale_rounds(partially) == []
    assert predict_race.stale_rounds(_raw_season(rounds=2)) == []
    assert predict_race.stale_rounds(frame.drop(columns=["grid"])) == []
    assert predict_race.stale_rounds(pd.DataFrame(columns=["round", "grid"])) == []


def test_podium_points_scoring():
    assert predict_race.podium_points(["A", "B", "C"], ["A", "B", "C"]) == 45
    assert predict_race.podium_points(["A", "B", "C"], ["A", "X", "B"]) == 20
    assert predict_race.podium_points(["A", "B", "C"], ["X", "Y", "Z"]) == 0
