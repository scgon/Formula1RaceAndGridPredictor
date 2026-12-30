"""How good are the milestone models, and are their chances honest?

Runs every model of predict_extras over each season since 2019, a round at a
time and only from what came before it, next to the naive baseline. Reads the
bundled CSVs only.

    python -u experiments/milestone_models/compare.py [--out FILE]

The design (milestone_odds.py: the inputs, the half-lives, the penalty, how many
places to learn from, the final practice for the pole) was chosen on 2019-2022 alone. The seasons to judge it by
are 2023 onwards, which had no part in that. Before 2025 the first retirement and
the fastest lap are derived from the race files (predict_extras.past_seasons), so
rounds whose fastest lap is unknown are left out.

Log loss is per round over all its drivers, lower is better. `flat` gives every
driver the same chance.
"""

import argparse
import contextlib
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"  # the seasons run in parallel instead

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))
import predict_extras as extras  # noqa: E402

CHOSEN_ON = range(2019, 2023)
JUDGED_ON = range(2023, 2027)


def season(year):
    rounds = []
    with contextlib.redirect_stdout(io.StringIO()):
        features = extras.build_features(extras._bundled_milestones(year))
        features = extras.add_championship_columns(features, year, int(features["round"].max()), True)
        history = extras.past_seasons(year)
        for milestone, spec in extras.TARGETS.items():
            model = extras.predictor(features, milestone, history)
            for rec in extras.backtest_records(features, milestone=milestone, history=history):
                if pd.isna(rec["hit"]):
                    continue
                table, _ = extras.predict_round(
                    model, extras.target_rows(features, rec["round"], milestone))
                hit = table[spec["column"]].to_numpy() == 1

                def log_loss(chance):
                    chance = np.clip(chance, 1e-4, 1 - 1e-4)
                    return -np.where(hit, np.log(chance), np.log(1 - chance)).sum()

                rounds.append({
                    "year": year, "milestone": milestone, "round": rec["round"],
                    "model": rec["hit"], "baseline": rec["base"], "said": rec["pick_proba"],
                    "log_loss": log_loss(table["probability"].to_numpy()),
                    "flat": log_loss(np.full(len(table), hit.sum() / len(table)))})
    return pd.DataFrame(rounds)


def interval(values, draws=10_000):
    """The mean and its 95% bootstrap interval over rounds, in percent."""
    values = 100 * values.to_numpy()
    means = np.random.default_rng(42).choice(values, (draws, len(values))).mean(axis=1)
    return f"{values.mean():+.0f} [{np.percentile(means, 2.5):+.0f}, {np.percentile(means, 97.5):+.0f}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=None, help="also save the rounds here")
    args = parser.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rounds = pd.concat(pool.map(season, [*CHOSEN_ON, *JUDGED_ON]))
    if args.out:
        rounds.to_csv(args.out, index=False)
    for title, years in (("JUDGED ON", JUDGED_ON), ("chosen on", CHOSEN_ON), ("of which", JUDGED_ON[-1:])):
        print(f"\n===== {title} {years[0]}-{years[-1]} =====")
        print(f"{'milestone':<12} {'rounds':>6} {'model':>6} {'baseline':>8}  {'difference (95%)':<18} "
              f"{'said':>5}  {'log loss':>8} {'flat':>5}")
        for milestone in extras.TARGETS:
            r = rounds[rounds["year"].isin(years) & (rounds["milestone"] == milestone)]
            print(f"{milestone:<12} {len(r):>6} {r['model'].mean():>6.0%} {r['baseline'].mean():>8.0%}  "
                  f"{interval(r['model'] - r['baseline']):<18} {r['said'].mean():>5.0%}  "
                  f"{r['log_loss'].mean():>8.2f} {r['flat'].mean():>5.2f}")


if __name__ == "__main__":
    main()
