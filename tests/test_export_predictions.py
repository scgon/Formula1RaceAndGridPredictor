"""Offline tests for scripts/export_predictions.py on a synthetic season:
strict JSON output, the latest/next index and the no-grid (prequali) shape."""

import json

import numpy as np
import pandas as pd
import pytest

import export_predictions
import f1_common
import predict_race

NOW = pd.Timestamp("2030-06-01")
ROUNDS = 7  # completed; round 8 is the upcoming one


def _strict_load(path):
    def reject(token):
        raise AssertionError(f"{token} is not valid JSON")
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject)


def _weekend(rnd, drivers=10):
    rng = np.random.RandomState(rnd)
    rows = [{"round": rnd, "event": f"Event {rnd}", "driver_number": str(i + 1),
             "driver": f"D{i:02d}", "team": f"Team {i // 2}", "grid": float(i + 1),
             "quali_time": 80.0 + 0.1 * i, "quali_delta": 0.1 * i, "finish": float(finish),
             "points": float(max(0, 11 - finish)), "status": "Finished"}
            for i, finish in enumerate(rng.permutation(drivers) + 1)]
    frame = pd.DataFrame(rows).reindex(columns=[*predict_race.RAW_COLUMNS, "quali_delta"])
    return frame


@pytest.fixture
def season(monkeypatch):
    """Seven completed rounds plus an upcoming eighth, no network."""
    data = pd.concat([_weekend(r) for r in range(1, ROUNDS + 1)], ignore_index=True)
    data.loc[(data["round"] == ROUNDS) & (data["driver"] == "D09"), ["finish", "status"]] = [
        np.nan, "Did not start"]
    schedule = pd.DataFrame([{"RoundNumber": r, "EventName": f"Event {r}",
                              "race": NOW + pd.Timedelta(days=7 * (r - ROUNDS) - 1)}
                             for r in range(1, ROUNDS + 2)])

    def session_utc(row, name):
        return row["race"] - (pd.Timedelta(days=1) if name != "Race" else pd.Timedelta(0))

    for module in (f1_common, predict_race):
        monkeypatch.setattr(module, "utc_now", lambda: NOW)
        monkeypatch.setattr(module, "session_utc", session_utc)
    monkeypatch.setattr(export_predictions, "load_season", lambda year: (2030, schedule, data))

    def upcoming(year, rnd, event, fallback):
        frame = _weekend(rnd)
        frame[["grid", "quali_time", "quali_delta", "finish"]] = np.nan
        frame[["points", "status"]] = [0.0, ""]
        return frame

    monkeypatch.setattr(predict_race, "load_upcoming_round_prequali", upcoming)
    return schedule


def test_clean_makes_values_json_safe():
    assert export_predictions.clean(
        {"a": np.float64("nan"), "b": np.int64(3), "c": [float("inf"), 1.23456789, pd.NA], 4: "x"}
    ) == {"a": None, "b": 3, "c": [None, 1.2346, None], "4": "x"}


def test_exports_latest_and_next(season, tmp_path):
    index = export_predictions.export_race(tmp_path)
    assert _strict_load(tmp_path / "race" / "index.json") == index
    assert (index["latest"], index["next"]) == ("2030-07.json", "2030-08.json")

    latest = _strict_load(tmp_path / "race" / index["latest"])
    assert (latest["mode"], latest["lanes"]) == ("post", ["gain", "direct", "blend"])
    assert len(latest["drivers"]) == 10
    for lane in latest["lanes"]:
        assert sorted(d["predictions"][lane]["position"] for d in latest["drivers"]) == list(range(1, 11))
    absent = next(d for d in latest["drivers"] if d["driver"] == "D09")
    assert (absent["finish"], absent["status"]) == (None, "Did not start")
    assert [r["round"] for r in latest["backtest"]["rounds"]] == [6, 7]
    maes = [r["blend_mae"] for r in latest["backtest"]["rounds"]]
    assert latest["backtest"]["summary"]["blend"]["mae"] == pytest.approx(np.mean(maes), abs=1e-4)

    upcoming = _strict_load(tmp_path / "race" / index["next"])
    assert (upcoming["mode"], upcoming["lanes"]) == ("prequali", ["direct"])
    assert upcoming["actual_podium"] is None
    assert all(d["grid"] is None and d["finish"] is None for d in upcoming["drivers"])
    assert not list(tmp_path.rglob("*.tmp"))


def test_unchanged_data_gives_identical_files(season, tmp_path):
    for name in ("a", "b"):
        export_predictions.export_race(tmp_path / name)
    for path in (tmp_path / "a" / "race").glob("2030-*.json"):
        assert path.read_bytes() == (tmp_path / "b" / "race" / path.name).read_bytes()


def test_finished_season_has_no_next_race(season, tmp_path):
    season.drop(season.index[-1], inplace=True)
    index = export_predictions.export_race(tmp_path)
    assert index["next"] is None
    assert [r["round"] for r in index["races"]] == [ROUNDS]


def test_failed_run_keeps_the_previous_export(season, tmp_path, monkeypatch):
    export_predictions.export_race(tmp_path)
    before = {p.name: p.read_bytes() for p in (tmp_path / "race").iterdir()}

    def unavailable(*args):
        raise ConnectionError("provider down")

    monkeypatch.setattr(predict_race, "load_upcoming_round_prequali", unavailable)
    with pytest.raises(ConnectionError):
        export_predictions.export_race(tmp_path)
    assert {p.name: p.read_bytes() for p in (tmp_path / "race").iterdir()} == before
