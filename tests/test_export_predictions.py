"""Offline tests for scripts/export_predictions.py on a synthetic season:
strict JSON output, each pipeline's latest/next index, the shapes before
qualifying, and one pipeline failing without touching the others."""

import json
import subprocess
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import export_predictions
import f1_common
import predict_championship
import predict_custom_race
import predict_extras
import predict_fantasy
import predict_grid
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

    for module in (f1_common, predict_race, predict_grid, predict_extras, predict_fantasy):
        monkeypatch.setattr(module, "utc_now", lambda: NOW)
        monkeypatch.setattr(module, "session_utc", session_utc)
    monkeypatch.setattr(export_predictions, "load_season",
                        lambda module, year=None: (2030, schedule, data))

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
    assert [r["round"] for r in index["races"]] == list(range(2, ROUNDS + 1))


def test_every_completed_round_is_exported(season, tmp_path, monkeypatch):
    runs = []
    backtest = predict_race.backtest_records
    monkeypatch.setattr(predict_race, "backtest_records",
                        lambda *args, **kwargs: runs.append(1) or backtest(*args, **kwargs))
    index = export_predictions.export_race(tmp_path / "all")
    # the first round has nothing before it; the eighth has not run
    assert [(r["round"], r["mode"]) for r in index["races"]] == [
        *((rnd, "post") for rnd in range(2, ROUNDS + 1)), (ROUNDS + 1, "prequali")]
    # shared by the completed rounds, then the upcoming one's own; with and without retirement odds
    assert len(runs) == 4
    # sharing changes nothing: a round exported alone gives the same file
    export_predictions.export_race(tmp_path / "one", rounds=[4])
    name = "2030-04.json"
    assert (tmp_path / "all" / "race" / name).read_bytes() == (tmp_path / "one" / "race" / name).read_bytes()
    assert _strict_load(tmp_path / "all" / "race" / name)["training"]["train_rounds"] == 3


def test_the_new_season_replaces_the_old_after_its_first_race(monkeypatch):
    class Clock(export_predictions.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2031, 3, 1, tzinfo=tz)

    seasons = {2030: _weekend(1), 2031: _weekend(1).iloc[:0]}
    monkeypatch.setattr(export_predictions, "datetime", Clock)
    monkeypatch.setattr(export_predictions.fastf1, "get_event_schedule", lambda year, **kwargs: year)
    module = SimpleNamespace(collect_season=lambda year, schedule: seasons[year])
    assert export_predictions.load_season(module)[0] == 2030
    seasons[2031] = _weekend(1)
    assert export_predictions.load_season(module)[0] == 2031


def test_failed_run_keeps_the_previous_export(season, tmp_path, monkeypatch):
    export_predictions.export_race(tmp_path)
    before = {p.name: p.read_bytes() for p in (tmp_path / "race").iterdir()}

    def unavailable(*args):
        raise ConnectionError("provider down")

    monkeypatch.setattr(predict_race, "load_upcoming_round_prequali", unavailable)
    with pytest.raises(ConnectionError):
        export_predictions.export_race(tmp_path)
    assert {p.name: p.read_bytes() for p in (tmp_path / "race").iterdir()} == before


SPRINT_ROUNDS = (2, 4, 6)


def _full_weekend(rnd):
    """A weekend with the columns of every pipeline's season CSV."""
    frame = _weekend(rnd).reindex(columns=[*dict.fromkeys(
        [*predict_race.RAW_COLUMNS, *predict_grid.RAW_COLUMNS, *predict_extras.RAW_COLUMNS])])
    frame["quali_pos"] = frame["grid"]
    frame["pole"] = (frame["quali_pos"] == 1).astype(int)
    frame["winner"] = (frame["finish"] == 1).astype(int)
    frame["dnf"] = frame["first_dnf"] = (frame["finish"] == 10).astype(int)
    frame.loc[frame["dnf"] == 1, "status"] = "Retired"
    frame["fastest_lap"] = (frame["finish"] == 2).astype(int)
    if rnd in SPRINT_ROUNDS:
        frame["sprint_quali_pos"] = frame["grid"]
        frame["sprint_finish"] = frame["finish"]
    return frame


@pytest.fixture
def full_season(season, tmp_path_factory, monkeypatch):
    """The synthetic season for every pipeline, after two complete ones."""
    data = pd.concat([_full_weekend(r) for r in range(1, ROUNDS + 1)], ignore_index=True)
    folder = tmp_path_factory.mktemp("data")
    for year in (2028, 2029):
        data.to_csv(folder / f"season_{year}.csv", index=False)
    monkeypatch.setattr(f1_common, "DATA_DIR", folder)
    monkeypatch.setattr(predict_championship, "FINISHED_SEASON_ROUNDS", {2028: ROUNDS, 2029: ROUNDS})
    monkeypatch.setattr(predict_fantasy, "official_price_snapshot", lambda year, rnd: None)
    monkeypatch.setattr(export_predictions, "load_season",
                        lambda module, year=None: (2030, season, data))

    def upcoming(year, rnd, event, fallback):
        frame = _full_weekend(rnd)
        frame[["grid", "quali_pos", "quali_time", "quali_delta", "finish"]] = np.nan
        frame[["points", "status"]] = [0.0, ""]
        frame[["pole", "winner", "dnf", "first_dnf", "fastest_lap"]] = 0
        return frame

    monkeypatch.setattr(predict_grid, "load_upcoming_round", upcoming)
    for module in (predict_race, predict_extras):
        monkeypatch.setattr(module, "load_upcoming_round_prequali", upcoming)
    return season


@pytest.mark.parametrize("bundled", [True, False])
def test_previous_season_is_kept_apart(season, tmp_path, monkeypatch, bundled):
    _, schedule, data = export_predictions.load_season(None)
    ended = schedule.iloc[:ROUNDS]
    monkeypatch.setattr(export_predictions, "load_season", lambda module, year=None:
                        (2029, ended, data) if year else (2030, schedule, data))
    monkeypatch.setattr(export_predictions.webapp_common, "bundled_years",
                        lambda kind: [2029, 2030] if bundled else [2030])
    index = export_predictions.export_kind("race", tmp_path)
    assert _strict_load(tmp_path / "race" / "index.json") == index
    assert (index["season"], index["previous"]) == (2030, 2029 if bundled else None)
    assert {r["season"] for r in index["races"]} == {2030}
    assert (tmp_path / "previous").exists() == bundled
    if bundled:
        old = _strict_load(tmp_path / "previous" / "race" / "index.json")
        assert (old["season"], old["previous"], old["next"]) == (2029, None, None)
        assert {file for r in old["races"] for file in (r["file"], *r["no_odds"].values())} == {
            p.name for p in (tmp_path / "previous" / "race").glob("2029-*.json")}
        # kept on request, but only while it is the right season
        export, seasons = export_predictions.export_race, []
        monkeypatch.setitem(export_predictions.EXPORTS, "race",
                            lambda out, year, rounds: seasons.append(year) or export(out, year, rounds))
        assert export_predictions.export_kind("race", tmp_path, keep_previous=True)["previous"] == 2029
        assert seasons == [None]
        export_predictions.write_json(tmp_path / "previous" / "race" / "index.json", {**old, "season": 2028})
        export_predictions.export_kind("race", tmp_path, keep_previous=True)
        assert seasons == [None, None, 2029]


# rounds run -> the rounds each export offers; round 8 is the next one. Only the
# race has a previous season here, so only it starts at round 1.
@pytest.mark.parametrize("run, kind, offered", [
    (1, "race", [1, 8]), (2, "race", [1, 2, 8]), (1, "fantasy", [8]),
    (1, "grid", []), (2, "grid", [8]), (3, "grid", [3, 8]),
    (1, "championship", []), (5, "championship", []), (6, "championship", [6, 6]),
    (1, "extras", [1, 1, 8, 8])])  # pole for the next, first retirement for round 1, champion for both
def test_start_of_a_season(full_season, tmp_path, monkeypatch, run, kind, offered):
    year, schedule, data = export_predictions.load_season(None)
    monkeypatch.setattr(export_predictions, "load_season",
                        lambda module, year=None: (2030, schedule, data[data["round"] <= run]))
    index = export_predictions.EXPORTS[kind](tmp_path)
    assert sorted(r["round"] for r in index["races"]) == offered
    assert {r["season"] for r in index["races"]} <= {index["season"]} == {2030}
    assert _strict_load(tmp_path / kind / "index.json") == index


def test_grid_export(full_season, tmp_path):
    index = export_predictions.export_grid(tmp_path)
    assert (index["latest"], index["next"]) == ("2030-07.json", "2030-08.json")
    # the first qualifying has none before it, and the second only that one
    assert [r["round"] for r in index["races"]] == list(range(3, ROUNDS + 2))
    latest = _strict_load(tmp_path / "grid" / index["latest"])
    assert latest["actual_pole"] == "D00"
    assert all(d["quali"] == d["last_quali"] for d in latest["drivers"])
    for lane in latest["lanes"]:
        assert sorted(d["predictions"][lane]["position"] for d in latest["drivers"]) == list(range(1, 11))
    upcoming = _strict_load(tmp_path / "grid" / index["next"])
    assert (upcoming["mode"], upcoming["actual_pole"]) == ("pre", None)
    assert all(d["quali"] is None and d["last_quali"] for d in upcoming["drivers"])


def test_championship_export(full_season, tmp_path):
    index = export_predictions.export_championship(tmp_path)
    assert index["latest"] == {"drivers": "2030-07-drivers.json",
                               "constructors": "2030-07-constructors.json"}
    assert index["next"] is None
    # a projection needs MIN_TRAIN_ROUNDS rounds before its own
    assert [r["round"] for r in index["races"]] == 2 * [6, 7]
    for championship, entrants in (("drivers", 10), ("constructors", 5)):
        payload = _strict_load(tmp_path / "championship" / index["latest"][championship])
        assert (payload["mode"], payload["rounds_total"]) == ("live", ROUNDS + 1)
        assert payload["actual_champion"] is None
        assert len(payload["entrants"]) == entrants
        for entrant in payload["entrants"]:
            assert entrant["final_points"] is None
            assert all(p["points"] >= entrant["points"] for p in entrant["predictions"].values())
        # 2028 has no earlier season to train on
        assert [s["season"] for s in payload["backtest"]["seasons"]] == [2029]


def test_championship_export_needs_enough_rounds(full_season, tmp_path):
    with pytest.raises(SystemExit):
        export_predictions.export_championship(tmp_path, rounds=[2])
    assert not (tmp_path / "championship").exists()


def test_extras_export(full_season, tmp_path):
    index = export_predictions.export_extras(tmp_path)
    assert set(index["latest"]) == set(index["next"]) == set(predict_extras.TARGETS)
    # before qualifying only the models that never need the grid can predict
    assert {m for m, name in index["next"].items() if name} == {"pole", "champion"}
    for milestone, name in index["latest"].items():
        payload = _strict_load(tmp_path / "extras" / name)
        assert payload["round"] == (6 if milestone.startswith("sprint_") else ROUNDS)
        assert payload["milestone"] == milestone
        assert [d["rank"] for d in payload["drivers"]] == list(range(1, 11))
        count = predict_extras.pick_count(milestone)
        assert payload["picks"] == [d["driver"] for d in payload["drivers"][:count]]
        assert len(payload["baseline_picks"]) == count
    exported = {m: [r["round"] for r in index["races"] if r["milestone"] == m] for m in predict_extras.TARGETS}
    assert exported["sprint_pole"] == [2, 4, 6]  # sprint weekends only
    assert exported["winner"] == list(range(2, ROUNDS + 1))  # no earlier season here to learn from
    podium = _strict_load(tmp_path / "extras" / index["latest"]["podium"])
    assert len(podium["actual"]) == 3
    # both sides of the podium are the share of three picks that was right
    first, *rounds = podium["backtest"]["rounds"]
    assert (first["round"], first["picks"], first["hit"]) == (1, None, None)
    for r in rounds:
        actual = r["actual"].split(" / ")
        for field, picks in (("hit", "picks"), ("base", "baseline")):
            assert r[field] == pytest.approx(sum(d in actual for d in r[picks].split(" / ")) / 3, abs=1e-3)
    assert _strict_load(tmp_path / "extras" / index["latest"]["champion"])["actual"] is None


def test_extras_rounds_skip_sprint_models_on_other_weekends(full_season, tmp_path):
    index = export_predictions.export_extras(tmp_path, rounds=[7])
    assert (index["latest"], index["next"]) == (None, None)
    assert {r["milestone"] for r in index["races"]} == {
        m for m in predict_extras.TARGETS if not m.startswith("sprint_")}


def test_next_sprint_can_be_a_later_weekend():
    schedule = pd.DataFrame([
        {"RoundNumber": rnd, "Session3": session, "Session5DateUtc": pd.Timestamp("2099-01-01"),
         "Session5": "Race"} for rnd, session in ((8, "Practice 3"), (9, "Sprint"))])
    assert export_predictions.next_sprint(schedule) == 9
    assert export_predictions.next_sprint(schedule.iloc[:1]) is None


def test_fantasy_export(full_season, tmp_path):
    index = export_predictions.export_fantasy(tmp_path)
    assert (index["latest"], index["next"]) == ("2030-07.json", "2030-08.json")
    payload = _strict_load(tmp_path / "fantasy" / index["latest"])
    assert payload["price_source"] == "bundled"
    # every model's teams follow from its own exported prices and projections
    for lane in payload["lanes"]:
        frames, prices = [], []
        for assets, key in ((payload["drivers"], "driver"), (payload["constructors"], "team")):
            frames.append(pd.DataFrame([{key: a[key], "team": a["team"],
                                         "pred_points": a["predictions"][lane]["points"]} for a in assets]))
            prices.append({a[key]: a["price"] for a in assets})
        best = predict_fantasy.optimize_team(*frames, *prices, budget=payload["budget"])
        teams = payload["lineups"][lane]
        assert [(t["points"], t["cost"]) for t in teams] == [
            (t["points"], t["cost"]) for t in (best["optimal"], *best["alternatives"])]
    upcoming = _strict_load(tmp_path / "fantasy" / index["next"])
    assert (upcoming["mode"], upcoming["lineups"]["dream"]) == ("prequali", None)


def test_one_failing_pipeline_does_not_stop_the_others(tmp_path, monkeypatch, capsys):
    def fails(*args):
        raise ConnectionError("provider down")

    done = {"season": 2030, "races": [{"file": "2030-07.json", "event": "Event 7", "mode": "post"}]}
    monkeypatch.setattr(predict_race, "setup", lambda: None)
    monkeypatch.setattr(export_predictions, "EXPORTS", {"race": fails, "grid": lambda *args: done})
    with pytest.raises(SystemExit) as stopped:
        export_predictions.main(["--only", "race", "grid", "--out", str(tmp_path)])
    assert "race" in str(stopped.value.code) and "grid" not in str(stopped.value.code)
    assert "2030-07.json" in capsys.readouterr().out


def test_custom_export_lists_every_race(tmp_path):
    index = export_predictions.export_custom(tmp_path)
    assert index == _strict_load(tmp_path / "custom" / "index.json")
    years = predict_custom_race.bundled_years()
    assert index["seasons"] == years[1:]  # nothing to train on before the first
    for year in index["seasons"]:
        races = _strict_load(tmp_path / "custom" / f"{year}.json")["races"]
        data = predict_custom_race.load_season(year)
        assert [r["round"] for r in races] == sorted(data["round"].unique())
        for race in races:
            rows = data[data["round"] == race["round"]]
            assert sorted(d["driver"] for d in race["drivers"]) == sorted(rows["driver"])
            grid = [d["grid"] for d in race["drivers"] if d["grid"] is not None]
            assert grid == sorted(grid)
            assert all(d["grid"] is None for d in race["drivers"][len(grid):])
        assert all(d["points"] == 0 for d in races[0]["drivers"])


def test_custom_points_include_sprints(tmp_path):
    drivers = {d["driver"]: d["points"] for d in export_predictions.custom_payload(2025, {})["races"][-1]["drivers"]}
    data = predict_custom_race.load_season(2025)
    before = data[(data["driver"] == "VER") & (data["round"] < data["round"].max())]
    sprints = before["sprint_finish"].map(predict_extras._sprint_points(2025)).sum()
    assert sprints > 0 and drivers["VER"] == before["points"].sum() + sprints


def test_exported_custom_race_runs_on_its_own(tmp_path):
    """The copied files are all the browser gets: no other module, no fastf1."""
    export_predictions.export_custom(tmp_path)
    code = f"""import sys
sys.modules["fastf1"] = None
sys.path.insert(0, {str(tmp_path / "custom" / "app" / "pipelines")!r})
import f1_common, predict_custom_race as custom
f1_common.VERBOSITY = 0
f1_common.set_model_cache(False)
features = custom.build_features(custom.load_data(2019))
order = sorted(features.loc[(features["season"] == 2019) & (features["round"] == 1), "driver"])
bundle = custom.custom_predictions(features, 2019, 1, order)
assert sorted(bundle["blend"]["driver"]) == order
print(custom.__file__)"""
    run = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert str(tmp_path) in run.stdout
