"""Are the race page's win chances honest, above all the favorite's?

Runs the race pipeline (predict_race with retirement odds) over every season
since 2019, each round from the ones before it, and scores the chances of the
simulated races in three ways:

- `before`: every driver's projected finish gets the same noise (the only way
  until December 2026)
- `less noise in front`: the noise grows with the square root of the projected
  place, the best of the shapes tried
- `win odds`: the simulated races count so that everyone wins as often as the
  winner model says (win_odds.py), which is what the pipeline does

    python -u experiments/win_chances/compare.py [--out DIR]

Reads the bundled CSVs only; about 2 min on 4 cores. The choice was made on
2019-2022 alone. The seasons to judge it by are 2023 onwards, which had no part
in that.

Log loss is lower for better chances: the winner's own chance for `win`, every
driver's for `podium`. `places` scores the whole distribution of finishing
places (the ranked probability score, lower is better), and `80% range` is how
many finishes the likely range held.
"""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"  # the seasons run in parallel instead

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))
import f1_common as common  # noqa: E402
import predict_race as race  # noqa: E402
import retirements  # noqa: E402
import win_odds  # noqa: E402

CHOSEN_ON = range(2019, 2023)
JUDGED_ON = range(2023, 2027)
WAYS = ("before", "less noise in front", "win odds")
EPS = 0.5 / retirements.DRAWS


def simulated(rows, way):
    """retirements.chances for one race, and the chance of every place."""
    pace = rows["pace"].to_numpy(float)
    even = retirements.NOISE
    try:
        if way == "less noise in front":
            retirements.NOISE = np.sqrt(np.clip(pace, 1, None))
        return retirements.chances(pace, rows[retirements.ODDS],
                                   rows[win_odds.WIN] if way == "win odds" else None)
    finally:
        retirements.NOISE = even


def season(year):
    common.set_verbosity(0)
    common.set_model_cache(False)
    data = pd.read_csv(common.DATA_DIR / f"season_{year}.csv", dtype={"driver_number": str})
    plain = race.build_features(data)
    earlier = race.previous_season(year, 1, "both")
    rounds = sorted(plain["round"].unique())
    known = race.add_retirement_odds(plain, year)
    drivers = []
    for rnd in rounds:
        previous = common.backtest_previous(rounds, rnd, race.MIN_TRAIN_ROUNDS, None, earlier)
        frames = race.final_predictions(known, rnd, previous=previous)
        hidden = plain.copy()
        hidden.loc[hidden["round"] == rnd, ["grid", "quali_delta", "team_quali_delta"]] = np.nan
        frames["before quali"] = race.final_predictions(
            race.add_retirement_odds(hidden, year), rnd, models="direct", previous=previous)["direct"]
        for lane in ("blend", "gain", "direct", "before quali"):
            rows = frames[lane].reset_index(drop=True)
            for way in WAYS:
                drivers.append(rows[["round", "driver", "finish", "pred_pos"]].assign(
                    year=year, lane=lane, way=way, **simulated(rows, way)))
    return pd.concat(drivers)


def interval(values, draws=10_000):
    """The mean and its 95% bootstrap interval over rounds."""
    values = values.dropna().to_numpy()
    means = np.random.default_rng(42).choice(values, (draws, len(values))).mean(axis=1)
    return f"{values.mean():+.3f} [{np.percentile(means, 2.5):+.3f}, {np.percentile(means, 97.5):+.3f}]"


def scores(rows):
    """One row per race of one lane and way."""
    rows = rows[rows["finish"].notna()]
    by_race = [rows["year"], rows["round"]]
    win, podium = (rows[c].clip(EPS, 1 - EPS) for c in ("win_chance", "podium_chance"))
    favorite = rows.loc[rows.groupby(by_race)["win_chance"].idxmax()].set_index(["year", "round"])
    return pd.DataFrame({
        "win": -np.log(win).where(rows["finish"] == 1).groupby(by_race).sum(),
        "podium": -pd.Series(np.where(rows["finish"] <= 3, np.log(podium), np.log(1 - podium)),
                             index=rows.index).groupby(by_race).mean(),
        "80% range": rows["finish"].between(rows["finish_low"], rows["finish_high"])
                     .astype(float).groupby(by_race).mean(),
        "said": favorite["win_chance"], "won": (favorite["finish"] == 1).astype(float)})


def report(drivers, years):
    drivers = drivers[drivers["year"].isin(years)]
    for lane, frame in drivers.groupby("lane", sort=False):
        table = {way: scores(rows.reset_index(drop=True)) for way, rows in frame.groupby("way", sort=False)}
        print(f"\n{lane} model, {len(table['before'])} races")
        for way, s in table.items():
            print(f"  {way:<20} favorite said {s['said'].mean():.0%}, won {s['won'].mean():.0%}   "
                  f"win {s['win'].mean():.3f}   podium {s['podium'].mean():.4f}   "
                  f"80% range {s['80% range'].mean():.0%}")
        for way in WAYS[1:]:
            diff = table[way] - table["before"]
            seasons = ", ".join(f"{y} {v:+.2f}" for y, v in diff["win"].groupby("year").mean().items())
            print(f"  {way} minus before: win {interval(diff['win'])} ({seasons}), "
                  f"podium {interval(diff['podium'])}")
    for way in (WAYS[0], WAYS[-1]):
        rows = drivers[(drivers["lane"] == "blend") & (drivers["way"] == way)]
        for name, hit in (("win_chance", rows["finish"] == 1), ("podium_chance", rows["finish"] <= 3)):
            bins = pd.cut(rows[name], [-0.01, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1])
            table = pd.DataFrame({"said": rows[name], "happened": hit}).groupby(bins, observed=True)
            print(f"\n  {way}, blend, {name}: " + "; ".join(
                f"said {r.said:.0%}, happened {r.happened:.0%} (n={n})"
                for r, n in zip(table.mean().itertuples(), table.size())))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=None, help="also save the drivers' chances here")
    args = parser.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        drivers = pd.concat(pool.map(season, reversed([*CHOSEN_ON, *JUDGED_ON])))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        drivers.to_csv(args.out / "drivers.csv", index=False)
    for title, years in (("JUDGED ON", JUDGED_ON), ("chosen on", CHOSEN_ON)):
        print(f"\n===== {title} {years[0]}-{years[-1]} =====")
        report(drivers, years)


if __name__ == "__main__":
    main()
