"""Do one-way rules (monotonic constraints) help the race and qualifying models?

A rule stops a model from learning that a worse input can improve a result, such
as a worse grid slot giving a better finish. Every season since 2019, each round
is predicted from the ones before it, by today's free models and by the same
models under each set of rules in RACE and GRID, with the live settings
(retirement odds on, --train-seasons auto). All of it takes about 8 min on 4
cores; `--rules "all, start falls"`, the set that was judged, about 3.

    python -u experiments/monotonic_constraints/compare.py [--years chosen|judged|all]
        [--rules NAME ...] [--both-seasons] [--out DIR]

The set to use was picked on 2019-2022 alone and judged once on 2023 onwards,
which had no part in that. Result: qualifying uses it (predict_grid.ONE_WAY), the
race doesn't, as its gain was within chance. Reads the bundled CSVs only.

The direction depends on the target. The direct models predict the place itself,
so it may only rise with a worse grid slot. The gain model predicts finish minus
grid and the anchor model the change since the last qualifying: there a worse
start leaves more to win back, so the start is left free (or may only fall, the
`..., start falls` sets) while everything else works as in the direct model.

`breaks` is the share of one-slot grid drops, each driver's slot changed alone,
after which the race model projects a better finish.
"""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"  # the seasons run in parallel instead

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))
import f1_common as common  # noqa: E402
import predict_grid as grid  # noqa: E402
import predict_race as race  # noqa: E402
import retirements  # noqa: E402

YEARS = {"chosen": range(2019, 2023), "judged": range(2023, 2027)}
EPS = 0.5 / retirements.DRAWS

START = {"grid": 1, "quali_delta": 1, "team_quali_delta": 1}
PRACTICE = {"fp_race_pace_delta": 1, "fp_best_delta": 1}
SPRINT = {"sprint_quali_pos": 1, "sprint_finish": 1}
POINTS = {"driver_points_before": -1, "team_points_before": -1}
RACE_FORM = {"driver_form_3": 1, "driver_form_season": 1, "driver_last_finish": 1,
             "team_form_3": 1, "team_form_season": 1, **POINTS,
             "h2h_race_season": -1, "h2h_quali_season": -1}
RACE_ALL = {**START, **PRACTICE, **SPRINT, **RACE_FORM}

QUALI_FORM = {"quali_pos_last": 1, "quali_form_3": 1, "quali_form_season": 1,
              "team_quali_form_3": 1, "team_quali_form_season": 1, **POINTS,
              "h2h_quali_season": -1}
QUALI_PACE = {**PRACTICE, "team_fp_best_delta": 1, "team_fp_race_pace_delta": 1,
              "fp3_best_delta": 1, "fp3_race_pace_delta": 1,
              "team_fp3_best_delta": 1, "team_fp3_race_pace_delta": 1,
              "sprint_quali_pos": 1, "sprint_quali_delta": 1, "sprint_finish": 1}
QUALI_ALL = {**QUALI_FORM, **QUALI_PACE}
assert QUALI_ALL == grid.PLACE_RULES  # what is measured is what the pipeline uses


def rules(lane, anchor, **sets):
    """{name: {lane: rules, "direct": rules}} for the lane that starts from `anchor`."""
    out = {}
    for name, directions in sets.items():
        anchored = {k: v for k, v in directions.items() if k != anchor}
        out[name] = {lane: anchored, "direct": directions}
    out["all, start falls"] = {lane: {**anchored, anchor: -1}, "direct": directions}
    return out


FREE = "free"
RACE = {FREE: {"gain": {}, "direct": {}},
        **rules("gain", "grid", start=START, form=RACE_FORM, all=RACE_ALL)}
GRID = {FREE: {"anchor": {}, "direct": {}},
        **rules("anchor", "quali_pos_last", form=QUALI_FORM, pace=QUALI_PACE, all=QUALI_ALL)}


# scikit-learn moves the leaves of an absolute-error tree to the median of their
# residuals after growing it, without looking at the rules again, so with the
# models' own loss a rule is a strong hint. The squared error keeps it exactly.
STRICT = "strict: "
for sets in (RACE, GRID):
    sets.update({STRICT + name: sets[name] for name in list(sets)})


def use(pipeline, sets, name):
    pipeline.ONE_WAY = sets[name]
    common.FAST_PARAMS["loss"] = "squared_error" if name.startswith(STRICT) else "absolute_error"


def order_scores(rows, actual):
    """The scores of one predicted order; `actual` is the result's column."""
    top3 = list(rows[rows[actual] <= 3].sort_values(actual)["driver"])
    picks = list(rows.sort_values("pred_pos")["driver"].head(3))
    scored = rows[rows[actual].notna()]
    return {"places off": (scored["pred_pos"] - scored[actual]).abs().mean(),
            "first": float(picks[0] == top3[0]), "top three": len(set(picks) & set(top3)),
            "corr": common.rank_corr(scored["pred_pos"], scored[actual]),
            "points": (race.podium_points(picks, top3) if actual == "finish"
                       else common.CALL_POINTS * (picks[0] == top3[0]))}


def chance_scores(rows):
    rows = rows[rows["finish"].notna()]
    win, podium = (rows[c].clip(EPS, 1 - EPS) for c in ("win_chance", "podium_chance"))
    return {"win loss": -np.log(win[rows["finish"] == 1]).sum(),
            "podium loss": -np.where(rows["finish"] <= 3, np.log(podium), np.log(1 - podium)).mean(),
            "80% range": rows["finish"].between(rows["finish_low"], rows["finish_high"]).mean()}


def breaks(bundle):
    """Share of one-slot grid drops that improve each lane's projected finish."""
    rows = bundle["gain"]
    slots = np.arange(1, len(rows) + 1)
    lanes = {}
    for lane in ("gain", "direct"):
        used = bundle[f"{lane}_features"]
        X = np.repeat(rows[used].to_numpy(float), len(slots), axis=0)
        X[:, used.index("grid")] = np.tile(slots, len(rows))
        lanes[lane] = (bundle[f"{lane}_model"].predict(X).reshape(len(rows), -1)
                       + (slots if lane == "gain" else 0))
    lanes["blend"] = (lanes["gain"] + lanes["direct"]) / 2
    return {lane: (np.diff(finish) < -1e-9).mean() for lane, finish in lanes.items()}


def race_season(year, names, both_seasons):
    data = pd.read_csv(common.DATA_DIR / f"season_{year}.csv", dtype={"driver_number": str})
    plain = race.build_features(data)
    earlier = race.previous_season(year, 1, "both")
    rounds = sorted(plain["round"].unique())
    known = race.add_retirement_odds(plain, year)
    records = []
    for rnd in rounds:
        hidden = plain.copy()
        hidden.loc[hidden["round"] == rnd, ["grid", "quali_delta", "team_quali_delta"]] = np.nan
        hidden = race.add_retirement_odds(hidden, year)
        previous = common.backtest_previous(rounds, rnd, race.MIN_TRAIN_ROUNDS, None, earlier)
        for name in names:
            use(race, RACE, name)
            bundle = race.final_predictions(known, rnd, previous=previous)
            slips = breaks(bundle)
            # the predicted round's own grid is no training data, so the
            # direct model is the one it would be before qualifying
            bundle["before quali"] = race.add_chances(race.predict_round(
                bundle["direct_model"], hidden, rnd, "direct", bundle["direct_features"]))
            lanes = ["blend", "gain", "direct", "before quali"]
            if both_seasons:
                bundle["both seasons"] = race.final_predictions(
                    known, rnd, models="blend", previous=earlier)["blend"]
                lanes.append("both seasons")
            for lane in lanes:
                records.append({"target": "race", "year": year, "round": rnd, "rules": name,
                                "lane": lane, "breaks": slips.get(lane, np.nan),
                                **order_scores(bundle[lane], "finish"),
                                **chance_scores(bundle[lane])})
    return records


def grid_season(year, names, _both_seasons):
    data = pd.read_csv(common.DATA_DIR / f"quali_season_{year}.csv", dtype={"driver_number": str})
    features = grid.build_features(data)
    earlier = grid.previous_season(year, 1, "both")
    records = []
    for rnd in sorted(features["round"].unique()):
        for name in names:
            use(grid, GRID, name)
            bundle = grid.final_predictions(features, rnd, previous=earlier)
            for lane in ("blend", "anchor", "direct"):
                records.append({"target": "qualifying", "year": year, "round": rnd, "rules": name,
                                "lane": lane, **order_scores(bundle[lane], "quali_pos")})
    return records


def season(job):
    target, year, only, both_seasons = job
    common.set_verbosity(0)
    common.set_model_cache(False)
    run, sets = (race_season, RACE) if target == "race" else (grid_season, GRID)
    return pd.DataFrame(run(year, [n for n in sets if n == FREE or not only or n in only], both_seasons))


def interval(values, draws=10_000):
    """The mean and its 95% bootstrap interval over rounds."""
    values = values.dropna().to_numpy()
    means = np.random.default_rng(42).choice(values, (draws, len(values))).mean(axis=1)
    return f"{values.mean():+.3f} [{np.percentile(means, 2.5):+.3f}, {np.percentile(means, 97.5):+.3f}]"


def report(records):
    for (target, lane), rows in records.groupby(["target", "lane"], sort=False):
        metrics = rows.columns[rows.notna().any()].difference(["target", "lane", "year", "round", "rules"],
                                                             sort=False)
        wide = rows.set_index(["year", "round", "rules"])[list(metrics)].unstack("rules")
        print(f"\n{target}, {lane}, {len(wide)} rounds")
        table = rows.groupby("rules", sort=False)[list(metrics)].mean()
        table[["first", "top three", "points"]] = rows.groupby("rules", sort=False)[
            ["first", "top three", "points"]].sum()
        print(table.round(4).to_string())
        for name in table.index.drop(FREE):
            diff = wide["places off"][name] - wide["places off"][FREE]
            seasons = ", ".join(f"{y} {v:+.3f}" for y, v in diff.groupby("year").mean().items())
            print(f"  {name:<18} places off {interval(diff)}  ({seasons})")
            for metric in ("win loss", "podium loss"):
                if metric in metrics:
                    print(f"  {'':<18} {metric} {interval(wide[metric][name] - wide[metric][FREE])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--years", choices=(*YEARS, "all"), default="all")
    parser.add_argument("--rules", nargs="+", help="only these sets (always against the free models)")
    parser.add_argument("--both-seasons", action="store_true",
                        help="also score the race with --train-seasons both (doubles the time)")
    parser.add_argument("--out", type=Path, default=None, help="also save the raw records here")
    args = parser.parse_args()
    periods = YEARS if args.years == "all" else {args.years: YEARS[args.years]}
    pd.set_option("display.width", 200, "display.max_columns", 30)
    jobs = [(target, year, args.rules, args.both_seasons) for target, year in
            product(("race", "qualifying"), sorted((y for p in periods.values() for y in p), reverse=True))]
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        records = pd.concat(pool.map(season, jobs), ignore_index=True)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        records.to_csv(args.out / f"records-{args.years}.csv", index=False)
    for title, years in periods.items():
        print(f"\n===== {title} on {years[0]}-{years[-1]} =====")
        report(records[records["year"].isin(years)])


if __name__ == "__main__":
    main()
