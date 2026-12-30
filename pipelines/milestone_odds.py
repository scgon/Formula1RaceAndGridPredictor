"""The models behind the milestones (predict_extras): one winner per session.

A race has one winner, so a season holds some 24 right answers among 500 rows.
A classifier that scores every driver on their own learns little from that, and
its chances come out far too sure. These models score the drivers of one session
against each other instead, from a few inputs, and learn from every bundled
season:

- PlaceOdds: a driver's chance to come first is exp(score) over the sum of all
  of them (a softmax), the score being a weighted sum of the inputs. The podium
  repeats that for second and third among the drivers left (Plackett-Luce). The
  sprint models learn from the Grand Prix sessions too: a season has only six
  sprints, and what makes a good grid slot worth is much the same.
- FirstOut: who retires first, from the retirement odds of the race pipeline.
- TitleRace: the season's remaining races played out from the standings and each
  driver's recent points.

The inputs, the half-lives and the penalty were chosen on 2019-2022;
experiments/milestone_models measures them on 2023-2026.
"""

import numpy as np
import pandas as pd

import f1_common as common
import retirements

#: Rounds after which a training session counts for half.
FIT_HALF_LIFE = 60.0
#: Ridge penalty on the weights of the scaled inputs.
RIDGE = 3.0
#: Rounds after which an earlier result counts for half in a driver's or team's form.
QUALI_HALF_LIFE, RACE_HALF_LIFE, POINTS_HALF_LIFE = 3.0, 8.0, 4.0
#: Gaps beyond this many seconds say no more than the limit does.
QUALI_GAP_LIMIT, PRACTICE_GAP_LIMIT, FP3_GAP_LIMIT = 3.0, 4.0, 1.0

#: A driver's points in one race stray this much from their average, and the
#: average itself may be this far off for the rest of the season.
POINTS_NOISE, FORM_NOISE = 9.0, 2.0
#: The most one weekend can bring: a win and a sprint win.
MOST_POINTS = 33.0
DRAWS, SEED = 10_000, 42

QUALI_INPUTS = ["quali_form", "team_quali_form", "fp12_best_delta", "fp12_race_pace_delta",
                "team_fp12_best_delta", "team_fp12_race_pace_delta"]
POLE_INPUTS = [*QUALI_INPUTS, "fp3_best_delta"]
RACE_INPUTS = ["grid", "quali_delta", "race_form", "team_race_form"]
SPRINT_INPUTS = ["sprint_quali_pos", "sprint_quali_delta", "race_form", "team_race_form"]
TITLE_INPUTS = ["champ_points_before", "points_form"]
RETIREMENT_INPUTS = [retirements.ODDS]

REPEATS = 5  # shuffles per input for the importance


def decayed_mean(data, column, key, half_life):
    """Each row's mean of `column` over the earlier rounds of its `key`, recent
    ones counting more; NaN without any."""
    codes, values = pd.factorize(data[key])[0], data[column].to_numpy(float)
    times = data["time"].to_numpy()
    total, weight = np.zeros(codes.max() + 1), np.zeros(codes.max() + 1)
    result = np.full(len(data), np.nan)
    for time in np.unique(times):
        rows = np.flatnonzero(times == time)
        known = weight[codes[rows]] > 0
        result[rows[known]] = (total / np.where(weight > 0, weight, 1))[codes[rows[known]]]
        rows = rows[~np.isnan(values[rows])]
        total += np.bincount(codes[rows], values[rows], minlength=len(total))
        weight += np.bincount(codes[rows], minlength=len(weight))
        fade = 0.5 ** (1 / half_life)
        total, weight = total * fade, weight * fade
    return result


def timeline(features, history=None):
    """The entries of the earlier seasons (`history`, see
    predict_extras.past_seasons) and of this one with `time` counting the rounds,
    and everyone's form from the rounds before. `row` is the label a row of this
    season has in `features`."""
    current = features.assign(season=np.inf, row=features.index)
    parts = [current] if history is None or history.empty else [history.assign(row=-1), current]
    data = pd.concat(parts, ignore_index=True)
    data["time"] = data.groupby(["season", "round"]).ngroup()
    data["franchise"] = data["team"].map(common.canonical_team)
    # places as logarithms: first to second is a bigger step than 15th to 16th
    held = data.groupby("time")["quali_pos"].transform("count") > 0
    data["quali_score"] = np.log(data["quali_pos"].fillna(20.0)).where(held)
    # a retirement says little about pace, so form skips it
    paced = ~retirements.retired(data["status"]) & (data["status"] != "Disqualified")
    data["race_score"] = np.log(data["finish"]).where(paced)
    for name, score, half_life in (("quali_form", "quali_score", QUALI_HALF_LIFE),
                                   ("race_form", "race_score", RACE_HALF_LIFE)):
        data[name] = decayed_mean(data, score, "driver", half_life)
        data[f"team_{name}"] = decayed_mean(data, score, "franchise", half_life)
    return data


def _gap(values, limit):
    return values.clip(upper=limit)


def _session(data, inputs, order, held, shift=0.0):
    """The rows that took part in one kind of session: their inputs, their place
    in `order` and when it was (`shift` puts a sprint before its Grand Prix)."""
    frame = inputs.assign(order=order, time=data["time"] + shift, row=data["row"])
    return frame[held].reset_index(drop=True)


def _practice(data):
    inputs = pd.DataFrame({"quali_form": data["quali_form"], "team_quali_form": data["team_quali_form"]})
    for column in ("fp12_best_delta", "fp12_race_pace_delta"):
        inputs[column] = _gap(data[column], PRACTICE_GAP_LIMIT)
        inputs[f"team_{column}"] = inputs[column].groupby([data["time"], data["franchise"]]).transform("mean")
    return inputs[QUALI_INPUTS]


def _start(data, place, gap):
    """What is known on the grid: the slot, the gap to pole and the form."""
    return pd.DataFrame({"grid": np.log(data[place]), "quali_delta": _gap(data[gap], QUALI_GAP_LIMIT),
                         "race_form": data["race_form"], "team_race_form": data["team_race_form"]})


def sessions(features, milestone, history=None):
    """The sessions a PlaceOdds milestone learns from and predicts."""
    data = timeline(features, history)
    # before qualifying nobody has a place yet, but every entrant is a candidate
    undecided = (data["row"] >= 0) & (data.groupby("time")["quali_pos"].transform("count") == 0)
    undecided_sprint = undecided & (data.groupby("time")["sprint_quali_pos"].transform("count") == 0)
    if milestone in ("pole", "sprint_pole"):
        inputs = _practice(data)
        if milestone == "pole":
            inputs = inputs.assign(fp3_best_delta=_gap(data["fp3_best_delta"], FP3_GAP_LIMIT))
        found = [_session(data, inputs, data["quali_pos"], data["quali_pos"].notna() | undecided)]
        if milestone == "sprint_pole":
            held = data["sprint_quali_pos"].notna() | undecided_sprint
            found.append(_session(data, inputs, data["sprint_quali_pos"], held, -0.5))
    else:
        order = data["finish"]
        if milestone == "fastest_lap":
            order = data["fastest_lap"].where(data["fastest_lap"] == 1)
        found = [_session(data, _start(data, "grid", "quali_delta"), order, data["grid"].notna())]
        if milestone == "sprint_win":
            held = data["sprint_quali_pos"].notna() | undecided_sprint
            found.append(_session(data, _start(data, "sprint_quali_pos", "sprint_quali_delta"),
                                  data["sprint_finish"], held, -0.5))
    return pd.concat(found, ignore_index=True)


def centred(x):
    """Inputs relative to the session's average; an unknown one is the average."""
    known = ~np.isnan(x)
    count = known.sum(axis=0)
    mean = np.where(known, x, 0.0).sum(axis=0) / np.maximum(count, 1)
    return np.where(known, x - mean, 0.0)


def softmax(score, runs):
    """exp(score) over its sum per row, among the cars that are still in it."""
    score = np.where(runs, score, -np.inf)
    top = score.max(axis=1, keepdims=True)
    share = np.exp(score - top)
    total = share.sum(axis=1, keepdims=True)
    return share / total, (top + np.log(total))[:, 0]


def fit_weights(x, first, runs, weight):
    """The input weights that make the actual winners likeliest: x is contests x
    cars x inputs, first the winner's column, runs who took part. Newton's
    method, halving a step that overshoots (rare inputs make the plain one
    diverge)."""
    contests, inputs = np.arange(len(x)), x.shape[2]
    winner = x[contests, first]
    beta = np.zeros(inputs)

    def loss(beta):
        share, total = softmax(x @ beta, runs)
        return (weight * (total - winner @ beta)).sum() + RIDGE * beta @ beta / 2, share

    value, share = loss(beta)
    for _ in range(50):
        mean = np.einsum("ij,ijk->ik", share, x)
        gradient = ((mean - winner) * weight[:, None]).sum(axis=0) + RIDGE * beta
        spread = (x * np.sqrt(share * weight[:, None])[:, :, None]).reshape(-1, inputs)
        curvature = spread.T @ spread - (mean * weight[:, None]).T @ mean + RIDGE * np.eye(inputs)
        step, size = np.linalg.solve(curvature, gradient), 1.0
        while True:
            next_value, next_share = loss(beta - size * step)
            if next_value <= value - 1e-4 * size * (gradient @ step) or size < 1e-6:
                break
            size /= 2
        gain = value - next_value
        if gain <= 0:
            break
        beta, value, share = beta - size * step, next_value, next_share
        if gain < 1e-9:
            break
    return beta


def top_three(p):
    """Each driver's chance of a top-three place when first, second and third
    are drawn one after the other from the win chances `p`."""
    n = len(p)
    if n <= 3:
        return np.ones(n)
    rest = np.maximum(1 - p, 1e-12)
    second = p * ((p / rest).sum() - p / rest)
    pair = p[:, None] * p[None, :] / rest[:, None]  # i first, j second
    np.fill_diagonal(pair, 0.0)
    left = np.maximum(1 - p[:, None] - p[None, :], 1e-12)
    after = pair / left
    third = p * (after.sum() - after.sum(axis=0) - after.sum(axis=1))
    return np.minimum(p + second + third, 1.0)


def _log_loss(chance, hit):
    chance = np.clip(chance, 1e-4, 1 - 1e-4)
    return -np.where(hit, np.log(chance), np.log(1 - chance)).sum()


class Fitted:
    """One fitted milestone model: chances for a session's inputs, and what it
    learned from. `examples` are (inputs, right answers) per training session;
    `train_rounds` is None for the models that fit nothing themselves."""

    def __init__(self, features, chances, train_rounds, examples):
        self.features, self.chances = features, chances
        self.train_rounds, self.examples = train_rounds, examples

    def importance(self):
        """How much worse the chances fit the training sessions (rise in log
        loss per session) when an input is shuffled among the drivers."""
        rng = np.random.default_rng(SEED)
        base = [_log_loss(self.chances(x), hit) for x, hit in self.examples]
        rows = []
        for column, name in enumerate(self.features):
            rises = []
            for _ in range(REPEATS):
                rise = 0.0
                for (x, hit), before in zip(self.examples, base):
                    shuffled = x.copy()
                    shuffled[:, column] = rng.permutation(shuffled[:, column])
                    rise += _log_loss(self.chances(shuffled), hit) - before
                rises.append(rise / max(len(self.examples), 1))
            rows.append({"feature": name, "importance": np.mean(rises), "std": np.std(rises)})
        return (pd.DataFrame(rows, columns=["feature", "importance", "std"])
                .sort_values("importance", ascending=False, ignore_index=True))


class PlaceOdds:
    """Who comes first (or in the first three) of a session."""

    def __init__(self, features, milestone, history, inputs, depth=1, places=1, optional=()):
        """`depth`: how many places of each training session to learn from.
        `places`: 1 for the winner's chances, 3 for the podium's.
        `optional`: inputs a weekend may lack. A session where nobody has one
        is predicted by a model fitted without it, so that the other inputs
        keep the weight they deserve on their own."""
        self.inputs, self.depth, self.places = inputs, depth, places
        data = sessions(features, milestone, history)
        columns = [c for c in data if c not in ("order", "time", "row")]
        self.sessions, self.used = {}, {}
        for time, rows in data.groupby("time"):
            self.used[time] = np.array([c not in optional or rows[c].notna().any() for c in columns])
            self.sessions[time] = (centred(rows[columns].to_numpy(float)),
                                   rows["order"].to_numpy(float), rows["row"].to_numpy())
        self.time_of = {}  # when this season's rows are predicted (a sprint before its race)
        for time, (_, _, rows) in self.sessions.items():
            if (time % 1 != 0) == milestone.startswith("sprint_"):
                self.time_of.update({row: time for row in rows if row >= 0})
        self._contests()

    def _contests(self):
        """One contest per place to learn from, padded to the same width."""
        width = max(len(order) for _, order, _ in self.sessions.values())
        x, first, runs, times = [], [], [], []
        for time, (inputs, order, _) in self.sessions.items():
            still = np.zeros(width, bool)
            still[:len(order)] = True
            padded = np.zeros((width, inputs.shape[1]))
            padded[:len(order)] = inputs
            for place in range(1, self.depth + 1):
                winner = np.flatnonzero(order == place)
                if len(winner) != 1:
                    break
                x.append(padded), first.append(winner[0]), runs.append(still.copy()), times.append(time)
                still[winner[0]] = False
        self.x, self.runs = np.array(x), np.array(runs)
        self.first, self.times = np.array(first, dtype=int), np.array(times, dtype=float)

    def fit(self, rows):
        """The model for the session of `rows`, from the ones before it."""
        time = self.time_of[rows.index[0]]
        before = self.times < time
        if not before.any():
            raise ValueError("no training data before this round")
        x, runs = self.x[before] * self.used[time], self.runs[before]
        scale = x[runs].std(axis=0)
        scale[scale == 0] = 1.0
        beta = fit_weights(x / scale, self.first[before], runs,
                           0.5 ** ((time - self.times[before]) / FIT_HALF_LIFE)) / scale

        def chances(x):
            p = softmax((x @ beta)[None], np.ones((1, len(x)), bool))[0][0]
            return top_three(p) if self.places == 3 else p

        learned = sorted(set(self.times[before]))
        examples = [(self.sessions[t][0], self.sessions[t][1] <= self.places) for t in learned]
        return Fitted(self.inputs, chances, len(learned), examples)

    def inputs_of(self, rows):
        inputs, _, index = self.sessions[self.time_of[rows.index[0]]]
        place = {row: i for i, row in enumerate(index)}
        return inputs[[place[row] for row in rows.index]]


class FirstOut:
    """Who retires first: a driver's share of all the retirement risk."""

    def __init__(self, features, milestone, history, inputs):
        self.inputs = inputs
        earlier = history is not None and not history.empty
        year = int(history["season"].max()) + 1 if earlier else 0
        self.features = retirements.add_odds(features, year)
        self.examples = [
            (race[inputs].to_numpy(float), race["first_dnf"].to_numpy() == 1, rnd)
            for rnd, race in self.features[self.features["grid"].notna()].groupby("round")
            if race["first_dnf"].any()]

    def fit(self, rows):
        rnd = rows["round"].iloc[0]

        def chances(x):
            risk = -np.log(1 - np.clip(x[:, 0], 1e-6, 1 - 1e-6))
            return risk / risk.sum()

        return Fitted(self.inputs, chances, None,
                      [(x, hit) for x, hit, when in self.examples if when < rnd])

    def inputs_of(self, rows):
        return self.features.loc[rows.index, self.inputs].to_numpy(float)


class TitleRace:
    """Who ends the season with the most points."""

    def __init__(self, features, milestone, history, inputs):
        self.inputs = inputs
        data = timeline(features, history)
        data["points_form"] = decayed_mean(data, "title_points", "driver", POINTS_HALF_LIFE)
        # someone without a result yet is expected to score little
        data["points_form"] = data["points_form"].fillna(1.0)
        self.data = data[data["row"] >= 0].set_index("row")
        self.noise = np.random.default_rng(SEED).standard_normal((DRAWS, 40))
        self.past = data[data["row"] < 0]

    def _chances(self, remaining):
        spread = np.sqrt(remaining * POINTS_NOISE ** 2 + (remaining * FORM_NOISE) ** 2)

        def chances(x):
            gained = remaining * x[:, 1] + spread * self.noise[:, :len(x)]
            final = x[:, 0] + np.clip(gained, 0, remaining * MOST_POINTS)
            return np.bincount(final.argmax(axis=1), minlength=len(x)) / DRAWS

        return chances

    def fit(self, rows):
        """Nothing to fit: the races left, this one included, are played out."""
        remaining = self.data.at[rows.index[0], "rounds_remaining"] + 1
        # earlier seasons with as many races left
        examples = [(race[self.inputs].to_numpy(float), race["champion"].to_numpy() == 1)
                   for _, race in self.past[self.past["rounds_remaining"] + 1 == remaining].groupby("time")]
        return Fitted(self.inputs, self._chances(remaining), None, examples)

    def inputs_of(self, rows):
        return self.data.loc[rows.index, self.inputs].to_numpy(float)
