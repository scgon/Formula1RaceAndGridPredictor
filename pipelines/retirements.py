"""Retirement odds for the race pipeline, and the race simulation they feed.

Three steps, all of them optional for predict_race (--retirement-odds):

1. add_odds gives every row of a season's feature frame the driver's chance of
   not reaching the flag, from the rounds before that row's only: how often cars
   have been retiring lately, how often this team's have, and the grid slot.
2. The position models then learn from the drivers who did reach the flag. A
   retirement says little about pace, yet it is classified at the back.
3. expected_finish and chances turn the projected finishes into races: every
   finish gets some noise, each driver retires with their own odds, and a
   retired car is classified behind everyone who finished. Where the drivers'
   odds of winning are known (win_odds), chances counts the simulated races so
   that everyone wins that often.

The previous seasons come from the bundled season_YEAR.csv files; nothing is
downloaded. How the numbers below were chosen, and what the step is worth, is
measured by experiments/retirement_odds.
"""

import math

import numpy as np
import pandas as pd

import f1_common as common

ODDS = "retire_odds"

#: Seasons read besides the one predicted (they only have to cover FIT_ROUNDS).
HISTORY_SEASONS = 4
#: Rounds the odds are fitted on, and the age at which one counts for half.
FIT_ROUNDS = 80
FIT_HALF_LIFE = 40.0
#: The retirement rates look at recent rounds more.
RATE_HALF_LIFE = 20.0
#: What a rate is worth before there is data: a share of cars, and the number
#: of entries it counts for.
PRIOR_RATE, PRIOR_ENTRIES = 0.15, 40
#: A team's rate starts from everyone's, counting for this many entries.
TEAM_PRIOR_ENTRIES = 20
#: Fewer earlier entries than this give the plain rate instead of a fit.
MIN_FIT_ENTRIES = 200
#: The fit's ridge penalty is one over this.
REGULARISATION = 0.3

#: How far a race strays from the projection, in places (standard deviation of
#: the noise added to each projected finish).
NOISE = 2.25
DRAWS = 10_000
SEED = 42

HISTORY_COLUMNS = ["round", "team", "grid", "status"]


def retired(status):
    """Which rows did not reach the flag (retired, withdrew or never started).
    A disqualified driver did."""
    text = status.fillna("").astype(str)
    return ~text.str.match(r"Finished$|Lapped$|Disqualified$|\+|$")


def learnable(frame):
    """The rows whose finishing place says something about pace: neither a
    retirement nor a disqualification."""
    return frame[~retired(frame["status"]) & (frame["status"] != "Disqualified")]


def _logit(p):
    return np.log(p / (1 - p))


def history(features, year):
    """One row per entry of this season and the bundled ones before it, with
    `time` counting the rounds and `out` NaN where the race has not run."""
    seasons = []
    for season in range(year - HISTORY_SEASONS, year):
        path = common.DATA_DIR / f"season_{season}.csv"
        if path.exists():
            seasons.append(pd.read_csv(path, usecols=HISTORY_COLUMNS).assign(season=season))
    seasons.append(features[HISTORY_COLUMNS].assign(season=year, row=features.index))
    data = pd.concat([s for s in seasons if not s.empty], ignore_index=True)
    data["time"] = data.groupby(["season", "round"]).ngroup()
    data["team"] = data["team"].map(common.canonical_team)
    known = data["status"].fillna("").astype(str).str.strip() != ""
    data["out"] = retired(data["status"]).astype(float).where(known)
    # a car without a grid slot starts from the back; before qualifying nobody
    # has one, and everybody counts as mid-field
    slot = data["grid"].fillna(data.groupby("time")["grid"].transform("max")).fillna(11.0)
    data["slot"] = (slot - 10.5) / 10
    return _with_rates(data)


def _with_rates(data):
    """Add the log-odds of everyone's recent retirement rate and how far the
    team's is from it, each from earlier rounds only."""
    times, out = data["time"].to_numpy(), data["out"].to_numpy()
    teams = pd.factorize(data["team"])[0]
    data["rate"], data["team_rate"] = _logit(PRIOR_RATE), 0.0
    for time in np.unique(times):
        rows, past = times == time, (times < time) & ~np.isnan(out)
        weight = 0.5 ** ((time - times[past]) / RATE_HALF_LIFE)
        everyone = (((weight * out[past]).sum() + PRIOR_ENTRIES * PRIOR_RATE)
                    / (weight.sum() + PRIOR_ENTRIES))
        entries, retirements = (np.bincount(teams[past], values, minlength=teams.max() + 1)
                                for values in (weight, weight * out[past]))
        team = (retirements + TEAM_PRIOR_ENTRIES * everyone) / (entries + TEAM_PRIOR_ENTRIES)
        data.loc[rows, "rate"] = _logit(everyone)
        data.loc[rows, "team_rate"] = _logit(team[teams[rows]]) - _logit(everyone)
    return data


def _fit_logistic(X, y, weight):
    """Weighted logistic regression with a ridge penalty on everything but the
    intercept, as [intercept, coefficients]. Three inputs need no model cache
    and no scikit-learn, whose own version renamed the penalty in 1.10."""
    X = np.column_stack([np.ones(len(X)), X])
    penalty = np.diag([0.0] + [1 / REGULARISATION] * (X.shape[1] - 1))
    beta = np.zeros(X.shape[1])
    beta[0] = _logit(np.average(y, weights=weight))
    for _ in range(50):  # Newton's method; a handful of steps settles it
        p = 1 / (1 + np.exp(-X @ beta))
        gradient = X.T @ (weight * (p - y)) + penalty @ beta
        step = np.linalg.solve((X * (weight * p * (1 - p))[:, None]).T @ X + penalty, gradient)
        beta -= step
        if np.abs(step).max() < 1e-9:
            break
    return beta


def _round_odds(data, time):
    """The odds of one round's entrants, fitted on the rounds before it."""
    columns = ["rate", "team_rate", "slot"]
    rows = data[data["time"] == time]
    train = data[(data["time"] < time) & (data["time"] >= time - FIT_ROUNDS) & data["out"].notna()]
    if len(train) < MIN_FIT_ENTRIES or train["out"].nunique() < 2:
        score = rows["rate"] + rows["team_rate"]
    else:
        intercept, *slopes = _fit_logistic(
            train[columns].to_numpy(), train["out"].to_numpy(),
            0.5 ** ((time - train["time"].to_numpy()) / FIT_HALF_LIFE))
        score = intercept + rows[columns] @ np.array(slopes)
    return 1 / (1 + np.exp(-score))


def add_odds(features, year):
    """`features` with a `retire_odds` column, each round's from the rounds
    before it. predict_race takes the column as the sign to use them."""
    data = history(features, year)
    current = data[data["season"] == year]
    odds = pd.concat([_round_odds(data, time) for time in current["time"].unique()])
    result = features.copy()
    result.loc[current["row"].astype(int), ODDS] = odds.reindex(current.index).to_numpy()
    return result


def expected_finish(projected, odds):
    """Each driver's average finishing place over all the races that could
    happen, worked out exactly: one plus the chance that each rival is ahead."""
    s, p = np.asarray(projected, dtype=float), np.asarray(odds, dtype=float)
    gap = (s[:, None] - s[None, :]) / (2 * NOISE)  # erf's scale for the noise of two drivers
    slower = 0.5 * (1 + np.vectorize(math.erf)(gap))
    stays, rival_stays = 1 - p[:, None], 1 - p[None, :]
    ahead = stays * rival_stays * slower + p[:, None] * rival_stays + p[:, None] * p[None, :] / 2
    np.fill_diagonal(ahead, 0.0)
    return 1 + ahead.sum(axis=1)


def _race_weights(won, odds):
    """What each simulated race counts for so that every driver wins as often
    as `odds` say; `won` holds the winner of each race. A driver who won none
    of them keeps no chance, and theirs is shared out."""
    wins = np.bincount(won, minlength=len(odds))
    odds = np.where(wins > 0, np.nan_to_num(np.asarray(odds, dtype=float)), 0.0)
    if odds.sum() <= 0:
        return np.full(len(won), 1 / len(won))
    return (odds / odds.sum() / np.maximum(wins, 1))[won]


def chances(projected, odds, win_odds=None):
    """What DRAWS simulated races say about each driver: the share of wins and
    podiums, and the range of finishing places that covers the middle 80%. With
    `win_odds` the races count for more or less, so that the wins match them
    and everything else follows from who won."""
    s, p = np.asarray(projected, dtype=float), np.asarray(odds, dtype=float)
    rng = np.random.default_rng(SEED)
    result = s + NOISE * rng.standard_normal((DRAWS, len(s)))
    out = rng.random((DRAWS, len(s))) < p
    result = np.where(out, 1000 + rng.random((DRAWS, len(s))), result)  # the back, in any order
    places = result.argsort(axis=1).argsort(axis=1)  # from 0
    weights = (np.full(DRAWS, 1 / DRAWS) if win_odds is None
               else _race_weights(places.argmin(axis=1), win_odds))
    # the chance of each driver (column) to finish in each place (row) or better
    share = np.cumsum([np.bincount(places[:, i], weights, minlength=len(s))
                       for i in range(len(s))], axis=1).T
    low, high = ((share >= q - 1e-9).argmax(axis=0) + 1 for q in (0.1, 0.9))
    return pd.DataFrame({"win_chance": share[0], "podium_chance": share[min(2, len(s) - 1)],
                         "finish_low": low, "finish_high": high})
