"""Do retirement odds help the race predictions?

Runs the race pipeline's own rolling backtest twice on every season, with and
without retirement odds (predict_race --retirement-odds), so the rounds, the
features and the metrics are identical. Reads the bundled CSVs only.

    python -u experiments/retirement_odds/compare.py [--out DIR]

The design and its constants (retirements.py) were chosen on 2019-2022 alone:
which rows to learn from, which inputs the odds use, NOISE. The seasons to
judge it by are 2023 onwards, which had no part in that.

Cases: `after quali` is the live setup (this season's rounds, the season before
added for the first five), `both seasons` is --train-seasons both, and
`before quali` hides the grid and the qualifying gaps of the predicted round,
so the direct model predicts alone.

The last tables ask what the odds themselves add: the same models and the same
simulation, but with nobody retiring.
"""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# the fits are tiny: one thread each and the seasons in parallel (see
# experiments/previous_season_training); must be set before sklearn loads
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))
import f1_common as common  # noqa: E402
import predict_race as race  # noqa: E402
import retirements  # noqa: E402

CHOSEN_ON = range(2019, 2023)
JUDGED_ON = range(2023, 2027)
EPS = 0.5 / retirements.DRAWS


def before_quali(features, rnd):
    hidden = features.copy()
    hidden.loc[hidden["round"] == rnd, ["grid", "quali_delta", "team_quali_delta"]] = np.nan
    return hidden


def season(year):
    common.set_verbosity(0)
    common.set_model_cache(False)
    data = pd.read_csv(common.DATA_DIR / f"season_{year}.csv", dtype={"driver_number": str})
    plain = race.build_features(data)
    earlier = race.previous_season(year, 1, "both")
    records, drivers = [], []
    for odds in ("off", "on"):
        # add_odds alone: what the odds of winning add is measured in win_chances
        features = retirements.add_odds(plain, year) if odds == "on" else plain
        for case, options in (("after quali", {"opener": earlier}),
                              ("both seasons", {"previous": earlier, "opener": earlier})):
            records += [{"year": year, "case": case, "odds": odds, **r}
                        for r in race.backtest_records(features, race.MIN_TRAIN_ROUNDS, **options)]
        for rnd in sorted(features["round"].unique()):
            train_on = common.backtest_previous(sorted(features["round"].unique()), rnd,
                                                race.MIN_TRAIN_ROUNDS, None, earlier)
            hidden = before_quali(plain, rnd)
            if odds == "on":
                hidden = retirements.add_odds(hidden, year)
            pred = race.final_predictions(hidden, rnd, models="direct", previous=train_on)["direct"]
            pred = pred[pred["finish"].notna()]
            records.append({"year": year, "case": "before quali", "odds": odds, "round": rnd,
                            "direct_mae": (pred["pred_pos"] - pred["finish"]).abs().mean()})
            if odds == "on":
                blend = race.final_predictions(features, rnd, previous=train_on)["blend"]
                nobody = retirements.chances(blend["pace"], np.zeros(len(blend)))
                drivers.append(blend.assign(year=year, out=retirements.retired(blend["status"]),
                                            **{f"{c}_sure": nobody[c].to_numpy() for c in nobody}))
    return pd.DataFrame(records), pd.concat(drivers)


def interval(values, draws=10_000):
    """The mean and its 95% bootstrap interval over rounds."""
    values = values.dropna().to_numpy()
    means = np.random.default_rng(42).choice(values, (draws, len(values))).mean(axis=1)
    return f"{values.mean():+.3f} [{np.percentile(means, 2.5):+.3f}, {np.percentile(means, 97.5):+.3f}]"


def order_report(records, years):
    records = records[records["year"].isin(years)]
    print(f"{'case':<13} {'model':<7} {'off':>6} {'on':>6}   difference (95% interval)     rounds  better in")
    for case, rows in records.groupby("case", sort=False):
        for lane in ("blend", "gain", "direct"):
            wide = rows.pivot(index=["year", "round"], columns="odds", values=f"{lane}_mae").dropna()
            if wide.empty:
                continue
            diff = wide["on"] - wide["off"]
            by_year = diff.groupby("year").mean()
            print(f"{case:<13} {lane:<7} {wide['off'].mean():>6.3f} {wide['on'].mean():>6.3f}   "
                  f"{interval(diff):<30} {len(diff):>4}  {(by_year < 0).sum()} of {len(by_year)} seasons")
    live = records[records["case"] == "after quali"]
    print("\nLive setup, blended model by season:")
    print(live.pivot_table(index="year", columns="odds",
                           values=["blend_mae", "blend_winner", "blend_podium", "blend_points"]).round(3))


def chance_report(drivers, years):
    rows = drivers[drivers["year"].isin(years) & drivers["finish"].notna()]
    key = [rows["year"], rows["round"]]

    def log_loss(p, hit):
        p = p.clip(EPS, 1 - EPS)
        return -np.where(hit, np.log(p), np.log(1 - p))

    # the drivers still learned from are the same, so this is the odds alone
    pace = rows["pace"].groupby(key).rank(method="first")
    order, plain = ((place - rows["finish"]).abs().groupby(key).mean()
                    for place in (rows["pred_pos"], pace))
    print(f"Order, blended model: {plain.mean():.3f} places off when only the training changes -> "
          f"{order.mean():.3f} with the odds too   {interval(order - plain)}")
    print("\nLower is better, difference = with odds minus nobody retiring")
    for name, top in (("win", 1), ("podium", 3)):
        hit = rows["finish"] <= top
        real, sure = (pd.Series(log_loss(rows[f"{name}_chance{s}"], hit), index=rows.index)
                      .groupby(key).mean() for s in ("", "_sure"))
        print(f"  {name + ' log loss':<16} {sure.mean():.4f} -> {real.mean():.4f}   {interval(real - sure)}")
    for s, name in (("_sure", "nobody retiring"), ("", "with odds")):
        inside = rows["finish"].between(rows[f"finish_low{s}"], rows[f"finish_high{s}"])
        print(f"  80% range, {name:<16} holds {inside.mean():.0%} of the finishes")
    flat = log_loss(pd.Series(rows["out"].mean(), index=rows.index), rows["out"])
    odds = log_loss(rows[retirements.ODDS], rows["out"])
    print(f"  retirement log loss {flat.mean():.4f} for the seasons' own average rate -> {odds.mean():.4f}")
    for name, hit in (("win_chance", rows["finish"] == 1), ("podium_chance", rows["finish"] <= 3),
                      (retirements.ODDS, rows["out"])):
        bins = pd.cut(rows[name], [-0.01, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1])
        table = pd.DataFrame({"bin": bins, "said": rows[name], "happened": hit}).groupby("bin", observed=True)
        print(f"\n  {name}: " + "; ".join(
            f"said {r.said:.0%}, happened {r.happened:.0%} (n={int(n)})"
            for r, n in zip(table[["said", "happened"]].mean().itertuples(), table.size())))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=None, help="also save the raw records here")
    args = parser.parse_args()
    pd.set_option("display.width", 200, "display.max_columns", 20)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        records, drivers = (pd.concat(part) for part in
                            zip(*pool.map(season, reversed([*CHOSEN_ON, *JUDGED_ON]))))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        records.to_csv(args.out / "records.csv", index=False)
        drivers.to_csv(args.out / "drivers.csv", index=False)
    for title, years in (("JUDGED ON", JUDGED_ON), ("chosen on", CHOSEN_ON)):
        print(f"\n===== {title} {years[0]}-{years[-1]} =====")
        order_report(records, years)
        print()
        chance_report(drivers, years)


if __name__ == "__main__":
    main()
