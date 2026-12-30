"""Offline unit tests for pipelines/predict_extras.py: the TARGETS specs,
retirement classification, candidate/baseline/actual selection, sprint
weekend detection, the championship standings, the earlier seasons the models
learn from and the backtest. The models themselves: test_milestone_odds.py."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import f1_common
import predict_extras


EXPECTED_MILESTONES = {"pole", "winner", "podium", "first_dnf", "fastest_lap",
                       "sprint_pole", "sprint_win", "champion"}


def test_targets_cover_the_eight_milestones():
    assert set(predict_extras.TARGETS) == EXPECTED_MILESTONES
    required_spec = {"label", "column", "rows_column", "model",
                     "features", "baseline_sort", "baseline_note"}
    for name, spec in predict_extras.TARGETS.items():
        assert required_spec <= set(spec), name
        assert spec["features"], name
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


@pytest.mark.parametrize("status,expected", [
    ("Finished", True), ("Lapped", True), ("Disqualified", True),
    ("+1 Lap", True), ("+3 Laps", True),
    ("Retired", False), ("Did not start", False), ("Damage", False),
    ("nan", False),
])
def test_finished_like(status, expected):
    assert predict_extras._finished_like(status) is expected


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
    monkeypatch.setattr(predict_extras, "predictor", lambda *_a: None)
    monkeypatch.setattr(predict_extras, "predict_round", lambda _m, rows: (
        rows.assign(probability=chances, pred_rank=[1, 2, 3, 4]), SimpleNamespace(train_rounds=1)))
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


# --- championship standings and earlier seasons ------------------------------

# The race-CSV schema predict_race.py writes (what past_seasons reads).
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
    assert list(df.loc[df["round"] == 2, "rounds_remaining"]) == [1.0] * 3
    # the round-2 title points themselves DO include its sprint result:
    # BBB banked 18 race + 7 sprint points (P2 in 2024) = 25 for round 3
    assert r2.loc["BBB", "title_points"] == 25.0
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
    assert list(r1["rounds_remaining"]) == [2.0] * 3


def _bundle(folder, year, **season):
    """A synthetic season's race and qualifying CSVs in `folder`."""
    race = _race_season_raw(year, **season)
    race.to_csv(folder / f"season_{year}.csv", index=False)
    race.assign(quali_pos=race["grid"], sprint_quali_delta=np.nan,
                fp3_best_delta=np.nan).to_csv(
        folder / f"quali_season_{year}.csv", index=False)
    return race


def test_each_practice_column_reads_its_own_sessions(monkeypatch):
    best = {("FP1", "FP2"): 0.1, ("FP3",): 0.2, ("FP1", "FP2", "FP3"): 0.3}
    monkeypatch.setattr(f1_common, "practice_features",
                        lambda _year, _round, sessions, mirror_only=False: pd.DataFrame(
                            {"fp_race_pace_delta": [0.0], "fp_laps": [1],
                             "fp_best_delta": [best[tuple(sessions)]]}, index=["4"]))
    frame = pd.DataFrame({"driver_number": ["4"]}).reindex(columns=predict_extras.RAW_COLUMNS)
    row = predict_extras.merge_practice(frame, 2026, 1).iloc[0]
    assert (row["fp12_best_delta"], row["fp3_best_delta"], row["fp_best_delta"]) == (0.1, 0.2, 0.3)


def test_past_seasons_pools_the_earlier_seasons(tmp_path, monkeypatch):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    for year, champion in ((2022, "AAA"), (2023, "BBB"), (2024, "CCC")):
        _bundle(tmp_path, year, champion=champion)
    (tmp_path / "season_2021.csv").write_text((tmp_path / "season_2022.csv").read_text())  # no qualifying

    pool = predict_extras.past_seasons(2024)
    assert sorted(pool["season"].unique()) == [2022, 2023]
    for year, champion in ((2022, "AAA"), (2023, "BBB")):
        season = pool[pool["season"] == year]
        for milestone in ("champion", "winner", "pole"):
            assert set(season.loc[season[milestone] == 1, "driver"]) == {champion}
        assert season.loc[season["driver"] == champion, "champion"].all()
    assert predict_extras.past_seasons(2022).empty


def test_past_seasons_derive_the_milestones_the_race_files_do_not_store(tmp_path, monkeypatch):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    race = _race_season_raw(2023, rounds=2)
    second = race["round"] == 2
    race.loc[~second & (race["driver"] == "CCC"), "points"] += 1  # the fastest lap's bonus point
    race.loc[second & race["driver"].isin(["DDD", "EEE"]), "status"] = "Retired"
    race.loc[second & (race["driver"] == "FFF"), "status"] = "Did not start"  # classified last
    race.to_csv(tmp_path / "season_2023.csv", index=False)
    race.assign(quali_pos=race["grid"], sprint_quali_delta=np.nan,
                fp3_best_delta=np.nan).to_csv(
        tmp_path / "quali_season_2023.csv", index=False)
    pool = predict_extras.past_seasons(2024)
    found = {m: list(zip(*pool.loc[pool[m] == 1, ["round", "driver"]].to_numpy().T))
             for m in ("fastest_lap", "first_dnf")}
    assert found == {"fastest_lap": [(1, "CCC")], "first_dnf": [(2, "EEE")]}  # nobody retired in round 1


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_derived_milestones_match_the_stored_ones(year, tmp_path, monkeypatch):
    """The seasons that have a milestone CSV check how the others are derived."""
    stored = pd.read_csv(f1_common.DATA_DIR / f"extras_season_{year}.csv", dtype={"driver_number": str})
    for name in ("season", "quali_season"):
        file = f"{name}_{year}.csv"
        (tmp_path / file).write_bytes((f1_common.DATA_DIR / file).read_bytes())
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    key = ["round", "driver_number"]
    both = stored.merge(predict_extras._bundled_milestones(year), on=key, suffixes=("", "_derived"))
    assert len(both) == len(stored)
    for milestone in ("pole", "winner", "dnf"):
        assert (both[milestone] == both[f"{milestone}_derived"]).all()
    # several cars can go out together; one of them is named
    assert (both.loc[both["first_dnf_derived"] == 1, "first_dnf"] == 1).all()
    assert (both.groupby("round")["first_dnf"].max() == both.groupby("round")["first_dnf_derived"].max()).all()


def test_champion_backtest_and_final_prediction(tmp_path, monkeypatch):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    for year in (2023, 2024, 2025):
        _bundle(tmp_path, year, champion="AAA", rounds=8)
    target = predict_extras.build_features(predict_extras._bundled_milestones(2025))
    target = predict_extras.add_championship_columns(target, 2025, 8, complete=True)
    history = predict_extras.past_seasons(2025)

    records = predict_extras.backtest_records(target, milestone="champion", history=history)
    # the first rounds have no leader worth the name
    assert [rec["round"] for rec in records] == [6, 7, 8]
    for rec in records:
        assert rec["actual"] == rec["baseline"] == rec["picks"] == "AAA"
        assert rec["hit"] == rec["base"] == 1.0

    pred = predict_extras.final_predictions(target, 8, milestone="champion", history=history)
    assert pred["actual"] == ["AAA"] and pred["top1"] == "AAA"
    assert len(pred["table"]) == 6  # every entrant is scored
    assert pred["table"]["probability"].sum() == pytest.approx(1)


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
        "Position": [1.0, 2.0, 3.0, 4.0],  # car 4 did not start, and is classified last all the same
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
    assert frame.index[frame["dnf"] == 1].tolist() == ["CCC"]


def test_load_completed_round_waits_for_the_quali_classification(monkeypatch):
    _stub_sessions(monkeypatch, [np.nan] * 4)
    with pytest.raises(predict_extras.DataNotLoadedError):
        predict_extras.load_completed_round(2026, 1, "Test")


def _bundled_rounds(year, rounds):
    """The first rounds of a tracked milestone CSV, as features."""
    data = pd.read_csv(f1_common.BASE_DIR / "data" / f"extras_season_{year}.csv",
                       dtype={"driver_number": str})
    return predict_extras.build_features(data[data["round"] <= rounds])


@pytest.mark.parametrize("milestone", sorted(EXPECTED_MILESTONES - {"champion"}))
def test_the_backtest_learns_only_from_what_came_before(milestone):
    """Round 1 is predicted from the earlier seasons alone, and what happens in
    a round never changes its own prediction or an earlier one."""
    features, history = _bundled_rounds(2026, 5), predict_extras.past_seasons(2026)
    records = predict_extras.backtest_records(features, milestone=milestone, history=history)
    sprint = milestone.startswith("sprint_")
    assert [r["round"] for r in records] == ([2, 4, 5] if sprint else [1, 2, 3, 4, 5])
    assert predict_extras.backtest_records(features, 3, milestone, history) == records[1 if sprint else 3:]

    last = features["round"] == 5
    changed = features.copy()
    for column in ("finish", "points", "sprint_finish", "winner", "podium", "fastest_lap", "first_dnf",
                   "dnf", "sprint_win"):
        changed.loc[last, column] = features.loc[last, column].to_numpy()[::-1]
    changed.loc[last, "status"] = features.loc[last, "status"].to_numpy()[::-1]
    again = predict_extras.backtest_records(changed, milestone=milestone, history=history)
    assert [(r["picks"], r["pick_proba"]) for r in again] == [(r["picks"], r["pick_proba"]) for r in records]


@pytest.mark.parametrize("milestone", ["pole", "sprint_pole", "sprint_win"])
def test_every_entrant_is_a_candidate_before_qualifying(milestone):
    features, history = _bundled_rounds(2026, 5), predict_extras.past_seasons(2026)
    last = features["round"] == 5
    features.loc[last, ["grid", "quali_pos", "quali_delta", "quali_time", "finish",
                        "sprint_quali_pos", "sprint_quali_delta", "sprint_finish"]] = np.nan
    features.loc[last, ["pole", "sprint_pole", "sprint_win"]] = 0
    pred = predict_extras.final_predictions(features, 5, milestone, history)
    assert len(pred["table"]) == last.sum() and pred["hit"] is None
    assert pred["table"]["probability"].sum() == pytest.approx(1)


def test_nothing_to_learn_from_is_an_error_not_a_crash():
    features = _bundled_rounds(2026, 1)
    assert "no training data" in predict_extras.final_predictions(features, 1, "winner")["error"]
    assert "sprint weekends only" in predict_extras.final_predictions(features, 1, "sprint_win")["error"]
    record, = predict_extras.backtest_records(features, milestone="winner")
    assert np.isnan(record["hit"]) and record["picks"] is None
