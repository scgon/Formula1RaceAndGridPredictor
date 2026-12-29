"""The leaderboard's rules of thumb (scripts/baselines.py): each orders the
field from earlier rounds only and is scored like the models."""

import itertools
import json

import numpy as np
import pandas as pd
import pytest

import baselines


def _race(rounds):
    """A season of three drivers: {round: [(driver, grid, finish, points, sprint_finish)]}."""
    return pd.DataFrame([{"round": rnd, "event": f"GP {rnd}", "driver": d, "grid": g, "finish": f,
                          "points": p, "sprint_finish": s}
                         for rnd, rows in rounds.items() for d, g, f, p, s in rows])


SEASON = _race({
    1: [("AAA", 1, 3, 15, np.nan), ("BBB", 2, 1, 25, np.nan), ("CCC", 3, 2, 18, np.nan)],
    2: [("AAA", 3, 1, 25, 1), ("BBB", 1, 3, 15, 3), ("CCC", 2, 2, 18, 2)],
})


def test_season_opener_has_no_record():
    assert [r["round"] for r in baselines.race_records(SEASON, 2026)] == [2]


def test_race_rules_order_the_field_from_earlier_rounds():
    rec = baselines.race_records(SEASON, 2026)[0]
    # result of round 2: AAA, CCC, BBB
    assert rec["grid_top1"] == "BBB" and rec["grid_mae"] == pytest.approx((2 + 0 + 2) / 3)
    # round 1 finish: BBB, CCC, AAA
    assert rec["last_race_top1"] == "BBB" and rec["last_race_mae"] == pytest.approx((2 + 0 + 2) / 3)
    # points before round 2 (the round's own sprint doesn't count yet): BBB 25, CCC 18, AAA 15
    assert rec["standings_top1"] == "BBB" and rec["standings_podium"] == 3
    assert rec["grid_winner"] == 0 and rec["grid_points"] == 15 + 5 + 5


def test_sprint_points_count_towards_the_standings():
    later = pd.concat([SEASON, _race({3: [("AAA", 1, 1, 25, np.nan), ("BBB", 2, 2, 18, np.nan),
                                         ("CCC", 3, 3, 15, np.nan)]})], ignore_index=True)
    points = dict(zip(later["driver"], baselines.points_before(later, 2026)))  # the last row of each driver: round 3
    assert points == {"AAA": 15 + 25 + 8, "BBB": 25 + 15 + 6, "CCC": 18 + 18 + 7}


def test_standings_ties_keep_the_grid():
    level = _race({1: [("AAA", 1, 1, 0, np.nan), ("BBB", 2, 2, 0, np.nan)],
                   2: [("AAA", 2, 1, 0, np.nan), ("BBB", 1, 2, 0, np.nan)]})
    assert baselines.race_records(level, 2026)[0]["standings_top1"] == "BBB"


def test_a_driver_new_to_the_season_goes_to_the_back_of_the_last_result():
    new = pd.concat([SEASON, _race({3: [("AAA", 2, 1, 25, np.nan), ("DDD", 1, 2, 18, np.nan)]})],
                    ignore_index=True)
    rec = baselines.race_records(new, 2026)[-1]
    assert rec["round"] == 3 and rec["last_race_top1"] == "AAA"


def test_grid_rule_matches_the_race_backtest():
    """The race page's grid order: grid ranked among the scored drivers."""
    rng = np.random.default_rng(1)
    rows = [(d, g, f, 0, np.nan) for d, g, f in zip("ABCDEFGH", rng.permutation(8) + 1, rng.permutation(8) + 1)]
    season = _race({1: rows, 2: rows})
    scored = season[season["round"] == 2]
    expected = float((scored["grid"].rank(method="first") - scored["finish"]).abs().mean())
    assert baselines.race_records(season, 2026)[0]["grid_mae"] == pytest.approx(expected)


def test_last_qualifying_falls_back_like_the_qualifying_baseline():
    quali = pd.DataFrame([{"round": rnd, "event": f"GP {rnd}", "driver": d, "quali_pos": q, "points": 0}
                          for rnd, d, q in [(1, "AAA", 2), (1, "BBB", 1), (2, "AAA", 1), (2, "BBB", np.nan),
                                            (3, "AAA", 2), (3, "BBB", 1), (3, "CCC", 3)]])
    recs = {r["round"]: r for r in baselines.grid_records(quali, 2026)}
    # round 2: only AAA set a time, so only AAA is ranked
    assert recs[2]["last_quali_pole"] == 1 and recs[2]["last_quali_points"] == 10
    # round 3: AAA was 1st last time; BBB set no time then, so its season average (1.0) stands in;
    # CCC is new and goes to the back (11.5). Level on 1, AAA keeps its place in the list
    assert recs[3]["last_quali_top1"] == "AAA" and recs[3]["last_quali_podium"] == 3
    assert recs[3]["last_quali_mae"] == pytest.approx((1 + 1 + 0) / 3)


def test_points_match_the_pipelines():
    import f1_common
    import predict_championship
    import predict_grid
    import predict_race
    assert baselines.CALL_POINTS == f1_common.CALL_POINTS
    assert baselines.NEUTRAL_POSITION == predict_grid.NEUTRAL_POSITION
    assert baselines.SPRINT_POINTS == predict_championship.SPRINT_POINTS
    assert baselines.SPRINT_POINTS_2021 == predict_championship.SPRINT_POINTS_2021
    actual = ["AAA", "BBB", "CCC"]
    for pick in itertools.permutations([*actual, "DDD"], 3):
        assert baselines.podium_points(list(pick), actual) == predict_race.podium_points(list(pick), actual)


def test_export_writes_strict_json(tmp_path, monkeypatch):
    import export_predictions
    quali = SEASON.rename(columns={"grid": "quali_pos"})[["round", "event", "driver", "quali_pos", "points"]]
    frames = {export_predictions.predict_race: SEASON, export_predictions.predict_grid: quali}
    monkeypatch.setattr(export_predictions, "load_season", lambda module, year=None: (2026, None, frames[module]))
    index = export_predictions.export_baselines(tmp_path)
    assert index["file"] == "2026.json" and index["schema_version"] == export_predictions.SCHEMA_VERSION
    payload = json.loads((tmp_path / "baselines" / "2026.json").read_text(encoding="utf-8"))
    assert [r["round"] for r in payload["race"]] == [2] and [r["round"] for r in payload["grid"]] == [2]
