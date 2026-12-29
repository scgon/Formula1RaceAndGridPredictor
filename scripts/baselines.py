"""Simple rules of thumb the models are compared with on the leaderboard page.

Each rule orders a weekend's drivers from what was known before it, with no
model at all, and is scored with the same measures as the models' rolling
backtests (pipelines/predict_race.py and pipelines/predict_grid.py):

    race        grid        everyone finishes where they start
                last_race   everyone finishes where they finished last time
                standings   everyone finishes in championship order
    qualifying  last_quali  everyone qualifies where they did last time
                standings   everyone qualifies in championship order

The championship order counts the points of every earlier round of the season,
sprints included. Ties keep the starting grid (race) or the last qualifying
(qualifying). A driver with no earlier race, or no earlier qualifying, goes to
the back. A season's first round has nothing before it, so it gets no record.

Only pandas is needed, so the rules can be checked without the pipelines.
"""

import numpy as np
import pandas as pd

RACE_BASELINES = ("grid", "last_race", "standings")
GRID_BASELINES = ("last_quali", "standings")

#: The pole call is worth these points (f1_common.CALL_POINTS).
CALL_POINTS = 10
#: The same as predict_grid.NEUTRAL_POSITION: no qualifying to go on.
NEUTRAL_POSITION = 11.5
#: Sprint points by finishing place (predict_championship.SPRINT_POINTS).
SPRINT_POINTS = {pos: float(9 - pos) for pos in range(1, 9)}
SPRINT_POINTS_2021 = {1: 3.0, 2: 2.0, 3: 1.0}


def podium_points(pred_top3, actual_top3):
    """+15 for each podium driver in the right place, +5 in another place
    (predict_race.podium_points)."""
    return sum(15 if p == a else (5 if p in actual_top3 else 0)
               for p, a in zip(pred_top3, actual_top3))


def rank_corr(a, b):
    """Spearman's rank correlation, as f1_common.rank_corr computes it."""
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    if np.std(ra) == 0 or np.std(rb) == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def season_points(data, year):
    """Each row's championship points: the race's, plus the sprint's."""
    points = data["points"].fillna(0.0).astype(float)
    if "sprint_finish" in data:
        sprint = SPRINT_POINTS_2021 if year == 2021 else SPRINT_POINTS
        points = points + data["sprint_finish"].map(sprint).fillna(0.0)
    return points


def points_before(data, year):
    """Each driver's championship points from the rounds before each row's."""
    frame = data[["round", "driver"]].copy()
    frame["points"] = season_points(data, year)
    by_round = frame.groupby(["driver", "round"])["points"].sum().reset_index().sort_values("round")
    by_round["before"] = by_round.groupby("driver")["points"].transform(lambda s: s.cumsum().shift(1, fill_value=0.0))
    return data.merge(by_round[["driver", "round", "before"]], on=["driver", "round"], how="left")["before"].to_numpy()


def previous_value(data, column):
    """Each row's `column` at the driver's previous round, NaN at their first."""
    frame = data[["round", "driver", column]].sort_values("round")
    return frame.groupby("driver")[column].shift(1).reindex(data.index)


def season_average_before(data, column):
    frame = data[["round", "driver", column]].sort_values("round")
    return frame.groupby("driver")[column].transform(
        lambda s: s.shift(1).expanding(min_periods=1).mean()).reindex(data.index)


def order(rows, key, tie):
    """1, 2, 3... by `key` (lower first), then by `tie`."""
    ranked = rows.assign(_key=key, _tie=tie).sort_values(["_key", "_tie"], kind="stable")
    return pd.Series(np.arange(1, len(ranked) + 1), index=ranked.index).reindex(rows.index)


def race_records(data, year):
    """One record per race with an earlier race this season: each rule's
    average miss in places, winner, podium drivers, podium points, order
    match and top pick, named like the race backtest's fields."""
    data = data.reset_index(drop=True)
    keys = {
        "grid": data["grid"].astype(float),
        "last_race": previous_value(data, "finish").fillna(np.inf),
        "standings": -points_before(data, year),
    }
    rounds = sorted(int(r) for r in data["round"].unique())
    records = []
    for rnd in rounds[1:]:
        rows = data[(data["round"] == rnd) & data["grid"].notna() & data["finish"].notna()]
        if rows.empty or not (rows["finish"] == 1).any():
            continue
        actual = list(rows.sort_values("finish")["driver"].head(3))
        rec = {"round": rnd, "event": str(rows["event"].iloc[0])}
        for name in RACE_BASELINES:
            pred = order(rows, keys[name][rows.index], rows["grid"])
            top3 = list(rows.loc[pred.sort_values().index, "driver"].head(3))
            rec.update({
                f"{name}_mae": float((pred - rows["finish"]).abs().mean()),
                f"{name}_winner": int(top3[0] == actual[0]),
                f"{name}_podium": len(set(top3) & set(actual)),
                f"{name}_points": podium_points(top3, actual),
                f"{name}_corr": rank_corr(pred, rows["finish"]),
                f"{name}_top1": top3[0],
            })
        records.append(rec)
    return records


def grid_records(data, year):
    """One record per qualifying with an earlier one this season: each rule's
    average miss in places, pole, top-three drivers, pole points, order
    match and top pick, named like the qualifying backtest's fields."""
    data = data.reset_index(drop=True)
    last = (previous_value(data, "quali_pos")
            .fillna(season_average_before(data, "quali_pos")).fillna(NEUTRAL_POSITION))
    keys = {"last_quali": last, "standings": pd.Series(-points_before(data, year), index=data.index)}
    rounds = sorted(int(r) for r in data["round"].unique())
    records = []
    for rnd in rounds[1:]:
        rows = data[(data["round"] == rnd) & data["quali_pos"].notna()]
        if rows.empty or not (rows["quali_pos"] == 1).any():
            continue
        actual = list(rows.sort_values("quali_pos")["driver"].head(3))
        rec = {"round": rnd, "event": str(rows["event"].iloc[0])}
        for name in GRID_BASELINES:
            pred = order(rows, keys[name][rows.index], last[rows.index])
            top3 = list(rows.loc[pred.sort_values().index, "driver"].head(3))
            rec.update({
                f"{name}_mae": float((pred - rows["quali_pos"]).abs().mean()),
                f"{name}_pole": int(top3[0] == actual[0]),
                f"{name}_podium": len(set(top3) & set(actual)),
                f"{name}_points": CALL_POINTS if top3[0] == actual[0] else 0,
                f"{name}_corr": rank_corr(pred, rows["quali_pos"]),
                f"{name}_top1": top3[0],
            })
        records.append(rec)
    return records
