"""How often each driver of a race should win, for the race pipeline.

The position models of predict_race are fitted on every place from first to
last, so the front of the field, one driver in twenty, hardly shapes them: a
clear favorite and the next two cars get nearly the same projected finish, and
the races simulated from those projections (retirements.chances) share the wins
out too evenly.

This is the milestone pipeline's winner model (milestone_odds) on the season
CSVs alone: the drivers of a race scored against each other from a few inputs,
fitted on who won every bundled race before it. retirements.chances then counts
the simulated races so that everyone wins as often as it says.

Before qualifying there is no grid to go by, so the same model is fitted on the
drivers' and teams' recent starting places and finishes instead.
experiments/win_chances measures both.
"""

import numpy as np
import pandas as pd

import f1_common as common
import milestone_odds as odds

WIN = "win_odds"

COLUMNS = ["round", "driver", "team", "grid", "quali_delta", "finish", "status"]


def past_races(year):
    """Every bundled season before `year`, with a `season` column."""
    paths = {int(path.stem.removeprefix("season_")): path
             for path in common.DATA_DIR.glob("season_*.csv")
             if path.stem.removeprefix("season_").isdigit()}
    frames = [pd.read_csv(paths[season], usecols=COLUMNS).assign(season=season)
              for season in sorted(paths) if season < year]
    return pd.concat(frames, ignore_index=True) if frames else None


def _races(data, inputs):
    """Every race as (inputs, places, labels in the season's own frame)."""
    return {time: (odds.centred(inputs.loc[rows.index].to_numpy(float)),
                   rows["finish"].to_numpy(float), rows["row"].to_numpy())
            for time, rows in data.groupby("time")}


def _fit(races, time):
    """The input weights learned from the races before `time`, or None."""
    past = [(when, x, np.flatnonzero(place == 1)) for when, (x, place, _) in races.items()
            if when < time]
    past = [(when, x, winner[0]) for when, x, winner in past if len(winner) == 1]
    if not past:
        return None
    x = np.zeros((len(past), max(len(rows) for _, rows, _ in past), past[0][1].shape[1]))
    ran = np.zeros(x.shape[:2], bool)
    for i, (_, rows, _) in enumerate(past):
        x[i, :len(rows)], ran[i, :len(rows)] = rows, True
    scale = x[ran].std(axis=0)
    scale[scale == 0] = 1.0
    age = time - np.array([when for when, _, _ in past])
    return odds.fit_weights(x / scale, np.array([winner for _, _, winner in past]), ran,
                            0.5 ** (age / odds.FIT_HALF_LIFE)) / scale


def add_win_odds(features, year):
    """`features` with a `win_odds` column: each driver's chance to win, from
    the rounds before theirs only. They add up to 1 in every race. NaN for a
    driver without a grid slot in a race that has a grid, and for everyone
    where no race came before."""
    # the form of a driver on Saturdays is taken from the starting place here:
    # the race files don't hold the qualifying result itself
    seasons = [None if frame is None else frame.assign(quali_pos=frame["grid"])
               for frame in (features[COLUMNS], past_races(year))]
    data = odds.timeline(*seasons)
    started = data["grid"].notna()
    has_grid = started.groupby(data["time"]).transform("any")
    with_grid = _races(data[started], odds._start(data, "grid", "quali_delta"))
    without = _races(data, data[["quali_form", "team_quali_form", "race_form", "team_race_form"]])
    result = features.copy()
    result[WIN] = np.nan
    for time in data.loc[data["row"] >= 0, "time"].unique():
        races = with_grid if has_grid[data["time"] == time].any() else without
        weights = _fit(races, time)
        if weights is None:
            continue
        x, _, rows = races[time]
        result.loc[rows, WIN] = odds.softmax((x @ weights)[None], np.ones((1, len(x)), bool))[0][0]
    return result
