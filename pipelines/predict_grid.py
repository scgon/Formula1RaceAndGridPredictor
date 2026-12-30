"""Qualifying/grid prediction: anchor model (change vs last quali) vs direct
model (absolute position), baselined against last-quali persistence. Whenever
both lanes train, their raw projections are also averaged into a third,
blended prediction (no fit of its own — the mean of the anchor lane's
last-quali-anchored score and the direct lane's absolute one, re-ranked).
Features use whatever has run before qualifying: FP1/FP2 always, plus sprint
qualifying, FP3 and the sprint race when those sessions have already
happened — they are never mandatory, so predictions work the day before
qualifying too (relying on Friday practice and historical form there).
Shared machinery lives in f1_common.py.

Driver history is keyed on the driver code (a mid-season substitution starts
fresh), with a `rounds_before` experience feature for rookies, a rolling
teammate head-to-head (h2h_quali_season: the quali margin against whoever
shared the garage that round), a circuit-type categorical (street / power /
technical / balanced) and recency-weighted training fits (recent rounds
count more). Each input may push a prediction one way only, so that a slower
lap or worse form isn't learned as an advantage (ONE_WAY).
"""

import argparse
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import fastf1

import f1_common as common

MIN_TRAIN_ROUNDS = common.MIN_TRAIN_ROUNDS
SEASON_CSV = "quali_season_{year}.csv"
#: Last round for which --train-seasons auto adds the previous season. None is
#: always: it improves qualifying predictions throughout the season (measured by
#: experiments/previous_season_training).
PREVIOUS_SEASON_UNTIL = None
#: Completed rounds needed before a prediction from this season alone: the anchor
#: model learns from the change between two qualifyings.
MIN_ROUNDS_ONE_SEASON = 2
PRACTICE_BUFFER = timedelta(hours=2)
PRACTICE_SESSIONS = ("FP1", "FP2")
FP3_SESSIONS = ("FP3",)
NEUTRAL_POSITION = 11.5

PRACTICE_COLS = ["fp_race_pace_delta", "fp_best_delta", "fp_laps"]
FP3_COLS = ["fp3_race_pace_delta", "fp3_best_delta", "fp3_laps"]
SPRINT_QUALI_COLS = ["sprint_quali_pos", "sprint_quali_delta"]
SPRINT_RACE_COLS = ["sprint_finish", "sprint_gain"]

FEATURES = [
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
    "team_fp_best_delta",
    "team_fp_race_pace_delta",
    "fp3_best_delta",
    "fp3_race_pace_delta",
    "fp3_laps",
    "team_fp3_best_delta",
    "team_fp3_race_pace_delta",
    "sprint_quali_pos",
    "sprint_quali_delta",
    "sprint_finish",
    "sprint_gain",
    "quali_pos_last",
    "quali_form_3",
    "quali_form_season",
    "team_quali_form_3",
    "team_quali_form_season",
    "driver_points_before",
    "team_points_before",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "team_id",
]

#: Which way each input may push the predicted place (f1_common.one_way): 1 = a
#: higher value never helps, -1 = it never hurts, not listed = free. Measured by
#: experiments/monotonic_constraints.
PLACE_RULES = {
    **dict.fromkeys(("fp_best_delta", "fp_race_pace_delta",
                     "team_fp_best_delta", "team_fp_race_pace_delta",
                     "fp3_best_delta", "fp3_race_pace_delta",
                     "team_fp3_best_delta", "team_fp3_race_pace_delta",
                     "sprint_quali_pos", "sprint_quali_delta", "sprint_finish",
                     "quali_pos_last", "quali_form_3", "quali_form_season",
                     "team_quali_form_3", "team_quali_form_season"), 1),
    **dict.fromkeys(("driver_points_before", "team_points_before", "h2h_quali_season"), -1),
}
#: The rules of each model. The anchor model predicts the change since the last
#: qualifying, and the worse that was, the more there is to win back.
ONE_WAY = {"anchor": {**PLACE_RULES, "quali_pos_last": -1}, "direct": PLACE_RULES}

RAW_COLUMNS = [
    "round",
    "event",
    "driver_number",
    "driver",
    "team",
    "quali_pos",
    "quali_time",
    "quali_delta",
    "points",
] + PRACTICE_COLS + FP3_COLS + SPRINT_QUALI_COLS + SPRINT_RACE_COLS

setup = common.setup
utc_now = common.utc_now
session_utc = common.session_utc


def practice_done_by(row, now):
    for name in ("Practice 2", "Practice 1"):
        utc = session_utc(row, name)
        if utc is not None and utc < now - PRACTICE_BUFFER:
            return True
    return False


def practice_entrants(year, round_number, sessions=PRACTICE_SESSIONS):
    for identifier in sessions:
        try:
            session = fastf1.get_session(year, round_number, identifier)
            session.load(laps=False, telemetry=False, weather=False, messages=False)
            if not session.results.empty:
                return session.results
        except Exception:
            continue
    return None


def sprint_quali_features(year, round_number):
    try:
        sq = fastf1.get_session(year, round_number, "SQ")
        sq.load(laps=True, telemetry=False, weather=False, messages=False)
        laps = sq.laps
        if laps is not None and not laps.empty:
            clean = laps[laps["LapTime"].notna() & (laps["Deleted"] != True)]
            if not clean.empty:
                best = clean.groupby(clean["DriverNumber"].astype(str))["LapTime"].min()
                if not best.empty:
                    return pd.DataFrame({
                        "sprint_quali_pos": best.rank(method="min").astype(float),
                        "sprint_quali_delta": (best - best.min()).dt.total_seconds(),
                    })
    except Exception:
        pass
    try:
        sprint = fastf1.get_session(year, round_number, "S")
        sprint.load(laps=False, telemetry=False, weather=False, messages=False)
        results = sprint.results
        if not results.empty and results["GridPosition"].notna().any():
            pos = {}
            for num in results.index:
                grid = results.at[num, "GridPosition"]
                pos[str(num)] = float(grid) if pd.notna(grid) and grid > 0 else np.nan
            return pd.DataFrame({
                "sprint_quali_pos": pd.Series(pos),
                "sprint_quali_delta": np.nan,
            })
    except Exception:
        pass
    return pd.DataFrame()


def sprint_race_features(year, round_number):
    """Sprint race result — usable once the sprint has run (Saturday
    morning on sprint weekends, hours before qualifying); NaN/absent
    before that. Sprint quali position comes from sprint_quali_features."""
    try:
        sprint = fastf1.get_session(year, round_number, "S")
        sprint.load(laps=False, telemetry=False, weather=False, messages=False)
        results = sprint.results
        if results.empty or results["Position"].isna().all():
            return pd.DataFrame()
    except Exception:
        return pd.DataFrame()
    rows = {}
    for num in results.index:
        row = results.loc[num]
        grid = row["GridPosition"]
        grid = float(grid) if pd.notna(grid) and grid > 0 else np.nan
        finish = row["Position"]
        finish = float(finish) if pd.notna(finish) else np.nan
        rows[str(num)] = {
            "sprint_finish": finish,
            "sprint_gain": grid - finish if pd.notna(grid) and pd.notna(finish) else np.nan,
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def merge_practice(frame, year, round_number, mirror_only=False):
    """Write the practice columns of one round's rows; those without data stay as they are."""
    practice = common.practice_features(year, round_number, PRACTICE_SESSIONS,
                                        mirror_only=mirror_only)
    if not practice.empty:
        for col in PRACTICE_COLS:
            frame[col] = frame["driver_number"].map(practice[col])
    fp3 = common.practice_features(year, round_number, FP3_SESSIONS,
                                   mirror_only=mirror_only)
    if not fp3.empty:
        for col in FP3_COLS:
            frame[col] = frame["driver_number"].map(fp3[col.replace("fp3_", "fp_", 1)])
    return frame


def _merge_weekend_features(frame, year, round_number):
    merge_practice(frame, year, round_number)
    sprint_quali = sprint_quali_features(year, round_number)
    if not sprint_quali.empty:
        for col in SPRINT_QUALI_COLS:
            frame[col] = frame["driver_number"].map(sprint_quali[col])
    sprint = sprint_race_features(year, round_number)
    if not sprint.empty:
        for col in SPRINT_RACE_COLS:
            frame[col] = frame["driver_number"].map(sprint[col])
    return frame


def load_completed_round(year, round_number, event_name):
    quali = fastf1.get_session(year, round_number, "Q")
    quali.load(laps=False, telemetry=False, weather=False, messages=False)
    race = fastf1.get_session(year, round_number, "R")
    race.load(laps=False, telemetry=False, weather=False, messages=False)
    qres = quali.results
    rres = race.results
    pole = common.pole_seconds(qres)
    points_map = {}
    for num in rres.index:
        value = rres.at[num, "Points"]
        points_map[str(num)] = float(value) if pd.notna(value) else 0.0
    rows = []
    for num in qres.index:
        row = qres.loc[num]
        pos = row["Position"]
        rows.append({
            "round": round_number,
            "event": event_name,
            "driver_number": str(num),
            "driver": row["Abbreviation"],
            "team": row["TeamName"],
            "quali_pos": float(pos) if pd.notna(pos) else np.nan,
            "quali_time": common.best_quali_seconds(qres, num),
            "quali_delta": np.nan,
            "points": points_map.get(str(num), 0.0),
        })
    frame = pd.DataFrame(rows, columns=RAW_COLUMNS)
    frame["quali_delta"] = frame["quali_time"] - pole
    return _merge_weekend_features(frame, year, round_number)


def load_upcoming_round(year, round_number, event_name, fallback):
    results = practice_entrants(year, round_number)
    if results is not None:
        entries = [(str(num), results.at[num, "Abbreviation"], results.at[num, "TeamName"])
                   for num in results.index]
    else:
        entries = [(str(r.driver_number), r.driver, r.team) for r in fallback.itertuples()]
        if round_number == 1:
            print("\nThe entry list is not published yet, so the drivers and teams are last season's")
    rows = []
    for num, driver, team in entries:
        rows.append({
            "round": round_number,
            "event": event_name,
            "driver_number": num,
            "driver": driver,
            "team": team,
            "quali_pos": np.nan,
            "quali_time": np.nan,
            "quali_delta": np.nan,
            "points": 0.0,
        })
    frame = pd.DataFrame(rows, columns=RAW_COLUMNS)
    frame["entrants_assumed"] = results is None
    return _merge_weekend_features(frame, year, round_number)


def collect_season(year, schedule, refresh=False, rate_limit_wait=None,
                   recheck_rounds=()):
    return common.collect_season(
        year, schedule,
        filename=SEASON_CSV,
        required_columns=RAW_COLUMNS,
        result_column="quali_pos",
        load_round=load_completed_round,
        refresh=refresh,
        rate_limit_wait=rate_limit_wait,
        recheck_rounds=recheck_rounds,
    )


def build_features(data):
    df = data.copy()
    df["driver_number"] = df["driver_number"].astype(str)
    df = df.sort_values(["round", "driver_number"]).reset_index(drop=True)
    # one id per franchise: a team that renames mid-season keeps its history
    df["team_id"] = pd.factorize(df["team"].map(common.canonical_team))[0]
    df["team_fp_best_delta"] = df.groupby(["round", "team"], sort=False)["fp_best_delta"].transform("mean")
    df["team_fp_race_pace_delta"] = df.groupby(["round", "team"], sort=False)["fp_race_pace_delta"].transform("mean")
    df["team_fp3_best_delta"] = df.groupby(["round", "team"], sort=False)["fp3_best_delta"].transform("mean")
    df["team_fp3_race_pace_delta"] = df.groupby(["round", "team"], sort=False)["fp3_race_pace_delta"].transform("mean")
    df["team_quali_mean"] = df.groupby(["round", "team"], sort=False)["quali_pos"].transform("mean")
    df["team_points"] = df.groupby(["round", "team"], sort=False)["points"].transform("sum")
    # driver history is keyed on the three-letter code, not the car number:
    # a mid-season substitution must start with its own (empty) history, not
    # inherit the seat's previous occupant's form
    by_driver = df.groupby("driver", sort=False)
    df["quali_pos_last"] = by_driver["quali_pos"].transform(lambda s: s.shift(1))
    df["quali_form_3"] = by_driver["quali_pos"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["quali_form_season"] = by_driver["quali_pos"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["driver_points_before"] = by_driver["points"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["team_quali_form_3"] = by_driver["team_quali_mean"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["team_quali_form_season"] = by_driver["team_quali_mean"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["team_points_before"] = by_driver["team_points"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    # rolling teammate head-to-head: the quali-position margin against
    # whoever shared the garage that round (positive = ahead), averaged
    # over the rounds before this one (NaN until both members of a pairing
    # have a quali classification)
    df["h2h_quali_round"] = common.teammate_value(df, "quali_pos") - df["quali_pos"]
    df["h2h_quali_season"] = by_driver["h2h_quali_round"].transform(
        lambda s: s.shift(1).expanding(min_periods=1).mean())
    # rookie / driver-change handling: rounds completed before this one
    df["rounds_before"] = by_driver.cumcount().astype(float)
    df["circuit_type_id"] = df["event"].map(common.circuit_type_id)
    return df


def anchor_value(rows):
    return rows["quali_pos_last"].fillna(rows["quali_form_season"]).fillna(NEUTRAL_POSITION)


def usable_features(frame):
    """FEATURES minus any column that is entirely NaN in `frame` — sklearn's
    HistGradientBoosting cannot fit a feature with no observed values (e.g.
    the quali form features when only round 1 exists, or sprint quali
    features before the first sprint weekend of the season)."""
    matrix = frame[FEATURES].to_numpy(dtype=float)
    return [name for name, col in zip(FEATURES, matrix.T) if not np.isnan(col).all()]


def previous_season(year, target_round, choice="auto"):
    """The previous season's features if a prediction of `target_round` trains
    on them under the --train-seasons `choice`, else None."""
    if not common.trains_on_both(choice, target_round, PREVIOUS_SEASON_UNTIL):
        return None
    data = common.previous_season_data(SEASON_CSV, year)
    if data is None:
        print(f"\nNo bundled data for {year - 1} - training on the {year} season only")
        return None
    return build_features(data)


def opener_ready(year, schedule):
    """Whether a season without results can be predicted from the previous one."""
    return (common.opener_pending(schedule, "Qualifying", utc_now())
            and common.previous_season_data(SEASON_CSV, year) is not None)


def train_model(features, target_round, mode="anchor", profile="fast", previous=None):
    """Fit one model on all rounds before `target_round`, and on the previous
    season's when its features are given (see previous_season).

    Returns (model, train frame, used feature list, tuned hyperparameters).
    With profile="optimized" the hyperparameters come from a CV-MAE search
    over the training set (None when nothing clearly beat the fast defaults,
    in which case the model falls back to the fast profile's fixed values).
    Training rows are weighted by recency (recent rounds count more); every
    fit goes through f1_common.train_or_load, which reuses an identical
    previously fitted model (f1_common's fitted-model cache) instead of
    retraining.
    """
    train = common.training_rounds(features, target_round, previous)
    train = train[train["quali_pos"].notna()]
    if mode == "anchor":
        train = train[train["quali_pos_last"].notna()]
        target = (train["quali_pos"] - train["quali_pos_last"]).to_numpy(dtype=float)
    else:
        target = train["quali_pos"].to_numpy(dtype=float)
    if train.empty:
        raise ValueError(f"no training data before round {target_round}"
                         + ("" if previous is not None else " in this season alone"))
    used = usable_features(train)
    X = train[used].to_numpy(dtype=float)
    categorical = [used.index(name) for name in ("team_id", "circuit_type_id")
                   if name in used] or None
    model, tuned = common.train_or_load(
        f"grid:{mode}", X, target, train["round"].to_numpy(),
        profile=profile, categorical_features=categorical,
        monotonic=common.one_way(used, ONE_WAY[mode]),
        **common.round_fit_options(train["round"].to_numpy()))
    return model, train, used, tuned


def predict_round(model, features, target_round, mode="anchor", use_features=None):
    use_features = FEATURES if use_features is None else use_features
    rows = features[features["round"] == target_round].copy()
    rows = rows.sort_values(["driver_number"])
    rows["model_output"] = model.predict(rows[use_features].to_numpy(dtype=float))
    if mode == "anchor":
        anchor = anchor_value(rows)
        rows["anchor"] = anchor
        rows["pred_score"] = anchor + rows["model_output"]
    else:
        rows["pred_score"] = rows["model_output"]
    rows["pred_pos"] = rows["pred_score"].rank(method="first").astype(int)
    return rows.sort_values("pred_pos")


def blend_frames(anchor, direct):
    """The blended lane's prediction frame: the element-wise mean of the
    anchor lane's last-quali-anchored projected score and the direct lane's
    absolute one, re-ranked into grid slots. Both frames cover the same
    drivers (every entrant of the round); a driver one lane somehow lacks
    keeps the other lane's projection."""
    direct_score = anchor["driver"].map(direct.set_index("driver")["pred_score"])
    blend = anchor.copy()
    blend["pred_score"] = common.blend_scores(anchor["pred_score"].to_numpy(dtype=float),
                                              direct_score.to_numpy(dtype=float))
    blend["pred_pos"] = blend["pred_score"].rank(method="first").astype(int)
    return blend.sort_values("pred_pos").reset_index(drop=True)


def blend_record(rec, anchor, direct, anchor_train, direct_train, actual_top3, pole):
    """Add the blended lane's metrics to one backtest record: mean absolute
    position error, podium overlap, pole hit, rank correlation, pole points
    and top pick — computed from the two lanes' prediction frames."""
    blend = blend_frames(anchor, direct)
    blend_scored = blend[blend["quali_pos"].notna()]
    blend_top1 = blend.iloc[0]["driver"]
    rec.update({
        "blend_mae": float((blend_scored["pred_pos"] - blend_scored["quali_pos"]).abs().mean()),
        "blend_podium": len(actual_top3 & set(blend.head(3)["driver"])),
        "blend_pole": 1 if blend_top1 == pole else 0,
        "blend_corr": common.rank_corr(blend_scored["pred_pos"], blend_scored["quali_pos"]),
        "blend_points": common.CALL_POINTS if blend_top1 == pole else 0,
        "blend_top1": blend_top1,
        "blend_train_rounds": int(len(set(anchor_train["round"].unique())
                                      & set(direct_train["round"].unique()))),
    })
    return rec


def backtest_records(features, min_train_rounds, profile="fast", models="both", previous=None,
                     opener=None):
    """Rolling backtest of the selected models; one metrics dict per predicted
    round. models picks what trains: "both" (default), "anchor", "direct" or
    "blend" (the average of both lanes' projections, which trains both
    underlying models). Records carry the selected lane's fields alongside
    the shared baseline/actual fields; whenever both lanes train they also
    carry the blended lane's.

    Alongside the CLI-reported metrics, each record carries the pole points
    (CALL_POINTS for a correctly predicted pole), the predicted/actual pole names
    and the number of rounds each model trained on (used by the web app).
    Prints one live progress line per trained model (streamed into the web
    app's download log).

    `previous` (the previous season's features) trains every round. A round
    with fewer than `min_train_rounds` earlier rounds this season is skipped,
    unless `opener` holds the previous season's features: then it trains on
    that season too. Each record says whether its training set included the
    previous season (`with_previous`).
    """
    rounds = sorted(features["round"].unique())
    tune_note = " (tuning hyperparameters)" if profile == "optimized" else ""
    records = []
    for r in rounds:
        train_previous = common.backtest_previous(rounds, r, min_train_rounds, previous, opener)
        if train_previous is False:
            continue
        event = str(features.loc[features["round"] == r, "event"].iloc[0])
        try:
            if models in ("both", "anchor", "blend"):
                common.vprint(1, f"backtest round {r:>2}  {event}: training anchor model{tune_note}...")
                anchor_model, anchor_train, anchor_used, _ = train_model(features, r, "anchor", profile, train_previous)
            if models in ("both", "direct", "blend"):
                common.vprint(1, f"backtest round {r:>2}  {event}: training direct model{tune_note}...")
                direct_model, direct_train, direct_used, _ = train_model(features, r, "direct", profile, train_previous)
        except ValueError:
            continue
        anchor = direct = None
        if models in ("both", "anchor", "blend"):
            anchor = predict_round(anchor_model, features, r, "anchor", anchor_used)
        if models in ("both", "direct", "blend"):
            direct = predict_round(direct_model, features, r, "direct", direct_used)
        scored = (anchor if anchor is not None else direct)
        scored = scored[scored["quali_pos"].notna()]
        pole_row = features.loc[(features["round"] == r) & (features["quali_pos"] == 1), "driver"]
        if scored.empty or pole_row.empty:
            continue
        pole = pole_row.iloc[0]
        actual_top3 = set(features.loc[(features["round"] == r) & (features["quali_pos"] <= 3), "driver"])
        persistence = anchor_value(scored).rank(method="first")
        rec = {"round": r, "event": event, "with_previous": train_previous is not None}
        if anchor is not None and models != "blend":
            anchor_top1 = anchor.iloc[0]["driver"]
            rec.update({
                "anchor_mae": float((scored["pred_pos"] - scored["quali_pos"]).abs().mean()),
                "anchor_podium": len(actual_top3 & set(anchor.head(3)["driver"])),
                "anchor_pole": 1 if anchor_top1 == pole else 0,
                "anchor_corr": common.rank_corr(scored["pred_pos"], scored["quali_pos"]),
                "anchor_points": common.CALL_POINTS if anchor_top1 == pole else 0,
                "anchor_top1": anchor_top1,
                "anchor_train_rounds": int(anchor_train["round"].nunique()),
            })
        if direct is not None and models != "blend":
            direct_scored = direct[direct["quali_pos"].notna()]
            direct_top1 = direct.iloc[0]["driver"]
            rec.update({
                "direct_mae": float((direct_scored["pred_pos"] - direct_scored["quali_pos"]).abs().mean()),
                "direct_podium": len(actual_top3 & set(direct.head(3)["driver"])),
                "direct_pole": 1 if direct_top1 == pole else 0,
                "direct_corr": common.rank_corr(direct_scored["pred_pos"], direct_scored["quali_pos"]),
                "direct_points": common.CALL_POINTS if direct_top1 == pole else 0,
                "direct_top1": direct_top1,
                "direct_train_rounds": int(direct_train["round"].nunique()),
            })
        if anchor is not None and direct is not None:
            rec = blend_record(rec, anchor, direct, anchor_train, direct_train,
                               actual_top3, pole)
        rec.update({
            "persistence_mae": float((persistence - scored["quali_pos"]).abs().mean()),
            "actual_top1": pole,
        })
        records.append(rec)
        detail = ""
        if "anchor_mae" in rec:
            detail += f"anchor {rec['anchor_mae']:.1f}"
        if "anchor_mae" in rec and "direct_mae" in rec:
            detail += " / "
        if "direct_mae" in rec:
            detail += f"direct {rec['direct_mae']:.1f}"
        if "blend_mae" in rec:
            if detail:
                detail += " / "
            detail += f"blend {rec['blend_mae']:.1f}"
        podium = "/".join(str(rec[k]) for k in
                          ("anchor_podium", "direct_podium", "blend_podium") if k in rec)
        pole_cells = "/".join("hit" if rec[k] else "-" for k in
                              ("anchor_pole", "direct_pole", "blend_pole") if k in rec)
        common.vprint(2, f"  round {r:>2} result: {detail} / lastQ {rec['persistence_mae']:.1f} "
                      f"| podium {podium} | pole {pole_cells}")
    return records


def backtest_report(records, models="both"):
    show_anchor = models in ("both", "anchor")
    show_direct = models in ("both", "direct")
    show_blend = models in ("both", "blend")
    if show_anchor and show_direct:
        print("\n=== Rolling backtest: anchor model (change vs last quali) vs direct model (absolute quali position) ===")
    elif show_blend:
        print("\n=== Rolling backtest: blended model (mean of the anchor and direct projections) vs last-quali persistence baseline ===")
    else:
        print(f"\n=== Rolling backtest: {models} model vs last-quali persistence baseline ===")
    if common.VERBOSITY >= 1:
        header = f"{'rd':>3}  {'event':<26}"
        if show_anchor:
            header += f" {'anchor':>6}"
        if show_direct:
            header += f" {'direct':>6}"
        if show_blend:
            header += f" {'blend':>6}"
        header += f" {'lastQ':>6} {'podium':>8} {'pole':>8}"
        print(header)
        for rec in records:
            line = f"{rec['round']:>3}  {rec['event']:<26}"
            if show_anchor:
                line += f" {rec['anchor_mae']:>6.1f}"
            if show_direct:
                line += f" {rec['direct_mae']:>6.1f}"
            if show_blend:
                line += f" {rec['blend_mae']:>6.1f}"
            podium = "/".join(str(rec[k]) for k in
                              ("anchor_podium", "direct_podium", "blend_podium") if k in rec)
            pole = "/".join("hit" if rec[k] else "-" for k in
                            ("anchor_pole", "direct_pole", "blend_pole") if k in rec)
            line += f" {rec['persistence_mae']:>6.1f} {podium:>8} {pole:>8}"
            print(line)
    if not records:
        print("not enough completed rounds for a backtest yet")
        return
    n = len(records)
    print(f"\nMean over {n} predicted qualifying sessions:")
    header = f"{'':<28}"
    if show_anchor:
        header += f" {'anchor':>7}"
    if show_direct:
        header += f" {'direct':>8}"
    if show_blend:
        header += f" {'blend':>7}"
    header += f" {'last-quali':>10}"
    print(header)
    line = f"{'position MAE':<28}"
    if show_anchor:
        line += f"{np.mean([x['anchor_mae'] for x in records]):>7.2f}"
    if show_direct:
        line += f"{np.mean([x['direct_mae'] for x in records]):>8.2f}"
    if show_blend:
        line += f"{np.mean([x['blend_mae'] for x in records]):>7.2f}"
    line += f"{np.mean([x['persistence_mae'] for x in records]):>10.2f}"
    print(line)
    line = f"{'podium hit rate':<28}"
    if show_anchor:
        line += f"{100 * sum(x['anchor_podium'] for x in records) / (3 * n):>6.0f}%"
    if show_direct:
        line += f"{100 * sum(x['direct_podium'] for x in records) / (3 * n):>7.0f}%"
    if show_blend:
        line += f"{100 * sum(x['blend_podium'] for x in records) / (3 * n):>6.0f}%"
    print(line)
    line = f"{'pole hit rate':<28}"
    if show_anchor:
        line += f"{100 * sum(x['anchor_pole'] for x in records) / n:>6.0f}%"
    if show_direct:
        line += f"{100 * sum(x['direct_pole'] for x in records) / n:>7.0f}%"
    if show_blend:
        line += f"{100 * sum(x['blend_pole'] for x in records) / n:>6.0f}%"
    print(line)
    line = f"{'rank correlation':<28}"
    if show_anchor:
        line += f"{np.nanmean([x['anchor_corr'] for x in records]):>7.2f}"
    if show_direct:
        line += f"{np.nanmean([x['direct_corr'] for x in records]):>8.2f}"
    if show_blend:
        line += f"{np.nanmean([x['blend_corr'] for x in records]):>7.2f}"
    print(line)


def final_predictions(features, target, profile="fast", models="both", previous=None):
    """Train the selected final models on rounds before `target` and predict
    `target`.

    Returns models, the training set and the prediction frames of the
    selected models; with both models selected the anchor frame carries
    direct_pos and blend_pos columns for side-by-side display, plus a
    "blend" entry — the blended lane's own frame (the element-wise mean of
    both lanes' projected scores, re-ranked; see blend_frames). The feature
    lists actually used by each model (all-NaN training columns dropped) are
    returned as anchor_features / direct_features, and the hyperparameters
    the profile selected as anchor_params / direct_params (None = fixed fast
    values, either because profile="fast" or because there was too little
    data to tune on). models selects what trains: "both" (default),
    "anchor", "direct" or "blend" (which trains both underlying models and
    reports their blend) — the bundle contains only the selected models'
    keys. Prints one live progress line per trained model (streamed into the
    web app's download log).
    """
    tune_note = " (tuning hyperparameters)" if profile == "optimized" else ""
    bundle = {}
    if models in ("both", "anchor", "blend"):
        common.vprint(1, f"training final anchor model{tune_note}...")
        anchor_model, train_set, anchor_used, anchor_params = train_model(features, target, "anchor", profile, previous)
        anchor = predict_round(anchor_model, features, target, "anchor", anchor_used)
        bundle.update({"anchor_model": anchor_model, "anchor": anchor,
                       "train": train_set, "anchor_features": anchor_used,
                       "anchor_params": anchor_params})
    if models in ("both", "direct", "blend"):
        common.vprint(1, f"training final direct model{tune_note}...")
        direct_model, direct_train, direct_used, direct_params = train_model(features, target, "direct", profile, previous)
        direct = predict_round(direct_model, features, target, "direct", direct_used)
        bundle.update({"direct_model": direct_model,
                       "direct": direct, "direct_features": direct_used,
                       "direct_params": direct_params})
        if "train" not in bundle:
            # direct-only: no anchor frame exists, so the direct training set
            # (a superset — it doesn't require quali_pos_last) is the bundle's
            # train frame; with both models the anchor's frame is kept, like
            # the historical single-frame behavior
            bundle["train"] = direct_train
        if models == "both":
            anchor["direct_pos"] = anchor["driver"].map(direct.set_index("driver")["pred_pos"]).astype(int)
    if "anchor" in bundle and "direct" in bundle and models in ("both", "blend"):
        blend = blend_frames(bundle["anchor"], bundle["direct"])
        if models == "both":
            bundle["anchor"]["blend_pos"] = (bundle["anchor"]["driver"]
                                             .map(blend.set_index("driver")["pred_pos"])
                                             .to_numpy())
        bundle["blend"] = blend
    return bundle


def importance_frame(pred, mode="anchor"):
    """Permutation importance for one of the final models, as a DataFrame."""
    train = pred["train"]
    if mode == "anchor":
        used = pred["anchor_features"]
        target = (train["quali_pos"] - train["quali_pos_last"]).to_numpy(dtype=float)
        model = pred["anchor_model"]
    else:
        used = pred["direct_features"]
        target = train["quali_pos"].to_numpy(dtype=float)
        model = pred["direct_model"]
    return common.importance_scores(model, used, train[used].to_numpy(dtype=float), target)


def final_report(features, year, target, event_name, mode, profile="fast", models="both",
                 previous=None):
    pred = final_predictions(features, target, profile, models, previous)
    with_anchor = "anchor" in pred and models != "blend"
    with_direct = "direct" in pred and models != "blend"
    with_blend = "blend" in pred
    rows = pred["blend"] if with_blend and models == "blend" else (
        pred["anchor"] if with_anchor else pred["direct"])
    print(f"\n=== Qualifying prediction: {year} {event_name} (round {target}) ===")
    print("predicting the qualifying classification; starting-grid penalties are not applied")
    if mode == "pre":
        print("pre-quali mode: features come from FP1/FP2, sprint qualifying, and\n"
              "FP3 / sprint race results when those sessions have already run\n")
    if with_anchor and with_direct and with_blend and "blend_pos" in rows:
        header = (f"{'anchor':>6} {'direct':>6} {'blend':>6}  "
                  f"{'driver':<4} {'team':<20}")
    elif with_blend and models == "blend":
        header = f"{'blend':>6}  {'driver':<4} {'team':<20}"
    elif with_anchor and with_direct:
        header = f"{'anchor':>6} {'direct':>6}  {'driver':<4} {'team':<20}"
    elif with_anchor:
        header = f"{'anchor':>6}  {'driver':<4} {'team':<20}"
    else:
        header = f"{'direct':>6}  {'driver':<4} {'team':<20}"
    if mode == "post":
        header += f" {'actual':>7} {'delta':>6}"
    print(header)
    for _, row in rows.iterrows():
        if with_anchor and with_direct and with_blend and "blend_pos" in row:
            line = (f"{'P' + str(row['pred_pos']):>6} {'P' + str(row['direct_pos']):>6} "
                    f"{'P' + str(row['blend_pos']):>6}  "
                    f"{row['driver']:<4} {row['team']:<20}")
        elif with_anchor and with_direct:
            line = (f"{'P' + str(row['pred_pos']):>6} {'P' + str(row['direct_pos']):>6}  "
                    f"{row['driver']:<4} {row['team']:<20}")
        else:
            line = (f"{'P' + str(row['pred_pos']):>6}  "
                    f"{row['driver']:<4} {row['team']:<20}")
        if mode == "post":
            delta = int(row["pred_pos"] - row["quali_pos"]) if pd.notna(row["quali_pos"]) else ""
            actual = f"P{int(row['quali_pos'])}" if pd.notna(row["quali_pos"]) else "-"
            line += f" {actual:>7} {str(delta):>6}"
        print(line)
    if with_anchor:
        print(f"\nPredicted pole (anchor model)   : {rows.iloc[0]['driver']}")
    if with_direct:
        direct_pole = (rows.sort_values("direct_pos") if with_anchor else pred["direct"])
        lead = "" if with_anchor else "\n"
        print(f"{lead}Predicted pole (direct model)   : {direct_pole.iloc[0]['driver']}")
    if with_blend:
        lead = "" if (with_anchor or with_direct) else "\n"
        print(f"{lead}Predicted pole (blend model)    : {pred['blend'].iloc[0]['driver']}")
    if mode == "post":
        pole_rows = features.loc[(features["round"] == target) & (features["quali_pos"] == 1), "driver"]
        if not pole_rows.empty:
            print(f"Actual pole                     : {pole_rows.iloc[0]}")
    train = pred["train"]
    if profile == "optimized":
        untuned = "fast defaults (no clearly better combination found)"
        if with_anchor:
            print(f"\nTuned hyperparameters (anchor model) : "
                  f"{common.format_params(pred['anchor_params']) or untuned}")
        if with_direct:
            print(f"Tuned hyperparameters (direct model) : "
                  f"{common.format_params(pred['direct_params']) or untuned}")
    if with_anchor and common.VERBOSITY >= 1:
        common.importance_report(pred["anchor_model"], pred["anchor_features"],
                                 train[pred["anchor_features"]].to_numpy(dtype=float),
                                 (train["quali_pos"] - train["quali_pos_last"]).to_numpy(dtype=float),
                                 "anchor", width=24)
    if with_direct and common.VERBOSITY >= 1:
        common.importance_report(pred["direct_model"], pred["direct_features"],
                                 train[pred["direct_features"]].to_numpy(dtype=float),
                                 train["quali_pos"].to_numpy(dtype=float),
                                 "direct", width=24)


def resolve_target(args, year, schedule, data):
    completed = sorted(data["round"].unique())
    if not completed and not opener_ready(year, schedule):
        raise SystemExit(f"no completed weekends found for the {year} season")
    now = utc_now()
    upcoming = []
    for _, row in schedule.iterrows():
        race_utc = session_utc(row, "Race")
        if race_utc is not None and race_utc > now:
            upcoming.append(row)

    if args.next:
        if not upcoming:
            raise SystemExit("no upcoming race left on this season's calendar")
        row = upcoming[0]
        quali_utc = session_utc(row, "Qualifying")
        if quali_utc is not None and quali_utc < now:
            rn = int(row["RoundNumber"])
            raise SystemExit(f"qualifying for the {row['EventName']} already happened, "
                             f"use --predict-round {rn} to review it")
        return int(row["RoundNumber"]), "pre", str(row["EventName"])

    if args.predict_round is not None:
        rn = args.predict_round
        match = schedule[schedule["RoundNumber"] == rn]
        if match.empty:
            raise SystemExit(f"round {rn} is not on the {year} calendar")
        row = match.iloc[0]
        quali_utc = session_utc(row, "Qualifying")
        race_utc = session_utc(row, "Race")
        if quali_utc is not None and quali_utc < now:
            if rn in completed:
                return rn, "post", str(row["EventName"])
            raise SystemExit(f"round {rn} happened recently but is not in the cache yet, retry in a few hours")
        return rn, "pre", str(row["EventName"])

    if upcoming:
        row = upcoming[0]
        quali_utc = session_utc(row, "Qualifying")
        if quali_utc is None or quali_utc > now:
            if not practice_done_by(row, now):
                print(f"\nPractice for the next round ({row['EventName']}) has not finished yet,")
                print("predictions will rely on historical form only - run again after practice")
                print("(and after FP3 / the sprint race, once they have run) for best results")
            else:
                print(f"\nNext up: {row['EventName']} - practice done, predicting its qualifying")
                print("FP3 and sprint-race results are used once those sessions have run")
            return int(row["RoundNumber"]), "pre", str(row["EventName"])
        print(f"\nQualifying for the next round ({row['EventName']}) already happened,")
        print("so the model demonstrates on the last completed qualifying instead")
    else:
        print(f"\nThe {year} season is finished -> demonstrating on the final round")
    last_event = str(data.loc[data["round"] == completed[-1], "event"].iloc[0])
    return completed[-1], "post", last_event


def add_upcoming_round(data, year, target, mode, event_name):
    """`data` with an upcoming ("pre") target round's entrants added; a
    completed ("post") round is already there."""
    if mode == "post":
        return data
    # before the first race, the entrants of the previous season's last one
    latest = common.previous_season_data(SEASON_CSV, year) if data.empty else data
    fallback = latest[latest["round"] == latest["round"].max()]
    upcoming = load_upcoming_round(year, target, event_name, fallback)
    if data.empty:
        return upcoming
    return pd.concat([data[data["round"] != target], upcoming], ignore_index=True)


def main():
    parser = argparse.ArgumentParser(
        description="F1 qualifying/grid prediction from Friday practice and sprint qualifying, "
                    "using fastf1 and gradient boosting")
    parser.add_argument("--season", type=int, default=None,
                        help="season year (default: current year, falls back to previous year)")
    parser.add_argument("--predict-round", type=int, default=None,
                        help="round number to predict (default: auto-select)")
    parser.add_argument("--next", action="store_true",
                        help="predict the next round's qualifying (fails if it already happened)")
    parser.add_argument("--min-train-rounds", type=int, default=MIN_TRAIN_ROUNDS,
                        help="minimum completed weekends before first backtest prediction (default: 5)")
    parser.add_argument("--model", choices=common.MODEL_PROFILES, default="fast",
                        help="model profile: 'fast' uses fixed hyperparameters, "
                             "'optimized' tunes them per model by minimizing "
                             "cross-validated MAE (better error, slower run)")
    parser.add_argument("--models", choices=("both", "anchor", "direct", "blend"), default="both",
                        help="which models to train, backtest and predict: both "
                             "(default), only the anchor model, only the direct model, "
                             "or blend — the average of both lanes' projected scores, "
                             "re-ranked (trains both underlying models)")
    parser.add_argument("--refresh", action="store_true",
                        help="re-download season data, ignoring the local cache")
    common.add_train_seasons_args(parser, "always adds it")
    common.add_verbosity_args(parser)
    common.add_model_cache_args(parser)
    args = parser.parse_args()
    common.apply_verbosity(args)
    common.apply_model_cache(args)

    setup()
    year = args.season or datetime.now().year
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    data = collect_season(year, schedule, refresh=args.refresh)
    if data.empty and (args.train_seasons == "one" or not opener_ready(year, schedule)):
        year -= 1
        print(f"\nNo completed weekends this season yet, falling back to {year}")
        schedule = fastf1.get_event_schedule(year, include_testing=False)
        data = collect_season(year, schedule, refresh=args.refresh)
        if data.empty:
            raise SystemExit("no data available")

    target, mode, event_name = resolve_target(args, year, schedule, data)
    data = add_upcoming_round(data, year, target, mode, event_name)
    features = build_features(data)
    print(f"\nDataset: {features['round'].nunique()} rounds, {len(features)} driver-quali records")
    previous = previous_season(year, target, args.train_seasons)
    if previous is None and features["round"].min() >= target:
        raise SystemExit(f"round {target} has no earlier round to learn from - it needs "
                         f"--train-seasons both and the {year - 1} data")
    print("Training on: " + (f"{year} only" if previous is None else f"{year - 1} and {year}"))
    print(f"Features: {', '.join(FEATURES)}")

    backtest_report(backtest_records(features, args.min_train_rounds, args.model, args.models,
                                     previous),
                    args.models)
    final_report(features, year, target, event_name, mode, args.model, args.models, previous)


if __name__ == "__main__":
    main()
