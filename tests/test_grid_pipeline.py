"""Offline unit tests for pipelines/predict_grid.py: the quali-history shift,
the anchor fallback chain, the all-NaN feature guard and an end-to-end
anchor/direct train+predict cycle on synthetic data."""

import numpy as np
import pandas as pd
import pytest

import f1_common
import predict_grid


def _features_frame(rounds=4, per_round=10, seed=5):
    rng = np.random.RandomState(seed)
    rows = []
    for rnd in range(1, rounds + 1):
        for i in range(per_round):
            row = {"round": rnd, "event": f"Round {rnd}", "driver_number": str(i + 1),
                   "driver": f"D{i}", "team": f"T{i % 3}"}
            for col in predict_grid.FEATURES:
                row[col] = np.nan
            row.update({
                "quali_pos": float((i + rnd) % per_round + 1),
                "quali_pos_last": (float((i + rnd - 1) % per_round + 1)
                                   if rnd > 1 else np.nan),
                "quali_form_3": rng.rand() * 5,
                "quali_form_season": rng.rand() * 5,
                "fp_best_delta": rng.rand(),
                "fp_race_pace_delta": rng.rand(),
                "fp_laps": float(rng.randint(10, 40)),
                "driver_points_before": float(rng.randint(0, 100)),
                "team_points_before": float(rng.randint(0, 200)),
                "team_id": float(i % 3),
            })
            rows.append(row)
    return pd.DataFrame(rows)


def test_build_features_shifts_quali_history():
    raw = pd.DataFrame({
        "round": [1, 1, 2, 2],
        "event": ["Round 1", "Round 1", "Round 2", "Round 2"],
        "driver_number": ["1", "2", "1", "2"],
        "driver": ["A", "B", "A", "B"],
        "team": ["Team A", "Team A", "Team A", "Team A"],
        "quali_pos": [1.0, 2.0, 3.0, 4.0],
        "quali_delta": [0.0, 0.1, 0.2, 0.3],
        "points": [25.0, 18.0, 25.0, 18.0],
        "fp_best_delta": [0.1, 0.2, 0.3, 0.4],
        "fp_race_pace_delta": [0.5, 0.6, 0.7, 0.8],
        "fp3_best_delta": [np.nan] * 4,
        "fp3_race_pace_delta": [np.nan] * 4,
    })
    features = predict_grid.build_features(raw)
    first = features[features["round"] == 1]
    second = features[features["round"] == 2]
    assert first["quali_pos_last"].isna().all()  # round 1 has no previous quali
    assert list(second["quali_pos_last"]) == [1.0, 2.0]
    assert list(second["driver_points_before"]) == [25.0, 18.0]
    assert features.groupby("team")["team_id"].nunique().eq(1).all()


def test_anchor_value_falls_back_in_order():
    rows = pd.DataFrame({
        "quali_pos_last": [3.0, np.nan, np.nan],
        "quali_form_season": [9.0, 7.0, np.nan],
    })
    anchor = predict_grid.anchor_value(rows)
    assert list(anchor) == [3.0, 7.0, predict_grid.NEUTRAL_POSITION]


def test_usable_features_drops_all_nan_columns():
    used = predict_grid.usable_features(_features_frame(rounds=3))
    assert "fp3_best_delta" in predict_grid.FEATURES  # the synthetic season has it
    assert "fp3_best_delta" not in used  # ... but entirely NaN, so dropped
    assert "quali_pos_last" in used
    assert set(used) <= set(predict_grid.FEATURES)


def test_train_and_predict_anchor_mode():
    features = _features_frame(rounds=4)
    model, train, used, tuned = predict_grid.train_model(features, 4, mode="anchor")
    assert tuned is None
    # the anchor model additionally needs each driver's previous quali result,
    # which round 1 rows never have
    assert sorted(train["round"].unique()) == [2, 3]
    assert train["quali_pos_last"].notna().all()
    assert "sprint_quali_pos" not in used  # all-NaN training column dropped

    predicted = predict_grid.predict_round(model, features, 4, mode="anchor",
                                           use_features=used)
    assert len(predicted) == 10
    assert sorted(predicted["pred_pos"]) == list(range(1, 11))
    assert np.allclose(predicted["pred_score"],
                       predicted["anchor"] + predicted["model_output"])


def test_train_and_predict_direct_mode():
    features = _features_frame(rounds=4)
    model, train, used, _ = predict_grid.train_model(features, 4, mode="direct")
    # the direct model trains on round 1 too — it does not need the anchor
    assert sorted(train["round"].unique()) == [1, 2, 3]
    predicted = predict_grid.predict_round(model, features, 4, mode="direct",
                                           use_features=used)
    assert np.allclose(predicted["pred_score"], predicted["model_output"])
    assert sorted(predicted["pred_pos"]) == list(range(1, 11))


def test_train_model_requires_training_data():
    features = _features_frame(rounds=4)
    with pytest.raises(ValueError):
        predict_grid.train_model(features, target_round=1)


def test_build_features_teammate_h2h_and_experience():
    """The quali head-to-head is the rolling margin against whoever shared
    the garage that round, shifted so the round never sees itself; a
    debutant carries zero rounds of experience."""
    raw = pd.DataFrame({
        "round": [1, 1, 2, 2],
        "event": ["Monaco Grand Prix"] * 4,
        "driver_number": ["1", "2", "1", "2"],
        "driver": ["A", "B", "A", "B"],
        "team": ["Team A", "Team A", "Team A", "Team A"],
        "quali_pos": [1.0, 2.0, 3.0, 4.0],
        "quali_delta": [0.0, 0.1, 0.2, 0.3],
        "points": [25.0, 18.0, 25.0, 18.0],
        "fp_best_delta": [0.1, 0.2, 0.3, 0.4],
        "fp_race_pace_delta": [0.5, 0.6, 0.7, 0.8],
        "fp3_best_delta": [np.nan] * 4,
        "fp3_race_pace_delta": [np.nan] * 4,
    })
    features = predict_grid.build_features(raw)
    by_rd = features.set_index(["round", "driver"])
    assert np.isnan(by_rd.loc[(1, "A"), "h2h_quali_season"])
    # round 2's h2h sees round 1 only: mate quali_pos 2 - own 1 = +1 for A
    assert by_rd.loc[(2, "A"), "h2h_quali_season"] == pytest.approx(1.0)
    assert by_rd.loc[(2, "B"), "h2h_quali_season"] == pytest.approx(-1.0)
    assert by_rd.loc[(1, "A"), "rounds_before"] == 0.0
    assert by_rd.loc[(2, "A"), "rounds_before"] == 1.0
    assert (features["circuit_type_id"] ==
            f1_common.CIRCUIT_TYPE_IDS["street"]).all()


def test_train_model_weights_recent_rounds_higher(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = _features_frame(rounds=4)
    captured = {}
    real = f1_common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(f1_common, "train_or_load", _spy)
    predict_grid.train_model(features, target_round=4, mode="direct")
    weights = captured["weights"]
    assert weights is not None
    assert weights.max() == pytest.approx(1.0)
    assert np.all(np.diff(weights) >= -1e-12)


def test_blend_averages_both_lanes_projections():
    """The blended lane is the element-wise mean of the anchor lane's
    last-quali-anchored projected score and the direct lane's absolute one,
    re-ranked into grid slots (and attached to the final bundle)."""
    features = _features_frame(rounds=4)
    bundle = predict_grid.final_predictions(features, 4, models="both")
    anchor, direct, blend = bundle["anchor"], bundle["direct"], bundle["blend"]
    assert set(blend["driver"]) == set(anchor["driver"])

    expected_score = (anchor.set_index("driver")["pred_score"]
                      + direct.set_index("driver")["pred_score"]) / 2
    blended = blend.set_index("driver")
    assert np.allclose(blended["pred_score"].sort_index(),
                       expected_score.sort_index())
    assert np.allclose(
        blended.sort_values("pred_score")["pred_pos"], np.arange(1, len(blend) + 1))
    assert "blend_pos" in anchor.columns
    assert np.allclose(
        anchor.set_index("driver")["blend_pos"].sort_index(),
        blended["pred_pos"].sort_index())


def test_backtest_records_carry_blend_fields():
    features = _features_frame(rounds=4)
    records = predict_grid.backtest_records(features, min_train_rounds=1, models="both")
    assert records
    for rec in records:
        for field in ("blend_mae", "blend_podium", "blend_pole", "blend_corr",
                      "blend_points", "blend_top1", "blend_train_rounds"):
            assert field in rec
        for lane in ("anchor", "direct", "blend"):  # 10 points a right pole
            assert rec[f"{lane}_points"] == 10 * rec[f"{lane}_pole"]
        assert rec["blend_pole"] in (0, 1)
        assert rec["blend_train_rounds"] <= min(rec["anchor_train_rounds"],
                                                rec["direct_train_rounds"])

    anchor_only = predict_grid.backtest_records(features, 1, models="anchor")
    assert all("blend_mae" not in rec for rec in anchor_only)

    blend_only = predict_grid.backtest_records(features, 1, models="blend")
    assert blend_only
    for rec in blend_only:
        assert "blend_mae" in rec
        assert "anchor_mae" not in rec and "direct_mae" not in rec
        assert rec["persistence_mae"] >= 0  # the shared baseline stays


# --- one-way rules ------------------------------------------------------------

def test_every_feature_has_a_direction_or_is_free_on_purpose():
    free = {"fp_laps", "fp3_laps", "sprint_gain", "rounds_before", "circuit_type_id", "team_id"}
    for rules in predict_grid.ONE_WAY.values():
        assert set(predict_grid.FEATURES) - set(rules) == free
        assert set(rules) <= set(predict_grid.FEATURES)
        assert set(rules.values()) == {1, -1}


@pytest.mark.parametrize("mode, last", [("anchor", -1), ("direct", 1)])
def test_train_model_applies_the_rules_to_the_columns_it_uses(mode, last):
    model, _, used, _ = predict_grid.train_model(_features_frame(rounds=4), 4, mode=mode)
    directions = dict(zip(used, model.monotonic_cst, strict=True))
    assert directions["quali_pos_last"] == last
    assert directions["fp_best_delta"] == directions["quali_form_season"] == 1
    assert directions["team_points_before"] == -1
    assert directions["team_id"] == directions["fp_laps"] == 0
