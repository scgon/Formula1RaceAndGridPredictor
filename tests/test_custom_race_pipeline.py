"""Offline unit tests for pipelines/predict_custom_race.py: the teammate
head-to-head and experience features over the cross-season frame, the fixed
circuit-type encoding, and the recency-weighted training fits."""

import numpy as np
import pandas as pd
import pytest

import f1_common
import predict_custom_race


RACE_CSV_COLUMNS = [
    "round", "event", "driver_number", "driver", "team", "grid", "quali_time",
    "finish", "points", "status", "fp_race_pace_delta", "fp_best_delta",
    "fp_laps", "sprint_quali_pos", "sprint_finish", "sprint_gain", "quali_delta",
]


def _season(year, rounds=3, drivers=("AAA", "BBB", "CCC", "DDD")):
    rows = []
    for rnd in range(1, rounds + 1):
        for i, driver in enumerate(drivers):
            rows.append({
                "round": rnd, "event": f"GP {rnd}", "driver_number": str(i + 1),
                "driver": driver, "team": "T1" if i < 2 else "T2",
                "grid": float(i + 1), "quali_time": 60.0 + i,
                "finish": float((rnd + i) % len(drivers) + 1),
                "points": 25.0 - 7 * i, "status": "Finished",
                "fp_race_pace_delta": 0.1 * i, "fp_best_delta": 0.1 * i,
                "fp_laps": 20.0, "sprint_quali_pos": np.nan,
                "sprint_finish": np.nan, "sprint_gain": np.nan,
                "quali_delta": 0.2 * i,
            })
    frame = pd.DataFrame(rows, columns=RACE_CSV_COLUMNS)
    frame["season"] = year
    return frame


def test_build_features_teammate_h2h_experience_and_circuit():
    features = predict_custom_race.build_features(_season(2024))
    by_rd = features.set_index(["season", "round", "driver"])
    assert np.isnan(by_rd.loc[(2024, 1, "AAA"), "h2h_race_season"])
    # round 2's h2h sees round 1 only: mate finish - own finish
    mate = by_rd.loc[(2024, 1, "BBB"), "finish"]
    own = by_rd.loc[(2024, 1, "AAA"), "finish"]
    assert by_rd.loc[(2024, 2, "AAA"), "h2h_race_season"] == pytest.approx(mate - own)
    assert by_rd.loc[(2024, 2, "BBB"), "h2h_race_season"] == pytest.approx(own - mate)
    assert by_rd.loc[(2024, 1, "AAA"), "rounds_before"] == 0.0
    assert by_rd.loc[(2024, 3, "AAA"), "rounds_before"] == 2.0
    # fixed categorical encoding, identical across seasons
    assert (features["circuit_type_id"] ==
            f1_common.CIRCUIT_TYPE_IDS["balanced"]).all()


def test_h2h_stays_within_a_season():
    """The driver_key history never crosses a season boundary, so a
    driver's season-1 results cannot inform his season-2 h2h."""
    features = predict_custom_race.build_features(
        pd.concat([_season(2024), _season(2025)], ignore_index=True))
    by_rd = features.set_index(["season", "round", "driver"])
    assert np.isnan(by_rd.loc[(2025, 1, "AAA"), "h2h_race_season"])
    assert by_rd.loc[(2025, 1, "AAA"), "rounds_before"] == 0.0


def test_train_model_weights_recent_rounds_across_the_pool(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = predict_custom_race.build_features(
        pd.concat([_season(2024), _season(2025)], ignore_index=True))
    captured = {}
    real = f1_common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(f1_common, "train_or_load", _spy)
    predict_custom_race.train_model(features, 2025, 3, "gain")
    weights = captured["weights"]
    assert weights is not None
    assert weights.max() == pytest.approx(1.0)  # the newest pooled round
    # 2024's rounds weigh less than 2025's (season-unique round keys)
    train = features[features["round_key"] < 2025 * 1000 + 3]
    oldest = weights[train["season"].to_numpy() == 2024]
    newest = weights[train["season"].to_numpy() == 2025]
    assert oldest.max() < newest.min()
