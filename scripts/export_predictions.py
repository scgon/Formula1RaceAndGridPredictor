"""Export the pipelines' predictions as JSON for a static site.

    site/data/{race,grid,championship,extras,fantasy}/index.json
    site/data/{race,grid,fantasy}/{year}-{round}.json
    site/data/{race,grid}/{year}-{round}-{one|both}.json  the other training seasons
    site/data/race/{year}-{round}[-{one|both}]-no-odds.json  without retirement odds
    site/data/championship/{year}-{round}-{drivers|constructors}.json
    site/data/extras/{year}-{round}-{milestone}.json
    site/data/custom/{year}.json and site/data/custom/app/
    site/data/baselines/index.json and site/data/baselines/{year}.json
    site/data/previous/  the season before, with the same folders except custom

    python scripts/export_predictions.py
    python scripts/export_predictions.py --only race grid
    python scripts/export_predictions.py --season 2025 --rounds 12 13

The custom race has no prediction to export: its page runs the pipeline in the
browser, so `custom` holds what that takes, the entrants of every race and
copies of the pipeline's code and CSVs. It ignores --season and --rounds.

`baselines` holds the simple rules the leaderboard page compares the models
with (scripts/baselines.py), scored on every race and qualifying of the season
that has one before it. It ignores --rounds.

By default each other pipeline exports every completed round of the season it
can predict (the first few have too little before them) and the next one on the
calendar. The championship has no next round (a race that has not run says
nothing about the standings), and the sprint milestones use the sprint weekends
only.

A race or qualifying is predicted twice where possible: from its season's
rounds only ("one") and with the whole season before added ("both"). The file
without a suffix is the pipeline's default for that round; the index entry's
`seasons` names the file of each. A race is also predicted with and without
retirement odds (predict_race --retirement-odds): the default has no suffix, and
the entry's `no_odds` names the files without them the way `seasons` does.

The numbers are the ones the web app shows at its default settings (fast
profile, default first backtest round, $100M fantasy budget). Each pipeline
computes everything before it writes anything and writes its index last, so a
failure leaves that pipeline's previous export usable; the others still run,
and the script then exits with status 1. Prediction files hold no timestamp:
unchanged data gives byte-identical files.

`next` is null in an index when there is nothing to predict: the season is
over, the session has already run, or the prediction needs a qualifying that
has not run yet.
"""

import argparse
import json
import os
import shutil
import sys
import traceback
from datetime import datetime, timezone
from functools import partial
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

import baselines
import f1_common
import predict_championship
import predict_custom_race
import predict_extras
import predict_fantasy
import predict_grid
import predict_race
import webapp_common

#: Bump when a field is renamed, removed or changes meaning.
SCHEMA_VERSION = 4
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


def lane_predictions(frames, key, fields):
    """{driver or team: {lane: {field: value}}} from one frame per lane;
    `fields` maps each exported name to its column."""
    result = {}
    for lane, frame in frames.items():
        for row in frame.to_dict("records"):
            result.setdefault(row[key], {})[lane] = {
                name: position(row[column]) if name == "position" else row[column]
                for name, column in fields.items()}
    return result


def importances(module, pred, lanes):
    """Permutation importance per trained lane (the blend trains nothing)."""
    return {lane: module.importance_frame(pred, lane)[["feature", "importance"]]
            .to_dict("records") for lane in lanes if lane != "blend"}


def training_info(module, **counts):
    return {"profile": PROFILE, "min_train_rounds": module.MIN_TRAIN_ROUNDS, **counts,
            # predictions only reproduce exactly on the same version
            "scikit_learn": sklearn.__version__}


def resolve(module, data, year, schedule, rnd, **extra):
    """The pipeline's own (round, mode, event); rnd=None means the next round."""
    return module.resolve_target(
        SimpleNamespace(next=rnd is None, predict_round=rnd, **extra), year, schedule, data)


def season_info(year, target, features, previous):
    """What the training set of a race or qualifying covers."""
    return {"seasons": ([] if previous is None else [year - 1]) + ([] if target == 1 else [year]),
            # no entry list yet: the drivers are those of last season's final race
            "entrants_assumed": target == 1 and webapp_common.entrants_assumed(features)}


def season_backtest(shared, mode, compute):
    """The backtest records, computed once for all the completed rounds of a
    season: it covers the whole season, whichever round is predicted. `shared`
    is a dict those rounds pass along; an upcoming round adds its own row to
    the data, so it always computes its own."""
    if shared is None or mode != "post":
        return compute()
    if "records" not in shared:
        shared["records"] = compute()
    return shared["records"]


# --- race ---------------------------------------------------------------------

def driver_rows(pred, colors):
    """One entry per driver in predicted order (of the gain model, or of the
    direct model when there is no grid), with every lane's prediction."""
    lanes = [lane for lane in ("gain", "direct", "blend") if lane in pred]
    fields = {"position": "pred_pos", "projected_finish": "pred_finish"}
    fields.update({name: name for name in ("win_chance", "podium_chance", "finish_low", "finish_high")
                   if name in pred[lanes[0]]})
    predictions = lane_predictions({lane: pred[lane] for lane in lanes}, "driver", fields)
    return lanes, [{
        "driver": row.driver,
        "team": row.team,
        "color": colors.get(row.team),
        "grid": position(row.grid),
        "finish": position(row.finish),
        "status": row.status if isinstance(row.status, str) and row.status else None,
        # the same whichever model predicts; None without retirement odds
        "retire_odds": getattr(row, "retire_odds", None),
        "predictions": predictions[row.driver],
    } for row in pred[lanes[0]].itertuples()]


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


def race_payload(data, year, schedule, *, rnd=None, colors=None, shared=None, previous=None,
                 opener=None, retirement_odds=predict_race.RETIREMENT_ODDS):
    """The JSON document for one race; rnd=None means the next race. `previous`
    holds the features of the season before, to train on them too; `opener`
    the same features, for the backtest's first rounds only (see
    predict_race.backtest_records)."""
    target, mode, event = resolve(predict_race, data, year, schedule, rnd)
    data, resolved_mode = predict_race.add_upcoming_round(data, year, target, mode, event)
    features = predict_race.build_features(data)
    if retirement_odds:
        features = predict_race.add_retirement_odds(features, year)
    records = season_backtest(shared, mode, lambda: predict_race.backtest_records(
        features, predict_race.MIN_TRAIN_ROUNDS, PROFILE, previous=previous, opener=opener))
    pred = predict_race.final_predictions(
        features, target, PROFILE, models="direct" if resolved_mode == "prequali" else "both",
        previous=previous)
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
        "retirement_odds": retirement_odds,
        "lanes": lanes,
        "drivers": drivers,
        "actual_podium": list(actual.sort_values("finish")["driver"]) or None,
        "backtest": {"summary": backtest_summary(records), "rounds": records},
        "importance": importances(predict_race, pred, lanes),
        "training": training_info(
            predict_race, **season_info(year, target, features, previous),
            train_rounds=pred["train"]["round"].nunique(),
            dataset_rounds=features["round"].nunique(), dataset_rows=len(features)),
    })


# --- qualifying ---------------------------------------------------------------

def grid_summary(records):
    """Season means per lane, with the same definitions as the qualifying
    page; the last-qualifying baseline only has an error."""
    if not records:
        return None
    frame = pd.DataFrame(records)
    summary = {lane: {
        "mae": frame[f"{lane}_mae"].mean(),
        "podium_hit_rate": frame[f"{lane}_podium"].sum() / (3 * len(frame)),
        "pole_hit_rate": frame[f"{lane}_pole"].mean(),
        "rank_correlation": frame[f"{lane}_corr"].mean(),
        "pole_points": int(frame[f"{lane}_points"].sum()),
    } for lane in ("anchor", "direct", "blend")}
    summary["persistence"] = {"mae": frame["persistence_mae"].mean()}
    return summary


def grid_payload(data, year, schedule, *, rnd=None, colors=None, shared=None, previous=None,
                 opener=None):
    """The JSON document for one qualifying; rnd=None means the next one.
    `previous` and `opener` as for a race."""
    colors = colors or {}
    target, mode, event = resolve(predict_grid, data, year, schedule, rnd)
    data = predict_grid.add_upcoming_round(data, year, target, mode, event)
    features = predict_grid.build_features(data)
    records = season_backtest(shared, mode, lambda: predict_grid.backtest_records(
        features, predict_grid.MIN_TRAIN_ROUNDS, PROFILE, previous=previous, opener=opener))
    pred = predict_grid.final_predictions(features, target, PROFILE, previous=previous)
    lanes = ["anchor", "direct", "blend"]
    predictions = lane_predictions({lane: pred[lane] for lane in lanes}, "driver",
                                   {"position": "pred_pos", "projected_position": "pred_score"})
    pole = features.loc[(features["round"] == target) & (features["quali_pos"] == 1), "driver"]
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "round": target,
        "event": event,
        "mode": mode,  # post: already run; pre: before qualifying
        "lanes": lanes,
        "drivers": [{
            "driver": row.driver,
            "team": row.team,
            "color": colors.get(row.team),
            "last_quali": position(row.quali_pos_last),
            "quali": position(row.quali_pos),
            "predictions": predictions[row.driver],
        } for row in pred["anchor"].itertuples()],
        "actual_pole": None if pole.empty else pole.iloc[0],
        "backtest": {"summary": grid_summary(records), "rounds": records},
        "importance": importances(predict_grid, pred, lanes),
        "training": training_info(
            predict_grid, **season_info(year, target, features, previous),
            train_rounds=pred["train"]["round"].nunique(),
            dataset_rounds=features["round"].nunique(), dataset_rows=len(features)),
    })


# --- championship -------------------------------------------------------------

CHAMPIONSHIP_LANES = ("remaining", "direct", "blend", "baseline")


def championship_backtest(features, championship, colors):
    """The leave-one-season-out backtest, which is the same whichever round
    the standings are projected from."""
    records = predict_championship.backtest_records(
        features, predict_championship.MIN_TRAIN_ROUNDS, PROFILE, "both", championship)
    if not records:
        return {"summary": None, "seasons": [], "rounds": []}
    frame = pd.DataFrame(records)
    entrant = predict_championship.CHAMPIONSHIPS[championship]["entrant"]
    seasons = []
    for season, rows in frame.groupby("season"):
        champion = rows["actual_top1"].iloc[0]
        team = features.loc[(features["year"] == season) & (features[entrant] == champion),
                            "team"].iloc[-1]
        seasons.append({
            "season": season, "champion": champion, "team": team, "color": colors.get(team),
            "forecasts": len(rows), "train_seasons": rows["train_seasons"].iloc[0],
            "lanes": {lane: {
                "mae": rows[f"{lane}_mae"].mean(),
                "champion_hit_rate": rows[f"{lane}_champion"].mean(),
                "first_correct_round": position(
                    rows.loc[rows[f"{lane}_champion"] == 1, "round"].min()),
            } for lane in CHAMPIONSHIP_LANES}})
    return {
        "summary": {lane: {
            "mae": frame[f"{lane}_mae"].mean(),
            "champion_hit_rate": frame[f"{lane}_champion"].mean(),
            "podium_hit_rate": frame[f"{lane}_podium"].sum() / (3 * len(frame)),
            "rank_correlation": frame[f"{lane}_corr"].mean(),
        } for lane in CHAMPIONSHIP_LANES},
        "seasons": seasons,
        "rounds": records,
    }


def championship_payload(features, data, year, schedule, championship, *, rnd,
                         backtest, colors=None):
    """The JSON document for one championship projected as of round `rnd`."""
    colors = colors or {}
    spec = predict_championship.CHAMPIONSHIPS[championship]
    entrant = spec["entrant"]
    target, mode, event = resolve(predict_championship, data, year, schedule, rnd,
                                  min_train_rounds=predict_championship.MIN_TRAIN_ROUNDS)
    pred = predict_championship.final_predictions(features, year, target, PROFILE, "both",
                                                  championship)
    if "error" in pred:
        raise ValueError(pred["error"])
    predictions = lane_predictions({lane: pred[lane] for lane in CHAMPIONSHIP_LANES}, entrant,
                                   {"position": "pred_pos", "points": "pred_final"})
    actual = pred["remaining"].sort_values(["final", spec["tiebreak"]], ascending=[False, True])
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "round": target,
        "event": event,
        "championship": championship,
        "mode": mode,  # post: the season is complete; live: still running
        "rounds_total": int(schedule["RoundNumber"].max()),
        "lanes": list(CHAMPIONSHIP_LANES),
        "entrants": [{
            "name": row[entrant],
            "team": row["team"],
            "color": colors.get(row["team"]),
            "standing": position(row["standings_pos"]),
            "points": row["points_so_far"],
            "points_per_round": row["points_per_round"],
            "final_points": row["final"],
            "predictions": predictions[row[entrant]],
        } for row in pred["remaining"].to_dict("records")],
        "actual_champion": actual.iloc[0][entrant] if mode == "post" else None,
        "backtest": backtest,
        "importance": importances(predict_championship, pred, ("remaining", "direct")),
        "training": training_info(
            predict_championship, train_seasons=pred["train_seasons"],
            dataset_seasons=features["year"].nunique(), dataset_rows=len(features)),
    })


# --- milestones ---------------------------------------------------------------

def extras_payload(data, year, schedule, milestone, *, rnd=None, history=None, colors=None,
                   shared=None, opener=None):
    """The JSON document for one milestone; rnd=None means the next round.
    None when the round has nothing to score, such as a race milestone while
    the qualifying results are not published yet."""
    colors = colors or {}
    spec = predict_extras.TARGETS[milestone]
    target, mode, event = resolve(predict_extras, data, year, schedule, rnd, milestone=milestone)
    if mode != "post":
        upcoming = (
            predict_extras.load_upcoming_round(year, target, event) if mode == "pre"
            else predict_extras.load_upcoming_round_prequali(
                year, target, event, data[data["round"] == data["round"].max()]))
        data = pd.concat([data[data["round"] != target], upcoming], ignore_index=True)
    features = predict_extras.build_features(data)
    if milestone == "champion":
        features = predict_extras.add_championship_columns(
            features, year, int(schedule["RoundNumber"].max()),
            predict_extras.season_complete(year, schedule))
    # before the backtest, which cannot handle a round without candidates
    pred = predict_extras.final_predictions(features, target, PROFILE, milestone, history)
    if "error" in pred:
        print(f"{milestone}, round {target}: {pred['error']}")
        return None
    records = season_backtest(shared, mode, lambda: predict_extras.backtest_records(
        features, predict_extras.MIN_TRAIN_ROUNDS, PROFILE, milestone, history, opener))
    summary = None
    if records:
        frame = pd.DataFrame(records)
        # for the podium the rates are the share of the three picks that were right
        summary = {"rounds_scored": int(frame["hit"].notna().sum()),
                   "hit_rate": frame["hit"].mean(),
                   "top3_hit_rate": frame["top3"].mean(),
                   "baseline_hit_rate": frame["base"].mean(),
                   "points": round(f1_common.CALL_POINTS * frame["hit"].sum())}
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "round": target,
        "event": event,
        "milestone": milestone,
        "label": spec["label"],
        # post: already run; pre: grid known; prequali: before qualifying
        "mode": mode,
        "drivers": [{
            "driver": row.driver,
            "team": row.team,
            "color": colors.get(row.team),
            "rank": row.pred_rank,
            "probability": row.probability,
        } for row in pred["table"].itertuples()],
        "picks": pred["picks"],  # three for the podium, one for the others
        "baseline_picks": pred["baseline"],
        "baseline_rule": spec["baseline_note"],
        "actual": pred["actual"] or None,  # several for the podium or a tie
        "backtest": {"summary": summary, "rounds": records},
        "importance": predict_extras.importance_frame(pred)[["feature", "importance"]]
        .to_dict("records"),
        "training": training_info(
            predict_extras, train_rounds=pred["train_rounds"],
            dataset_rounds=features["round"].nunique(), dataset_rows=len(features)),
    })


# --- fantasy ------------------------------------------------------------------

def lineup(team):
    """A roster by name; prices and points per asset are in the boards."""
    if team is None:
        return None
    return {"drivers": [d["name"] for d in team["drivers"]],
            "constructors": [c["name"] for c in team["constructors"]],
            **{key: team[key] for key in ("drs", "cost", "remaining", "points", "actual_points")}}


def fantasy_payload(data, year, schedule, *, rnd=None, colors=None, shared=None):
    """The JSON document for one fantasy round; rnd=None means the next one.
    `lineups` holds the best teams of every model, best first, all for the
    default budget."""
    colors = colors or {}
    budget = predict_fantasy.DEFAULT_BUDGET
    target, mode, event = resolve(predict_fantasy, data, year, schedule, rnd)
    # the fantasy pipeline reads the race pipeline's frame, loaders included
    data, resolved_mode = predict_race.add_upcoming_round(data, year, target, mode, event)
    features = predict_fantasy.build_features(data, year=year)
    records = season_backtest(shared, mode, lambda: predict_fantasy.backtest_records(
        features, predict_fantasy.MIN_TRAIN_ROUNDS, PROFILE, budget=budget, year=year))
    pred = predict_fantasy.final_predictions(features, target, PROFILE, budget=budget, year=year)
    lanes = ["direct", "delta", "blend"]
    fields = {"points": "pred_points"}
    drivers = lane_predictions({lane: pred[lane] for lane in lanes}, "driver", fields)
    teams = lane_predictions({lane: pred[f"c_{lane}"] for lane in lanes}, "team", fields)
    # the pipeline picks teams for the other two models only
    prices = pred["prices"]
    delta = predict_fantasy.optimize_team(
        pred["delta"], pred["c_delta"], prices["drivers"], prices["constructors"], budget=budget)
    lineups = {
        "direct": [pred["team_optimal"], *pred["alternatives"]],
        "delta": [delta["optimal"], *delta["alternatives"]],
        "blend": [pred["blend_team"], *pred["blend_alternatives"]],
    }
    summary = None
    if records:
        frame = pd.DataFrame(records)
        dream = frame["dream_pts"].sum()
        summary = {
            **{f"{name}_points": frame[column].sum() for name, column in (
                ("model", "model_pts"), ("blend", "blend_pts"),
                ("baseline", "base_pts"), ("dream", "dream_pts"))},
            "capture_rate": frame["model_pts"].sum() / dream if dream > 0 else None,
            "mae": frame["mae"].mean(),
            "rank_correlation": frame["rank_corr"].mean(),
        }
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "round": target,
        "event": event,
        "mode": resolved_mode,
        "grid_pending": mode == "pre" and resolved_mode == "prequali",
        "budget": budget,
        # bundled: the official feed had no prices for this round
        "price_source": ("official" if predict_fantasy.official_price_snapshot(year, target)
                         else "bundled"),
        "lanes": lanes,
        "recommended_lane": pred["main_mode"],
        "drivers": [{
            "driver": row.driver, "team": row.team, "color": colors.get(row.team),
            "price": row.price, "actual_points": row.actual_points,
            "predictions": drivers[row.driver],
        } for row in pred["d_board"].itertuples()],
        "constructors": [{
            "team": row.team, "color": colors.get(row.team),
            "price": row.price, "actual_points": row.actual_points,
            "predictions": teams[row.team],
        } for row in pred["c_board"].itertuples()],
        "lineups": {
            **{lane: [lineup(team) for team in lineups[lane]] for lane in lanes},
            "dream": lineup(pred["actual_dream"]),
        },
        "backtest": {"summary": summary, "rounds": records},
        "importance": importances(predict_fantasy, pred, lanes),
        "training": training_info(
            predict_fantasy, train_rounds=pred["train_rounds"],
            dataset_rounds=features["round"].nunique(), dataset_rows=len(features)),
    })


# --- loading and writing ------------------------------------------------------

def load_season(module, year=None):
    """(year, schedule, data) of the requested season, or of the current one
    (the previous one until the current season's first race is in). The race
    and qualifying pipelines can open a season from the one before it, so
    they already switch while its first weekend is under way."""
    requested = year or datetime.now().year
    for candidate in ([requested] if year else [requested, requested - 1]):
        schedule = fastf1.get_event_schedule(candidate, include_testing=False)
        data = module.collect_season(candidate, schedule)
        opener_ready = getattr(module, "opener_ready", None)
        if not data.empty or (opener_ready and opener_ready(candidate, schedule)):
            return candidate, schedule, data
    raise SystemExit("not enough race data available")


def season_colors(year):
    """The bundled team colors, last season's until this one has its own."""
    return webapp_common.expand_team_aliases(webapp_common._bundled_team_colors(year)
                                             or webapp_common._bundled_team_colors(year - 1))


def next_round(module, data, year, schedule, **extra):
    """The upcoming round the pipeline can predict now, None (with its
    reason printed) when there is none."""
    try:
        return resolve(module, data, year, schedule, None, **extra)[0]
    except SystemExit as reason:
        print(f"no next prediction: {reason}")
        return None


def write_json(path, payload):
    """Write via a temporary file, so a reader never sees half a document."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False,
                              separators=(",", ":")) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def file_name(payload):
    parts = [str(payload["season"]), f"{payload['round']:02d}"]
    parts += [payload[key] for key in ("championship", "milestone") if key in payload]
    return "-".join(parts) + ".json"


def write_export(folder, payloads, latest, upcoming, season, first_round, variants=None):
    """Write the prediction files, then the index naming them. Early in a
    season there may be none; the page then says that they start by
    `first_round`, the first round that can be reviewed. `variants` maps the
    file of a payload to its versions, by the index field that lists them:
    {"seasons" or "no_odds": {"one" or "both": (file, payload)}}."""
    for payload in payloads:
        write_json(folder / file_name(payload), payload)
    for versions in (variants or {}).values():
        for files in versions.values():
            for file, payload in files.values():
                write_json(folder / file, payload)
    keys = ("season", "round", "event", "championship", "milestone", "mode")
    index = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "season": season,
        "previous": None,  # see export_kind
        "first_round": first_round,
        "latest": latest,
        "next": upcoming,
        "races": [{**{key: p[key] for key in keys if key in p}, "file": file_name(p),
                   **{field: {choice: file for choice, (file, _) in files.items()}
                      for field, files in (variants or {}).get(file_name(p), {}).items() if files}}
                  for p in payloads],
    }
    write_json(folder / "index.json", index)
    return index


def predictable(rounds, before):
    """The completed rounds with at least `before` rounds to learn from; none
    at the start of a season."""
    return sorted(int(rnd) for rnd in rounds)[before:]


def export_weekends(kind, module, build, out, year, rounds, before=1):
    """Export the given rounds, or all completed ones and the next, of a
    pipeline with one prediction per weekend. Returns the index."""
    year, schedule, data = load_season(module, year)
    colors = season_colors(year)
    shared = {}
    payloads = [build(data, year, schedule, rnd=rnd, colors=colors, shared=shared)
                for rnd in sorted(set(rounds or predictable(data["round"].unique(), before)))]
    latest = file_name(payloads[-1]) if payloads and not rounds else None
    upcoming = None
    if (not rounds and data["round"].nunique() >= before
            and next_round(module, data, year, schedule) is not None):
        upcoming = build(data, year, schedule, colors=colors)
        payloads.append(upcoming)
    return write_export(out / kind, payloads, latest,
                        file_name(upcoming) if upcoming else None, year, before + 1)


def export_by_seasons(kind, module, build, out, year, rounds, other=None):
    """Like export_weekends, for the pipelines that can add the season before
    to their training set: each round is predicted with and without it. `other`
    builds a second version of every one of those predictions, as
    (index field, file suffix, build)."""
    year, schedule, data = load_season(module, year)
    colors = season_colors(year)
    earlier = module.previous_season(year, 1, "both")
    completed = sorted(int(rnd) for rnd in data["round"].unique())
    shared = {}  # the season's backtest, per training seasons and version
    versions = [("seasons", "", build)] + ([other] if other else [])
    payloads, variants = [], {}

    def add(rnd):
        """Predict one round (None: the next) in each possible way. Returns its file."""
        target = rnd or next_round(module, data, year, schedule)
        if target is None:
            return None
        choices = []
        if sum(done < target for done in completed) >= module.MIN_ROUNDS_ONE_SEASON:
            choices.append("one")
        if earlier is not None:
            choices.append("both")
        if not choices:
            return None
        default = ("both" if f1_common.trains_on_both("auto", target, module.PREVIOUS_SEASON_UNTIL)
                   else "one")
        if default not in choices:
            default = choices[0]
        files = {field: {} for field, _, _ in versions}
        for field, suffix, version in versions:
            for choice in choices:
                payload = version(data, year, schedule, rnd=rnd, colors=colors,
                                  shared=shared.setdefault((field, choice), {}) if rnd else None,
                                  previous=earlier if choice == "both" else None,
                                  # the backtest's first rounds learn from the season
                                  # before whatever the choice: this season alone has
                                  # too few races before them
                                  opener=earlier)
                name = file_name(payload)
                if field == "seasons" and choice == default:
                    payloads.append(payload)
                    main = name
                name = name.replace(".json", ("" if choice == default else f"-{choice}") + f"{suffix}.json")
                files[field][choice] = (name, payload)
        variants[main] = files
        return main

    latest = None
    for rnd in sorted(set(rounds or completed)):
        latest = add(rnd) or latest
    upcoming = None if rounds else add(None)
    first = 1 if earlier is not None else module.MIN_ROUNDS_ONE_SEASON + 1
    return write_export(out / kind, payloads, None if rounds else latest, upcoming, year, first,
                        variants)


def export_race(out, year=None, rounds=None):
    return export_by_seasons("race", predict_race, race_payload, out, year, rounds,
                             ("no_odds", "-no-odds", partial(race_payload, retirement_odds=False)))


def export_grid(out, year=None, rounds=None):
    return export_by_seasons("grid", predict_grid, grid_payload, out, year, rounds)


def export_fantasy(out, year=None, rounds=None):
    return export_weekends("fantasy", predict_fantasy, fantasy_payload, out, year, rounds)


def export_championship(out, year=None, rounds=None):
    """`latest` maps each championship to its file; `next` is always null."""
    module = predict_championship
    # a projection needs MIN_TRAIN_ROUNDS completed rounds before its own
    year, schedule, data = load_season(module, year)
    colors = season_colors(year)
    payloads, latest = [], dict.fromkeys(module.CHAMPIONSHIPS)
    wanted = sorted(set(rounds or predictable(data["round"].unique(), module.MIN_TRAIN_ROUNDS)))
    for championship in module.CHAMPIONSHIPS if wanted else ():
        features = module.load_feature_seasons(year, data, schedule, championship=championship)
        backtest = championship_backtest(features, championship, colors)
        for rnd in wanted:
            payloads.append(championship_payload(features, data, year, schedule, championship,
                                                 rnd=rnd, backtest=backtest, colors=colors))
        latest[championship] = file_name(payloads[-1])
    return write_export(out / "championship", payloads, None if rounds else latest, None,
                        year, module.MIN_TRAIN_ROUNDS + 1)


def export_extras(out, year=None, rounds=None):
    """`latest` and `next` map each milestone to its file, or to null."""
    year, schedule, data = load_season(predict_extras, year)
    colors = season_colors(year)
    history = predict_extras.champion_history(year)
    # the backtest's first rounds learn from the season before
    opener = predict_extras.previous_season(year)
    completed = set(data["round"])
    sprints = set(data.loc[data["sprint_quali_pos"].notna(), "round"])
    payloads, latest, upcoming = [], {}, {}
    for milestone in predict_extras.TARGETS:
        sprint = milestone.startswith("sprint_")
        shared = {}

        def build(rnd):
            payload = extras_payload(data, year, schedule, milestone, rnd=rnd, colors=colors,
                                     history=history if milestone == "champion" else None,
                                     shared=shared, opener=opener)
            if payload is not None:
                payloads.append(payload)
            return payload and file_name(payload)

        if rounds:
            for rnd in sorted(set(rounds)):
                if not sprint or rnd in sprints or rnd not in completed:
                    build(rnd)
            continue
        eligible = sprints if sprint else completed
        # the champion model learns from past seasons, so it needs no round before
        files = [build(rnd) for rnd in predictable(eligible, 0 if milestone == "champion" else 1)]
        latest[milestone] = files[-1] if files else None
        rnd = (next_sprint(schedule) if sprint
               else next_round(predict_extras, data, year, schedule, milestone=milestone))
        upcoming[milestone] = build(rnd) if rnd is not None else None
    return write_export(out / "extras", payloads, None if rounds else latest,
                        None if rounds else upcoming, year, 2)


def next_sprint(schedule):
    """The next sprint weekend's round, which may not be the next round."""
    now = f1_common.utc_now()
    for _, row in schedule.iterrows():
        race = f1_common.session_utc(row, "Race")
        if race is not None and race > now and predict_extras.is_sprint_weekend(row):
            return int(row["RoundNumber"])
    return None


#: What the custom-race pipeline needs to run, next to the season CSVs.
CUSTOM_MODULES = ("f1_common.py", "retirements.py", "predict_race.py", "predict_custom_race.py")


def custom_payload(season, colors):
    """Every race of one bundled season with its entrants in grid order (a
    driver without a grid position last). `points` are the driver's title
    points before the race, sprints included."""
    data = predict_custom_race.load_season(season).sort_values(["round", "grid", "driver_number"])
    won = (data["points"].fillna(0)
           + data["sprint_finish"].map(predict_extras._sprint_points(season)).fillna(0))
    data["points_before"] = won.groupby(data["driver"]).cumsum() - won
    return {
        "schema_version": SCHEMA_VERSION,
        "season": season,
        "races": [{
            "round": int(rnd),
            "event": str(race["event"].iloc[0]),
            "drivers": [{
                "driver": row["driver"], "team": row["team"], "color": colors.get(row["team"]),
                "grid": position(row["grid"]), "finish": position(row["finish"]),
                "status": clean(row["status"]), "points": clean(row["points_before"]),
            } for _, row in race.iterrows()],
        } for rnd, race in data.groupby("round")],
    }


def export_custom(out, year=None, rounds=None):
    """The first bundled season only trains: nothing comes before it."""
    folder = out / "custom"
    years = predict_custom_race.bundled_years()
    files = [f"pipelines/{name}" for name in CUSTOM_MODULES] + [f"data/season_{y}.csv" for y in years]
    for payload in [custom_payload(y, season_colors(y)) for y in years[1:]]:
        write_json(folder / f"{payload['season']}.json", payload)
    for name in files:
        (folder / "app" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f1_common.BASE_DIR / name, folder / "app" / name)
    index = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seasons": years[1:],
        "files": files,
    }
    write_json(folder / "index.json", index)
    return index


# --- baselines ----------------------------------------------------------------

def baselines_payload(year, race, grid):
    """The simple rules' records of one season, for the leaderboard page."""
    return clean({
        "schema_version": SCHEMA_VERSION,
        "season": year,
        "race": baselines.race_records(race, year),
        "grid": baselines.grid_records(grid, year),
    })


def export_baselines(out, year=None, rounds=None):
    year, _, race = load_season(predict_race, year)
    _, _, grid = load_season(predict_grid, year)
    folder = out / "baselines"
    payload = baselines_payload(year, race, grid)
    write_json(folder / f"{year}.json", payload)
    index = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "season": year,
        "previous": None,  # see export_kind
        "file": f"{year}.json",
        "races": [],
    }
    write_json(folder / "index.json", index)
    return index


EXPORTS = {
    "race": export_race,
    "grid": export_grid,
    "championship": export_championship,
    "extras": export_extras,
    "fantasy": export_fantasy,
    "custom": export_custom,
    "baselines": export_baselines,
}


def export_kind(kind, out, year=None, rounds=None, keep_previous=False):
    """Export one pipeline. Without a season or rounds that is the current
    season, and the one before it into `previous/`, which has the same layout.
    Only then does the current index name that season: the pages load nothing
    of it until a reader asks. `keep_previous` reuses the files of an earlier
    run, if they are of that season."""
    index = EXPORTS[kind](out, year, rounds)
    if kind == "custom" or year or rounds:
        return index
    previous = index["season"] - 1
    # a season that isn't bundled would take hundreds of downloads
    if previous in webapp_common.bundled_years(kind):
        done = out / "previous" / kind / "index.json"
        if not (keep_previous and done.exists()
                and json.loads(done.read_text(encoding="utf-8")).get("season") == previous):
            print(f"\n{kind}: the previous season, {previous}")
            EXPORTS[kind](out / "previous", previous, None)
        index["previous"] = previous
        write_json(out / kind / "index.json", index)
    return index


def main(argv=None):
    parser = argparse.ArgumentParser(description="Export predictions as JSON")
    parser.add_argument("--only", choices=list(EXPORTS), nargs="+", default=list(EXPORTS),
                        help="export only these pipelines (default: all)")
    parser.add_argument("--season", type=int, default=None,
                        help="season year (default: the current season, or the previous "
                             "one before its first race)")
    parser.add_argument("--rounds", type=int, nargs="+", default=None,
                        help="export these rounds instead of all completed ones and the next "
                             "(replaces the index)")
    parser.add_argument("--out", type=Path, default=ROOT / "site" / "data",
                        help="output directory (default: site/data/, where the static site reads it)")
    parser.add_argument("--keep-previous", action="store_true",
                        help="don't export the previous season again if its files are there "
                             "(they only change with its data or the code)")
    f1_common.add_verbosity_args(parser)
    f1_common.add_model_cache_args(parser)
    args = parser.parse_args(argv)
    f1_common.apply_verbosity(args)
    f1_common.apply_model_cache(args)
    predict_race.setup()
    failed = []
    for kind in args.only:
        try:
            index = export_kind(kind, args.out, args.season, args.rounds, args.keep_previous)
        except (Exception, SystemExit):  # the pipelines exit on a round they cannot predict
            traceback.print_exc()
            failed.append(kind)
            continue
        print(f"\nExported to {args.out / kind}:")
        for race in index.get("races", []):
            print(f"  {race['file']}  {race['event']} ({race['mode']})")
        if "seasons" in index:
            print(f"  {index['seasons'][0]} to {index['seasons'][-1]}, {len(index['files'])} files to run")
    if failed:
        sys.exit(f"\nExport failed, previous files kept: {', '.join(failed)}")


if __name__ == "__main__":
    main()
