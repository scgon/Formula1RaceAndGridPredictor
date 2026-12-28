"""Does training on the previous season help the race and qualifying models?

The pipelines' own rolling backtests are run once per training setup, so the
features, predictions and metrics are identical and only the training rows
differ. Reads the bundled CSVs only (no downloads) and changes no pipeline.

    python -u experiments/previous_season_training/compare.py [--out DIR]

Setups (each still uses this season's rounds before the predicted one):
  current         this season only, a renamed team counting as two (what the
                  pipelines did before this comparison)
  current_names   this season only, with one id per team (the pipelines'
                  --train-seasons one)
  current_hl40    current_names with a 40-round recency half-life (control)
  pooled_hl10     + previous season, 10-round recency half-life (the live one)
  pooled_hl40     + previous season, 40-round half-life (--train-seasons both)
  previous_only   previous season alone, never updated during the season
"""

import argparse
import contextlib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# The fits are tiny: one thread each, with the seasons in parallel processes,
# is much faster than several threads per fit. Must be set before sklearn loads.
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))
import f1_common as common  # noqa: E402
import predict_grid as grid  # noqa: E402
import predict_race as race  # noqa: E402

SETUPS = {  # name: (previous season, this season, one id per team, half-life)
    "current": (False, True, False, 10.0),
    "current_names": (False, True, True, 10.0),
    "current_hl40": (False, True, True, 40.0),
    "pooled_hl10": (True, True, True, 10.0),
    "pooled_hl40": (True, True, True, 40.0),
    "previous_only": (True, False, True, 10.0),
}
PIPELINES = {
    "race": (race, "season_{}.csv", ("gain", "direct", "blend"), "grid"),
    "quali": (grid, "quali_season_{}.csv", ("anchor", "direct", "blend"), "persistence"),
}


def load(module, pattern, year):
    data = pd.read_csv(common.DATA_DIR / pattern.format(year), dtype={"driver_number": str})
    return module.build_features(data)


def make_train_model(module, previous, setup):
    """A train_model that picks its rows according to `setup`."""
    use_previous, use_current, _, half_life = setup

    def train_model(features, target_round, mode, profile="fast", _previous=None):
        train = common.training_rounds(features, target_round, previous if use_previous else None)
        if not use_current:
            train = train[train["round"] < 0]
        if module is race:
            train = train[train["finish"].notna() & train["grid"].notna()]
            target = train["finish"] - (train["grid"] if mode == "gain" else 0)
        else:
            train = train[train["quali_pos"].notna()]
            if mode == "anchor":
                train = train[train["quali_pos_last"].notna()]
            target = train["quali_pos"] - (train["quali_pos_last"] if mode == "anchor" else 0)
        if train.empty:
            raise ValueError(f"no training data before round {target_round}")
        used = module.usable_features(train)
        categorical = [used.index(n) for n in ("team_id", "circuit_type_id") if n in used]
        key = train["round"].to_numpy()
        model, tuned = common.train_or_load(
            "experiment", train[used].to_numpy(dtype=float), target.to_numpy(dtype=float),
            key, profile=profile, categorical_features=categorical or None,
            sample_weight=common.recency_sample_weights(key, half_life))
        return model, train, used, tuned

    return train_model


@contextlib.contextmanager
def patched(module, function):
    original = module.train_model
    module.train_model = function
    try:
        yield
    finally:
        module.train_model = original


def run(kind, year):
    common.set_verbosity(0)
    common.set_model_cache(False)
    module, pattern, _, _ = PIPELINES[kind]
    current, previous = load(module, pattern, year), load(module, pattern, year - 1)
    rows = []
    for name, setup in SETUPS.items():
        features = current if setup[2] else current.assign(
            team_id=pd.factorize(current["team"])[0])
        function = make_train_model(module, previous, setup)
        with patched(module, function):
            records = module.backtest_records(features, 0)
        rows += [{"kind": kind, "year": year, "setup": name, **r} for r in records]
    # these two must reproduce the pipeline exactly
    for name, earlier in (("current_names", None), ("pooled_hl40", previous)):
        live = module.backtest_records(current, 0, previous=earlier)
        mine = [r for r in rows if r["setup"] == name]
        for a, b in zip(live, mine, strict=True):
            for field, value in a.items():
                same = value == b[field] or (pd.isna(value) and pd.isna(b[field]))
                assert same, (kind, year, a["round"], field, value, b[field])
    return rows


def paired(frame, metric, setup, reference="current", draws=10000):
    """Mean difference to `reference` over the same rounds, with a 95% bootstrap
    interval over rounds."""
    wide = frame.pivot(index=["year", "round"], columns="setup", values=metric)
    diff = (wide[setup] - wide[reference]).dropna()
    rng = np.random.default_rng(42)
    means = rng.choice(diff.to_numpy(), (draws, len(diff))).mean(axis=1)
    by_year = diff.groupby("year").mean()
    return diff.mean(), *np.percentile(means, [2.5, 97.5]), int((by_year < 0).sum()), len(by_year)


def report(results):
    for kind, (_, _, lanes, baseline) in PIPELINES.items():
        frame = results[results["kind"] == kind]
        hit = "winner" if kind == "race" else "pole"
        both = frame.pivot(index=["year", "round"], columns="setup", values="blend_mae").dropna()
        frame = frame.set_index(["year", "round"]).loc[both.index].reset_index()
        spans = {
            "live window (6+ rounds in, the pipelines' default)": frame[frame["round"] >= 6],
            "early season (before round 6)": frame[frame["round"] < 6],
        }
        for label, part in spans.items():
            n = len(part.drop_duplicates(["year", "round"]))
            print(f"\n=== {kind}: {label}, {n} rounds ===")
            table = part.groupby("setup")[[f"{x}_mae" for x in lanes]
                                          + [f"blend_{hit}", "blend_podium"]].mean()
            print(table.loc[list(SETUPS)].round(3).to_string())
            print(f"baseline MAE ({baseline}): {part.groupby('setup')[f'{baseline}_mae'].mean().iloc[0]:.3f}")
            for setup in list(SETUPS)[1:]:
                for lane in lanes:
                    d, lo, hi, won, years = paired(part, f"{lane}_mae", setup)
                    print(f"  {setup:14s} {lane:7s} MAE {d:+.3f}  [{lo:+.3f}, {hi:+.3f}]"
                          f"  better in {won}/{years} seasons")
        print(f"\n{kind}: blend MAE per season, live window")
        print(spans[list(spans)[0]].pivot_table(index="year", columns="setup", values="blend_mae")
              [list(SETUPS)].round(3).to_string())


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--years", type=int, nargs="+", default=list(range(2019, 2027)))
    parser.add_argument("--jobs", type=int, default=4, help="seasons to run at once")
    parser.add_argument("--only", nargs=2, metavar=("KIND", "YEAR"), help=argparse.SUPPRESS)
    parser.add_argument("--out", type=Path, help="also save the per-round records here")
    args = parser.parse_args()
    if args.only:  # one job of the parallel run below
        kind, year = args.only
        pd.DataFrame(run(kind, int(year))).to_pickle(args.out)
        return
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(args.jobs) as pool:
        def job(spec):
            path = Path(tmp) / "{}_{}.pkl".format(*spec)
            subprocess.run([sys.executable, __file__, "--only", spec[0], str(spec[1]),
                            "--out", str(path)], check=True)
            print(*spec, "done", flush=True)
            return pd.read_pickle(path)

        specs = [(kind, year) for kind in PIPELINES for year in args.years]
        results = pd.concat(pool.map(job, specs), ignore_index=True)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        results.to_csv(args.out / "records.csv", index=False)
    report(results)


if __name__ == "__main__":
    main()
