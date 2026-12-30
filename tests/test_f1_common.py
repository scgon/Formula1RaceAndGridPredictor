"""Offline unit tests for pipelines/f1_common.py — verbosity gating,
UTC/schedule helpers, quali-lap extraction, the model factory, the
hyperparameter tuner, the fitted-model cache
(train_or_load), permutation importance and the season CSV cache.
Nothing here touches the network: collect_season runs against synthetic
schedules and stub loaders with DATA_DIR pointed at a tmp_path."""

import argparse
from datetime import timedelta

import joblib
import numpy as np
import pandas as pd
import pytest
from fastf1.exceptions import RateLimitExceededError
from requests.exceptions import ConnectionError as RequestConnectionError
from sklearn.ensemble import HistGradientBoostingRegressor

import f1_common


# --- verbosity ---------------------------------------------------------------

def test_vprint_gated_on_verbosity(monkeypatch, capsys):
    monkeypatch.setattr(f1_common, "VERBOSITY", 1)
    f1_common.vprint(1, "at level")
    f1_common.vprint(2, "beyond")
    out = capsys.readouterr().out
    assert "at level" in out
    assert "beyond" not in out

    monkeypatch.setattr(f1_common, "VERBOSITY", 0)
    f1_common.vprint(1, "never")
    assert "never" not in capsys.readouterr().out

    monkeypatch.setattr(f1_common, "VERBOSITY", 2)
    f1_common.vprint(2, "verbose level")
    assert "verbose level" in capsys.readouterr().out


def test_verbosity_flags_map_to_levels(monkeypatch):
    monkeypatch.setattr(f1_common, "VERBOSITY", 9)

    def level(argv):
        parser = argparse.ArgumentParser()
        f1_common.add_verbosity_args(parser)
        f1_common.apply_verbosity(parser.parse_args(argv))
        return f1_common.VERBOSITY

    assert level([]) == 1
    assert level(["-q"]) == 0
    assert level(["--quiet"]) == 0
    assert level(["-v"]) == 2
    assert level(["--verbose"]) == 2


def test_verbosity_flags_are_mutually_exclusive():
    parser = argparse.ArgumentParser()
    f1_common.add_verbosity_args(parser)
    with pytest.raises(SystemExit):
        parser.parse_args(["-q", "-v"])


# --- small helpers -----------------------------------------------------------

def test_format_params():
    assert f1_common.format_params({}) == ""
    assert f1_common.format_params({"learning_rate": 0.08}) == "learning_rate=0.08"
    assert f1_common.format_params({"a": 1, "b": 2}) == "a=1, b=2"


def test_rank_corr():
    assert f1_common.rank_corr([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert f1_common.rank_corr([3, 2, 1], [10, 20, 30]) == pytest.approx(-1.0)
    assert np.isnan(f1_common.rank_corr([5, 5, 5], [1, 2, 3]))


# --- circuit types -------------------------------------------------------------

def test_normalise_event_folds_era_aliases():
    assert f1_common.normalise_event("Mexico City Grand Prix") == "mexico city"
    assert f1_common.normalise_event("Mexican Grand Prix") == "mexico city"
    assert f1_common.normalise_event("São Paulo Grand Prix") == "sao paulo"
    assert f1_common.normalise_event("70th Anniversary Grand Prix") == "british"


def test_circuit_type_ids_are_fixed_per_venue():
    street = f1_common.CIRCUIT_TYPE_IDS["street"]
    power = f1_common.CIRCUIT_TYPE_IDS["power"]
    technical = f1_common.CIRCUIT_TYPE_IDS["technical"]
    balanced = f1_common.CIRCUIT_TYPE_IDS["balanced"]
    assert f1_common.circuit_type_id("Monaco Grand Prix") == street
    assert f1_common.circuit_type_id("Italian Grand Prix") == power
    assert f1_common.circuit_type_id("Hungarian Grand Prix") == technical
    assert f1_common.circuit_type_id("British Grand Prix") == balanced
    # era aliases resolve to the same venue
    assert f1_common.circuit_type_id("Styrian Grand Prix") == \
        f1_common.circuit_type_id("Austrian Grand Prix")
    # an unknown (or future) event keeps the balanced default instead of NaN
    assert f1_common.circuit_type_id("Madrid Grand Prix") == balanced


# --- teammate head-to-head -------------------------------------------------------

def test_teammate_value_exchanges_within_two_driver_pairs():
    df = pd.DataFrame({
        "round": [1, 1, 2, 2, 3],
        "team": ["T", "T", "T", "T", "T"],
        "finish": [1.0, 2.0, 3.0, 4.0, 5.0],
    })
    mate = f1_common.teammate_value(df, "finish")
    assert mate.iloc[:4].tolist() == [2.0, 1.0, 4.0, 3.0]
    assert np.isnan(mate.iloc[4])  # a solo entry has no teammate


def test_teammate_value_keys_scoped_across_seasons():
    df = pd.DataFrame({
        "season": [2024, 2024, 2025, 2025],
        "round": [1, 1, 1, 1],
        "team": ["T", "T", "T", "T"],
        "finish": [1.0, 2.0, 3.0, 4.0],
    })
    mate = f1_common.teammate_value(df, "finish", keys=("season", "round"))
    assert list(mate) == [2.0, 1.0, 4.0, 3.0]


# --- recency weighting -----------------------------------------------------------

def test_recency_sample_weights_decay_by_round_distance():
    rounds = np.array([1, 1, 2, 2, 3])
    weights = f1_common.recency_sample_weights(rounds, half_life=1.0)
    # same round -> same weight; the newest round weighs 1.0 and each
    # distinct round of age halves it
    assert weights[0] == weights[1] == pytest.approx(0.25)
    assert weights[2] == pytest.approx(0.5)
    assert weights[4] == pytest.approx(1.0)
    assert np.all(np.diff(weights) >= -1e-12)  # non-decreasing along rounds


def test_recency_sample_weights_single_round_is_all_ones():
    assert np.allclose(f1_common.recency_sample_weights(np.full(5, 7)), 1.0)


def test_recency_sample_weights_default_half_life_is_a_constant():
    rounds = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
    assert f1_common.recency_sample_weights(rounds)[-1] == pytest.approx(1.0)
    assert f1_common.recency_sample_weights(rounds)[0] == pytest.approx(
        0.5 ** (10 / f1_common.RECENCY_HALF_LIFE_ROUNDS))


# --- tuning and importance -------------------------------------------------------


def test_blend_scores_is_the_nan_aware_mean():
    """blend_scores averages two lanes' projections element-wise; a missing
    value in one lane keeps the other lane's value (the blend never loses an
    entrant one lane can still project)."""
    blended = f1_common.blend_scores([2.0, 4.0, 6.0], [4.0, 4.0, np.nan])
    assert blended[0] == pytest.approx(3.0)
    assert blended[1] == pytest.approx(4.0)
    assert blended[2] == pytest.approx(6.0)  # the direct lane had no value
    assert np.isnan(f1_common.blend_scores([np.nan], [np.nan])[0])


def test_make_model_profiles():
    model = f1_common.make_model(categorical_features=[3])
    assert isinstance(model, HistGradientBoostingRegressor)
    assert model.random_state == 42
    assert model.categorical_features == [3]
    for key, value in f1_common.FAST_PARAMS.items():
        assert getattr(model, key) == value

    tuned = f1_common.make_model([3], profile="optimized",
                                 tuned_params={"learning_rate": 0.2, "max_iter": 400})
    assert tuned.learning_rate == 0.2
    assert tuned.max_iter == 400

    with pytest.raises(ValueError):
        f1_common.make_model([], profile="turbo")


# --- UTC/session helpers -------------------------------------------------------

def test_utc_now_is_naive_utc():
    now = f1_common.utc_now()
    assert now.tzinfo is None


def test_session_utc_finds_the_named_session():
    row = pd.Series({
        "Session1": "Practice 1", "Session1DateUtc": "2026-03-06 11:30:00",
        "Session2": "Qualifying", "Session2DateUtc": "2026-03-07 15:00:00",
        "Session3": "Race", "Session3DateUtc": "2026-03-08 14:00:00",
    })
    assert f1_common.session_utc(row, "Race") == pd.Timestamp("2026-03-08 14:00:00")
    assert f1_common.session_utc(row, "Qualifying") == pd.Timestamp("2026-03-07 15:00:00")
    assert f1_common.session_utc(row, "Practice 3") is None


def test_session_utc_handles_missing_and_nan_dates():
    assert f1_common.session_utc(pd.Series(dtype=object), "Race") is None
    row = pd.Series({"Session1": "Race", "Session1DateUtc": pd.NaT})
    assert f1_common.session_utc(row, "Race") is None


def _schedule_row(rn, name, race_utc):
    return {"RoundNumber": rn, "EventName": name,
            "Session1": "Race", "Session1DateUtc": race_utc}


def test_completed_rounds_respects_the_three_hour_buffer():
    now = f1_common.utc_now()
    schedule = pd.DataFrame([
        _schedule_row(1, "Long ago", now - timedelta(days=7)),
        _schedule_row(2, "Just started", now - timedelta(hours=1)),
        _schedule_row(3, "Still ahead", now + timedelta(days=7)),
    ])
    assert f1_common.completed_rounds(schedule) == [(1, "Long ago")]


# --- qualifying-lap extraction -------------------------------------------------

def _quali_results():
    return pd.DataFrame({
        "Q1": [pd.Timedelta("90.5s"), pd.Timedelta("91s"),
               pd.Timedelta("88s"), pd.NaT],
        "Q2": [pd.Timedelta("89.5s"), pd.NaT, pd.Timedelta("87.5s"), pd.NaT],
        "Q3": [pd.Timedelta("89s"), pd.NaT, pd.NaT, pd.NaT],
    }, index=["1", "44", "16", "99"])


def test_best_quali_seconds():
    qres = _quali_results()
    assert f1_common.best_quali_seconds(qres, "1") == pytest.approx(89.0)
    assert f1_common.best_quali_seconds(qres, "44") == pytest.approx(91.0)  # Q1 only
    assert np.isnan(f1_common.best_quali_seconds(qres, "10"))  # not on the grid
    assert np.isnan(f1_common.best_quali_seconds(qres, "99"))  # all sectors missing


def test_pole_seconds():
    assert f1_common.pole_seconds(_quali_results()) == pytest.approx(87.5)


# --- tuning and importance -------------------------------------------------------

def _synthetic_training_set(rounds=6, per_round=30, seed=0):
    rng = np.random.RandomState(seed)
    rounds_col = np.repeat(np.arange(1, rounds + 1), per_round)
    X = rng.rand(len(rounds_col), 4)
    y = 2 * X[:, 0] - X[:, 1] + rng.rand(len(rounds_col)) * 0.1
    return X, y, rounds_col


def test_tune_hyperparameters_needs_two_rounds():
    rng = np.random.RandomState(0)
    assert f1_common.tune_hyperparameters(rng.rand(20, 4), rng.rand(20),
                                           np.ones(20)) is None


def test_tune_hyperparameters_is_deterministic():
    X, y, rounds = _synthetic_training_set()
    first = f1_common.tune_hyperparameters(X, y, rounds, n_iter=3)
    second = f1_common.tune_hyperparameters(X, y, rounds, n_iter=3)
    assert first == second
    assert first is None or set(first) == set(f1_common.TUNED_SEARCH_SPACE)


def test_tune_hyperparameters_returns_params_without_improvement_margin(monkeypatch):
    # with no required margin, the search always adopts its best candidate
    # (the fast values themselves at worst — they are always a candidate)
    monkeypatch.setattr(f1_common, "TUNE_MIN_IMPROVEMENT", 0.0)
    X, y, rounds = _synthetic_training_set(rounds=4, seed=3)
    picked = f1_common.tune_hyperparameters(X, y, rounds, n_iter=3)
    assert isinstance(picked, dict)
    assert set(picked) == set(f1_common.TUNED_SEARCH_SPACE)


def test_importance_scores_dataframe():
    rng = np.random.RandomState(7)
    X = rng.rand(120, 3)
    y = 3 * X[:, 0] + rng.rand(120) * 0.1
    model = HistGradientBoostingRegressor(random_state=0).fit(X, y)
    frame = f1_common.importance_scores(model, ["alpha", "beta", "gamma"], X, y,
                                        n_repeats=2)
    assert list(frame.columns) == ["feature", "importance", "std"]
    assert len(frame) == 3
    assert list(frame["feature"]).count("alpha") == 1
    # ordered descending, with the informative feature on top
    assert frame["importance"].iloc[0] == frame["importance"].max()
    assert frame["feature"].iloc[0] == "alpha"


# --- fitted-model cache ---------------------------------------------------------

def test_model_cache_flags_map_to_enabled_state(monkeypatch):
    monkeypatch.setattr(f1_common, "MODEL_CACHE", False)

    def state(argv):
        parser = argparse.ArgumentParser()
        f1_common.add_model_cache_args(parser)
        f1_common.apply_model_cache(parser.parse_args(argv))
        return f1_common.MODEL_CACHE

    assert state([]) is True  # reusing fitted models is the default
    assert state(["--no-model-cache"]) is False


def test_train_or_load_fits_and_caches_under_fast_profile(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    X, y, rounds = _synthetic_training_set()
    model, tuned = f1_common.train_or_load("race:gain", X, y, rounds)
    assert isinstance(model, HistGradientBoostingRegressor)
    assert tuned is None  # fast profile: fixed hyperparameters
    assert model.n_iter_ > 0  # fitted
    assert len(list((tmp_path / "models").glob("*.joblib"))) == 1


def test_train_or_load_reuses_the_cached_model_without_refitting(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    X, y, rounds = _synthetic_training_set()
    fits = []
    original = HistGradientBoostingRegressor.fit

    def _counting_fit(self, X, y):
        fits.append(1)
        return original(self, X, y)

    monkeypatch.setattr(HistGradientBoostingRegressor, "fit", _counting_fit)
    first, _ = f1_common.train_or_load("race:gain", X, y, rounds)
    assert len(fits) == 1
    second, _ = f1_common.train_or_load("race:gain", X, y, rounds)
    assert len(fits) == 1  # identical re-run: served from the cache
    assert np.allclose(first.predict(X), second.predict(X))


def test_train_or_load_with_cache_disabled_retrains(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    monkeypatch.setattr(f1_common, "MODEL_CACHE", False)
    X, y, rounds = _synthetic_training_set()
    fits = []
    original = HistGradientBoostingRegressor.fit

    def _counting_fit(self, X, y):
        fits.append(1)
        return original(self, X, y)

    monkeypatch.setattr(HistGradientBoostingRegressor, "fit", _counting_fit)
    f1_common.train_or_load("race:gain", X, y, rounds)
    f1_common.train_or_load("race:gain", X, y, rounds)
    assert len(fits) == 2
    assert not (tmp_path / "models").exists()  # nothing stored while disabled


def test_train_or_load_cache_keys_separate_lanes_and_data(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    X, y, rounds = _synthetic_training_set()
    f1_common.train_or_load("race:gain", X, y, rounds)
    f1_common.train_or_load("race:direct", X, y, rounds)  # different lane
    f1_common.train_or_load("race:gain", X, y + 1.0, rounds)  # different data
    assert len(list((tmp_path / "models").glob("*.joblib"))) == 3


def test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    X, y, rounds = _synthetic_training_set()
    calls = []
    real_tuner = f1_common.tune_hyperparameters

    def _spying_tuner(X, y, rounds, **kwargs):
        calls.append(1)
        return real_tuner(X, y, rounds, **kwargs)

    monkeypatch.setattr(f1_common, "tune_hyperparameters", _spying_tuner)
    first_model, first_tuned = f1_common.train_or_load(
        "race:gain", X, y, rounds, profile="optimized")
    assert len(calls) == 1
    assert first_tuned is None or set(first_tuned) == set(f1_common.TUNED_SEARCH_SPACE)
    second_model, second_tuned = f1_common.train_or_load(
        "race:gain", X, y, rounds, profile="optimized")
    assert len(calls) == 1  # the hyperparameter search is skipped on a hit
    assert second_tuned == first_tuned
    assert np.allclose(first_model.predict(X), second_model.predict(X))


def test_train_or_load_sample_weight_changes_key_and_reaches_the_fit(monkeypatch, tmp_path):
    """Recency weights are part of the fitted-model cache key (different
    weights -> a different entry) and are handed to the estimator fit."""
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    X, y, rounds = _synthetic_training_set(rounds=4)
    weights = np.linspace(0.5, 1.0, len(y))

    received = []
    original = HistGradientBoostingRegressor.fit

    def _recording_fit(self, X, y, sample_weight=None):
        received.append(sample_weight)
        return original(self, X, y, sample_weight=sample_weight)

    monkeypatch.setattr(HistGradientBoostingRegressor, "fit", _recording_fit)
    f1_common.train_or_load("race:gain", X, y, rounds, sample_weight=weights)
    f1_common.train_or_load("race:gain", X, y, rounds, sample_weight=weights)
    assert len(received) == 1  # second identical call served from the cache
    assert np.allclose(received[0], weights)
    f1_common.train_or_load("race:gain", X, y, rounds, sample_weight=weights * 2)
    assert len(received) == 2  # different weights -> different key -> refit
    assert len(list((tmp_path / "models").glob("*.joblib"))) == 2


def test_one_way_follows_the_columns():
    rules = {"grid": 1, "points": -1}
    assert f1_common.one_way(["points", "laps", "grid"], rules) == [-1, 0, 1]
    assert f1_common.one_way(["laps"], rules) is None


def test_train_or_load_rules_reach_the_tuner_and_the_fit_and_the_key(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    monkeypatch.setattr(f1_common, "TUNE_N_ITER", 2)
    X, y, rounds = _synthetic_training_set(rounds=4)
    rules = [1] + [0] * (X.shape[1] - 1)
    fitted = []
    original = HistGradientBoostingRegressor.fit

    def _recording_fit(self, X, y, sample_weight=None):
        fitted.append(self.monotonic_cst)
        return original(self, X, y, sample_weight=sample_weight)

    monkeypatch.setattr(HistGradientBoostingRegressor, "fit", _recording_fit)
    f1_common.train_or_load("grid:direct", X, y, rounds, profile="optimized", monotonic=rules)
    assert len(fitted) > 1 and all(used == rules for used in fitted)
    fitted.clear()
    f1_common.train_or_load("grid:direct", X, y, rounds, profile="optimized")
    assert fitted and all(used is None for used in fitted)


def test_tune_hyperparameters_accepts_sample_weights():
    X, y, rounds = _synthetic_training_set(rounds=4, seed=3)
    weights = f1_common.recency_sample_weights(rounds)
    first = f1_common.tune_hyperparameters(X, y, rounds, n_iter=3,
                                           sample_weight=weights)
    second = f1_common.tune_hyperparameters(X, y, rounds, n_iter=3,
                                            sample_weight=weights)
    assert first == second
    assert first is None or set(first) == set(f1_common.TUNED_SEARCH_SPACE)


def test_train_or_load_survives_a_corrupt_cache_entry(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", tmp_path / "models")
    monkeypatch.setattr(f1_common, "_model_cache_key", lambda *args: "poisoned")
    cache_dir = tmp_path / "models"
    cache_dir.mkdir()
    (cache_dir / "poisoned.joblib").write_bytes(b"not a joblib file")
    X, y, rounds = _synthetic_training_set()
    model, _tuned = f1_common.train_or_load("race:gain", X, y, rounds)
    assert model.n_iter_ > 0  # corrupt entry: retrained, not crashed
    # a loadable but wrongly-shaped entry is a miss too
    joblib.dump("nonsense", cache_dir / "poisoned.joblib")
    f1_common.train_or_load("race:gain", X, y, rounds)
    entry = joblib.load(cache_dir / "poisoned.joblib")
    assert set(entry) == {"model", "tuned"}  # replaced by the real entry


def test_train_or_load_ignores_an_unwritable_cache_dir(monkeypatch, tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("a regular file")
    monkeypatch.setattr(f1_common, "MODEL_CACHE_DIR", blocker / "models")
    X, y, rounds = _synthetic_training_set()
    model, _tuned = f1_common.train_or_load("race:gain", X, y, rounds)
    assert model.n_iter_ > 0  # the cache must never fail a run


# --- the season CSV cache ---------------------------------------------------------

REQUIRED = ["round", "driver_number", "driver", "finish"]


def _loader_frame(rn):
    return pd.DataFrame({
        "round": [rn, rn], "driver_number": ["1", "2"], "driver": ["A", "B"],
        "finish": [1.0, 2.0],
    })


def test_collect_season_reuses_cached_rounds_and_appends_new_ones(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([
        _schedule_row(1, "One", now - timedelta(days=14)),
        _schedule_row(2, "Two", now - timedelta(days=7)),
    ])
    pd.DataFrame({
        "round": [1, 1], "driver_number": ["1", "2"], "driver": ["A", "B"],
        "finish": [2.0, 1.0], "stale_extra": ["x", "y"],
    }).to_csv(tmp_path / "season_2020.csv", index=False)

    calls = []

    def _load(year, rn, name):
        calls.append((year, rn, name))
        return _loader_frame(rn)

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_load)

    assert calls == [(2020, 2, "Two")]  # round 1 came from the cached CSV
    assert sorted(data["round"].unique()) == [1, 2]
    assert len(data) == 4  # both rounds, no duplicates
    saved = pd.read_csv(tmp_path / "season_2020.csv")
    assert sorted(saved["round"].unique()) == [1, 2]


def test_collect_season_skips_rounds_without_classified_results(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([_schedule_row(1, "One", now - timedelta(days=7))])

    def _empty(year, rn, name):
        frame = _loader_frame(rn)
        frame["finish"] = np.nan  # race still in progress, nothing classified
        return frame

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_empty)
    assert data.empty
    assert not (tmp_path / "season_2020.csv").exists()  # nothing worth saving


def test_collect_season_with_nothing_completed(monkeypatch, tmp_path):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    future = pd.DataFrame([_schedule_row(1, "Later",
                                         f1_common.utc_now() + timedelta(days=7))])

    def _boom(*args):
        raise AssertionError("load_round must not be called for future rounds")

    data = f1_common.collect_season(
        2020, future, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_boom)
    assert data.empty
    assert list(data.columns) == REQUIRED


def test_collect_season_stops_soft_on_the_rate_limit(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([
        _schedule_row(1, "One", now - timedelta(days=14)),
        _schedule_row(2, "Two", now - timedelta(days=7)),
    ])
    calls = []

    def _limited(year, rn, name):
        calls.append(rn)
        raise RateLimitExceededError("rate limit reached")

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_limited)
    assert calls == [1]  # the first hit stops the crawl instead of retrying
    assert data.empty
    assert "rate limit" in capsys.readouterr().out.lower()


@pytest.mark.parametrize("failure", [
    f1_common.ErgastError("bad gateway"),
    RequestConnectionError("connection dropped"),
])
def test_collect_season_retries_transient_load_failures(
    monkeypatch, tmp_path, capsys, failure
):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    monkeypatch.setattr(f1_common, "TRANSIENT_LOAD_RETRY_SECS", 0)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([_schedule_row(1, "One", now - timedelta(days=7))])
    calls = 0

    def _flaky(year, rn, name):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise failure
        return _loader_frame(rn)

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_flaky)

    assert calls == 2
    assert sorted(data["round"].unique()) == [1]
    assert "retrying round" in capsys.readouterr().out


def _collect_failing(monkeypatch, tmp_path, failure, rounds=2):
    """(load calls, sleeps) of a collection in which every load fails."""
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    sleeps, calls = [], []
    monkeypatch.setattr(f1_common.time, "sleep", sleeps.append)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([_schedule_row(rn, f"R{rn}", now - timedelta(days=30 - rn))
                             for rn in range(1, rounds + 1)])

    def _fail(year, rn, name):
        calls.append(rn)
        raise failure

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_fail)
    assert data.empty
    return calls, sleeps


def test_collect_season_does_not_retry_unavailable_data(monkeypatch, tmp_path, capsys):
    calls, sleeps = _collect_failing(
        monkeypatch, tmp_path, f1_common.DataNotLoadedError("login required"))
    assert calls == [1, 2]  # each round tried once, the next one still runs
    assert sleeps == []
    assert "data not available" in capsys.readouterr().out


def test_collect_season_caps_the_total_backoff(monkeypatch, tmp_path):
    calls, sleeps = _collect_failing(
        monkeypatch, tmp_path, RequestConnectionError("down"), rounds=4)
    assert sleeps[:4] == [30, 60, 120, 240]  # exponential from the base delay
    assert sum(sleeps) <= f1_common.TRANSIENT_LOAD_MAX_TOTAL_WAIT_SECS
    assert set(calls) == {1, 2, 3, 4}  # every round still gets its attempt


def test_season_team_colors_only_tries_the_latest_rounds(monkeypatch):
    now = f1_common.utc_now()
    schedule = pd.DataFrame([_schedule_row(rn, f"R{rn}", now - timedelta(days=30 - rn))
                             for rn in range(1, 11)])
    tried = []

    def _unavailable(year, rn, session):
        tried.append(rn)
        raise f1_common.DataNotLoadedError("login required")

    monkeypatch.setattr(f1_common.fastf1, "get_session", _unavailable)
    assert f1_common.season_team_colors(2020, schedule) == {}
    assert tried == [10, 9, 8]


def test_collect_season_refetches_an_incomplete_cached_round(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([
        _schedule_row(1, "One", now - timedelta(days=14)),
        _schedule_row(2, "Two", now - timedelta(days=7)),
    ])
    # round 1 was fetched while the provider still lagged: race results are
    # in, the grid the gain model anchors to is not
    pd.DataFrame({
        "round": [1, 1, 2, 2], "driver_number": ["1", "2", "1", "2"],
        "driver": ["A", "B", "A", "B"], "finish": [1.0, 2.0, 2.0, 1.0],
        "grid": [np.nan, np.nan, 1.0, 2.0],
    }).to_csv(tmp_path / "season_2020.csv", index=False)

    calls = []

    def _load(year, rn, name):
        calls.append(rn)
        frame = _loader_frame(rn)
        frame["grid"] = [1.0, 2.0] if rn == 1 else [2.0, 1.0]
        return frame

    def _stale(cached):
        grouped = cached.groupby("round")["grid"].apply(lambda s: s.notna().any())
        return sorted(int(rn) for rn in grouped[~grouped].index)

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_load,
        stale_rounds=_stale)

    assert calls == [1]  # only the grid-less cached round is re-fetched
    assert sorted(data["round"].unique()) == [1, 2]
    assert len(data) == 4  # the re-fetched rows replaced the cached ones
    assert data.loc[data["round"] == 1, "grid"].notna().all()
    assert "re-fetching 1 incomplete" in capsys.readouterr().out


def test_collect_season_keeps_cached_rows_when_the_refetch_fails(
        monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    now = f1_common.utc_now()
    schedule = pd.DataFrame([_schedule_row(1, "One", now - timedelta(days=7))])
    pd.DataFrame({
        "round": [1, 1], "driver_number": ["1", "2"], "driver": ["A", "B"],
        "finish": [1.0, 2.0], "grid": [np.nan, np.nan],
    }).to_csv(tmp_path / "season_2020.csv", index=False)

    def _boom(year, rn, name):
        raise RateLimitExceededError("rate limit reached")

    def _stale(cached):
        return [1]

    data = f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=_boom,
        stale_rounds=_stale)

    # fail-soft: the incomplete cached rows survive the failed re-fetch
    assert sorted(data["round"].unique()) == [1]
    assert len(data) == 2
    saved = pd.read_csv(tmp_path / "season_2020.csv")
    assert len(saved) == 2


def _recheck(monkeypatch, tmp_path, load):
    """collect_season over one complete saved round that is checked again."""
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    schedule = pd.DataFrame([_schedule_row(1, "One", f1_common.utc_now() - timedelta(days=7))])
    pd.DataFrame({
        "round": [1, 1], "driver_number": ["1", "2"], "driver": ["A", "B"],
        "finish": [1.0, 2.0], "fp_best_delta": [0.0, 0.5],
    }).to_csv(tmp_path / "season_2020.csv", index=False)
    return f1_common.collect_season(
        2020, schedule, filename="season_{year}.csv",
        required_columns=REQUIRED, result_column="finish", load_round=load,
        recheck_rounds=[1])


def test_collect_season_rechecks_saved_rounds(monkeypatch, tmp_path):
    def _penalised(year, rn, name):
        frame = _loader_frame(rn)
        frame["finish"] = [2.0, 1.0]
        frame["fp_best_delta"] = np.nan  # practice is no longer available
        return frame

    data = _recheck(monkeypatch, tmp_path, _penalised)
    assert data["finish"].tolist() == [2.0, 1.0]
    assert data["fp_best_delta"].tolist() == [0.0, 0.5]  # not erased
    assert pd.read_csv(tmp_path / "season_2020.csv")["finish"].tolist() == [2.0, 1.0]


def test_collect_season_keeps_saved_rows_when_the_recheck_fails(monkeypatch, tmp_path):
    def _down(year, rn, name):
        raise f1_common.DataNotLoadedError("nothing published")

    assert _recheck(monkeypatch, tmp_path, _down)["finish"].tolist() == [1.0, 2.0]
