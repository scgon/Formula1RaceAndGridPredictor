"""Export the race pipeline's predictions as JSON for a static site.

Writes, for the latest completed race and the next one on the calendar:

    site/data/race/index.json          which predictions exist, and when they ran
    site/data/race/{year}-{round}.json one race: prediction, backtest, importance

    python scripts/export_predictions.py
    python scripts/export_predictions.py --season 2025 --rounds 5 6 7

The numbers are the ones the web app's race page shows at its default
settings (fast profile, default first backtest round). Everything is
computed before anything is written and the index is written last, so a
failed run leaves the previous export usable. Prediction files hold no
timestamp: unchanged data gives byte-identical files.

`next` is null in the index when there is nothing to predict: the season is
over, or it has no completed round to train on yet.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT / "pipelines", ROOT / "webapp"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import fastf1
import numpy as np
import pandas as pd
import sklearn

import f1_common
import predict_race
import webapp_common

#: Bump when a field is renamed, removed or changes meaning.
SCHEMA_VERSION = 1
PROFILE = "fast"
DECIMALS = 4  # enough to reproduce every displayed number; keeps files small


def clean(value):
    """`value` with numpy types unwrapped, floats rounded and NaN as None —
    JSON has no NaN, and JSON.parse rejects the one Python would write."""
    if isinstance(value, dict):
        return {str(key): clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    if isinstance(value, np.generic):
        value = value.item()
    if value is None or value is pd.NA or (isinstance(value, float) and not np.isfinite(value)):
        return None
    return round(value, DECIMALS) if isinstance(value, float) else value


def position(value):
    """A finishing or grid position as an int, None when there is none."""
    return None if pd.isna(value) else int(value)


def driver_rows(pred, colors):
    """One entry per driver in predicted order (of the gain model, or of the
    direct model when there is no grid), with every lane's prediction."""
    lanes = [lane for lane in ("gain", "direct", "blend") if lane in pred]
    by_driver = {lane: pred[lane].set_index("driver") for lane in lanes}
    rows = []
    for row in pred[lanes[0]].itertuples():
        rows.append({
            "driver": row.driver,
            "team": row.team,
            "color": colors.get(row.team),
            "grid": position(row.grid),
            "finish": position(row.finish),
            "status": row.status if isinstance(row.status, str) and row.status else None,
            "predictions": {lane: {"position": position(frame.at[row.driver, "pred_pos"]),
                                   "projected_finish": frame.at[row.driver, "pred_finish"]}
                            for lane, frame in by_driver.items()},
        })
    return lanes, rows


def backtest_summary(records):
    """Season means per lane, with the same definitions as the race page."""
    if not records:
        return None
    frame = pd.DataFrame(records)
    summary = {}
    for lane in ("gain", "direct", "blend", "grid"):
        summary[lane] = {
            "mae": frame[f"{lane}_mae"].mean(),
            "podium_hit_rate": frame[f"{lane}_podium"].sum() / (3 * len(frame)),
            "winner_hit_rate": frame[f"{lane}_winner"].mean(),
        }
        if lane != "grid":  # the baseline has no correlation or points columns
            summary[lane]["rank_correlation"] = frame[f"{lane}_corr"].mean()
            summary[lane]["podium_points"] = int(frame[f"{lane}_points"].sum())
    return summary


def race_payload(data, year, schedule, *, rnd=None, colors=None):
    """The JSON document for one race; rnd=None means the next race."""
    selection = SimpleNamespace(next=rnd is None, predict_round=rnd)
    target, mode, event = predict_race.resolve_target(selection, year, schedule, data)
    data, resolved_mode = predict_race.add_upcoming_round(data, year, target, mode, event)
    features = predict_race.build_features(data)
    records = predict_race.backtest_records(features, predict_race.MIN_TRAIN_ROUNDS, PROFILE)
    pred = predict_race.final_predictions(
        features, target, PROFILE, models="direct" if resolved_mode == "prequali" else "both")
    lanes, drivers = driver_rows(pred, colors or {})
    actual = features[(features["round"] == target) & (features["finish"] <= 3)]
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "round": target,
        "event": event,
        # post: already run; pre: grid known; prequali: no grid, direct model only
        "mode": resolved_mode,
        # qualifying has run but its results are not published yet
        "grid_pending": mode == "pre" and resolved_mode == "prequali",
        "lanes": lanes,
        "drivers": drivers,
        "actual_podium": list(actual.sort_values("finish")["driver"]) or None,
        "backtest": {"summary": backtest_summary(records), "rounds": records},
        "importance": {
            lane: predict_race.importance_frame(pred, lane)[["feature", "importance"]]
            .to_dict("records") for lane in lanes if lane != "blend"},
        "training": {
            "profile": PROFILE,
            "min_train_rounds": predict_race.MIN_TRAIN_ROUNDS,
            "train_rounds": pred["train"]["round"].nunique(),
            "dataset_rounds": features["round"].nunique(),
            "dataset_rows": len(features),
            # predictions only reproduce exactly on the same version
            "scikit_learn": sklearn.__version__,
        },
    })


def load_season(year=None):
    """(year, schedule, data) of the requested season, or of the current one
    (the previous one until the current season's first race has run)."""
    requested = year or datetime.now().year
    for candidate in ([requested] if year else [requested, requested - 1]):
        schedule = fastf1.get_event_schedule(candidate, include_testing=False)
        data = predict_race.collect_season(candidate, schedule)
        if not data.empty:
            return candidate, schedule, data
    raise SystemExit("no race data available")


def has_upcoming_race(schedule):
    now = f1_common.utc_now()
    races = (f1_common.session_utc(row, "Race") for _, row in schedule.iterrows())
    return any(race is not None and race > now for race in races)


def write_json(path, payload):
    """Write via a temporary file, so a reader never sees half a document."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False,
                              separators=(",", ":")) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def export_race(out, year=None, rounds=None):
    """Export the given rounds, or the latest and next race. Returns the index."""
    year, schedule, data = load_season(year)
    colors = webapp_common.expand_team_aliases(webapp_common._bundled_team_colors(year))
    latest = int(data["round"].max())
    payloads = [race_payload(data, year, schedule, rnd=rnd, colors=colors)
                for rnd in sorted(set(rounds or [latest]))]
    upcoming = None
    if not rounds and has_upcoming_race(schedule):
        upcoming = race_payload(data, year, schedule, colors=colors)
        payloads.append(upcoming)

    def name(payload):
        return f"{payload['season']}-{payload['round']:02d}.json"

    for payload in payloads:
        write_json(out / "race" / name(payload), payload)
    index = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "latest": name(payloads[0]) if not rounds else None,
        "next": name(upcoming) if upcoming else None,
        "races": [{**{key: p[key] for key in ("season", "round", "event", "mode")},
                   "file": name(p)} for p in payloads],
    }
    write_json(out / "race" / "index.json", index)
    return index


def main(argv=None):
    parser = argparse.ArgumentParser(description="Export race predictions as JSON")
    parser.add_argument("--season", type=int, default=None,
                        help="season year (default: the current season, or the previous "
                             "one before its first race)")
    parser.add_argument("--rounds", type=int, nargs="+", default=None,
                        help="export these rounds instead of the latest and next race "
                             "(replaces the index)")
    parser.add_argument("--out", type=Path, default=ROOT / "site" / "data",
                        help="output directory (default: site/data/, where the static site reads it)")
    f1_common.add_verbosity_args(parser)
    f1_common.add_model_cache_args(parser)
    args = parser.parse_args(argv)
    f1_common.apply_verbosity(args)
    f1_common.apply_model_cache(args)
    predict_race.setup()
    index = export_race(args.out, args.season, args.rounds)
    print(f"\nExported to {args.out / 'race'}:")
    for race in index["races"]:
        print(f"  {race['file']}  {race['event']} ({race['mode']})")


if __name__ == "__main__":
    main()
