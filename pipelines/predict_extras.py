"""Milestone prediction: pole sitter, race winner, race podium, first
retirement, fastest-lap driver, sprint pole sitter, sprint winner or
championship winner — ONE small binary classifier per run, selected with
the CLI --milestone flag or the web-app Milestone selectbox.

The selected model scores every driver of the target round with P(driver
achieves the milestone); the top probability is the predicted driver. A
podium has three right answers, so there the three best chances are the
picks, scored by how many of them finished on it (`picks` in TARGETS). The
pole model uses day-before-quali information only (FP1/FP2, sprint
qualifying, past qualifying form — the same constraint the grid pipeline
originally used), so it never needs the target round's qualifying and runs
in three modes: "post" reviews a completed round, "pre" predicts after
qualifying (the pole flag is known, so the call is scored) and "prequali"
predicts before qualifying — entrants come from practice (or the last
completed round) and the quali columns stay unknown. The race milestone
models (winner / podium / first retirement / fastest lap) use the pre-race
information set (grid, FP1-FP3, sprint results, form and reliability —
the same as the race pipeline) and require qualifying to have happened.
The sprint models (sprint pole / sprint winner) use pre-sprint-qualifying
information (FP1, past sprint and quali form) and pre-sprint-race
information (FP1 plus the sprint quali result) respectively, and exist on
sprint weekends only — their targets are derived from the stored
sprint_quali_pos / sprint_finish columns, so no CSV schema change. Both
sprint sessions happen before the weekend's Grand Prix qualifying, so the
sprint models also run in prequali mode there (sprint results merge into
the pre-quali frame once those sessions have run, so a post-sprint-quali
call is already scored). The first-retirement and fastest-lap targets are
derived from the laps-completed and fastest-lap-rank fields of the official
race classification (Jolpica/Ergast), which neither of the other two
pipelines stores, so this pipeline keeps its own season CSV
(extras_season_{year}.csv); the podium target is derived from the stored
finish column (classified top three), like the sprint targets.

The championship model is the one season-level target: it scores every
driver's chance of winning the season's DRIVER championship from the title
standings before the round (points incl. sprint points, standing, gap to
the leader) plus form, reliability and practice-pace signals. Its label is
only known once a season ends, so it trains CROSS-SEASON: champion_history
builds the pool from every bundled race season before the target year
(data/season_*.csv — the race CSVs cover 2018+ and store everything the
champion features need), never from the target season's own rounds
(reviewing a completed season still trains only on seasons before it — no
hindsight leakage; an in-progress season's snapshots carry no label at
all). The standings exist before qualifying, so this model also runs in
prequali mode; its naive baseline is the current points leader.

These are classifiers, not regressors, so the pipelines use the classifier
twins of the shared f1_common machinery (make_classifier / tune_classifier,
pooled cross-validated log loss instead of MAE); only the
permutation-importance helpers stay local to this module, because they
score predict_proba instead of predict.

Like the order pipelines, driver history is keyed on the driver code (a
mid-season substitution starts fresh), the feature sets carry the rolling
teammate head-to-head margins, the rookie `rounds_before` experience
counter and the circuit-type categorical, and the training fits weight
recent rounds higher (recency_sample_weights).
"""

import argparse
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import fastf1
from fastf1.ergast import Ergast
from fastf1.exceptions import DataNotLoadedError

import f1_common as common

MIN_TRAIN_ROUNDS = common.MIN_TRAIN_ROUNDS
PRACTICE_BUFFER = timedelta(hours=2)

PRACTICE_SESSIONS_QUALI = ("FP1", "FP2")   # pole model: day-before-quali only
PRACTICE_SESSIONS_RACE = ("FP1", "FP2", "FP3")  # race milestones: pre-race

FP12_COLS = ["fp12_race_pace_delta", "fp12_best_delta", "fp12_laps"]
FP_COLS = ["fp_race_pace_delta", "fp_best_delta", "fp_laps"]
SPRINT_QUALI_COLS = ["sprint_quali_pos", "sprint_quali_delta"]
SPRINT_RACE_COLS = ["sprint_finish", "sprint_gain"]

RAW_COLUMNS = [
    "round",
    "event",
    "driver_number",
    "driver",
    "team",
    "grid",
    "quali_pos",
    "quali_time",
    "quali_delta",
    "finish",
    "points",
    "status",
    "pole",
    "winner",
    "dnf",
    "first_dnf",
    "fastest_lap",
] + FP12_COLS + FP_COLS + SPRINT_QUALI_COLS + SPRINT_RACE_COLS

# Classifier hyperparameters live in f1_common now (the make_classifier twin
# of its model factory); the alias keeps the old module surface.
CLASSIFIER_FAST_PARAMS = common.CLASSIFIER_FAST_PARAMS

POLE_FEATURES = [
    "fp12_best_delta",
    "fp12_race_pace_delta",
    "fp12_laps",
    "team_fp12_best_delta",
    "team_fp12_race_pace_delta",
    "sprint_quali_pos",
    "sprint_quali_delta",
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

WINNER_FEATURES = [
    "grid",
    "quali_delta",
    "team_quali_delta",
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
    "sprint_quali_pos",
    "sprint_finish",
    "sprint_gain",
    "driver_form_3",
    "driver_form_season",
    "driver_last_finish",
    "team_form_3",
    "team_form_season",
    "driver_points_before",
    "team_points_before",
    "h2h_race_season",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "driver_wins_before",
    "team_id",
]

# The podium model scores every driver's chance of a top-three finish; like
# the winner model it uses the pre-race information set, plus the driver's
# podium history (driver_podiums_before).
PODIUM_FEATURES = [
    "grid",
    "quali_delta",
    "team_quali_delta",
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
    "sprint_quali_pos",
    "sprint_finish",
    "sprint_gain",
    "driver_form_3",
    "driver_form_season",
    "driver_last_finish",
    "team_form_3",
    "team_form_season",
    "driver_points_before",
    "team_points_before",
    "h2h_race_season",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "driver_podiums_before",
    "team_id",
]

FIRST_DNF_FEATURES = [
    "grid",
    "quali_delta",
    "team_quali_delta",
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
    "sprint_quali_pos",
    "sprint_finish",
    "sprint_gain",
    "driver_form_3",
    "driver_form_season",
    "driver_dnf_last",
    "driver_dnf_rate_season",
    "team_dnf_rate_season",
    "driver_points_before",
    "h2h_race_season",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "team_id",
]

FASTEST_LAP_FEATURES = [
    "grid",
    "quali_delta",
    "team_quali_delta",
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
    "sprint_quali_pos",
    "sprint_finish",
    "sprint_gain",
    "driver_form_3",
    "driver_form_season",
    "driver_fl_before",
    "driver_points_before",
    "h2h_race_season",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "team_id",
]

# The sprint models only ever see sprint rounds (train_columns) and score
# the sprint quali participants of the target round (rows_column). Chronology
# on a 2026 sprint weekend: FP1 -> sprint quali (Friday), sprint race ->
# GP qualifying (Saturday), race (Sunday). So sprint pole may use FP1 and
# past history but NOT this weekend's sprint quali/race results, and sprint
# win may additionally use this weekend's sprint quali result but NOT the
# sprint race results or the GP qualifying.
SPRINT_POLE_FEATURES = [
    "fp12_best_delta",
    "fp12_race_pace_delta",
    "fp12_laps",
    "team_fp12_best_delta",
    "team_fp12_race_pace_delta",
    "quali_pos_last",
    "quali_form_3",
    "quali_form_season",
    "team_quali_form_3",
    "team_quali_form_season",
    "sprint_quali_pos_last",
    "sprint_quali_form_season",
    "sprint_finish_last",
    "driver_points_before",
    "team_points_before",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "team_id",
]

SPRINT_WIN_FEATURES = [
    "sprint_quali_pos",
    "sprint_quali_delta",
    "fp12_best_delta",
    "fp12_race_pace_delta",
    "fp12_laps",
    "team_fp12_best_delta",
    "team_fp12_race_pace_delta",
    "quali_form_3",
    "quali_form_season",
    "sprint_quali_pos_last",
    "sprint_quali_form_season",
    "sprint_finish_last",
    "sprint_form_season",
    "driver_points_before",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "team_id",
]

# The championship model is the one cross-season target: it does not train
# on the target season's own rounds at all (see CHAMPION_TARGETS' entry and
# champion_history below) — the label "this driver won this season's title"
# only exists once a season is complete, so training on earlier rounds of
# the same season would be hindsight leakage, and an in-progress season's
# rounds carry no label at all. Features are the title-standings state
# before the round (corrected standings: race points plus the era's sprint
# points, since the stored `points` column is race-session points only)
# plus the form / reliability / practice-pace signals the race-milestone
# models share, the rolling teammate head-to-head margins, the rookie
# experience counter and the track-character categorical. Deliberately no
# team_id: the pool spans many seasons, and the per-frame categorical codes
# of eight concatenated seasons would not identify a team consistently.
# circuit_type_id IS safe across frames: its encoding is fixed
# (f1_common.CIRCUIT_TYPE_IDS), not factorized per frame.
CHAMPION_FEATURES = [
    "round",
    "rounds_remaining",
    "champ_points_before",
    "champ_standing_before",
    "champ_gap_before",
    "driver_wins_before",
    "driver_podiums_before",
    "driver_form_3",
    "driver_form_season",
    "driver_dnf_rate_season",
    "team_title_points_before",
    "h2h_race_season",
    "h2h_quali_season",
    "rounds_before",
    "circuit_type_id",
    "grid",
    "quali_delta",
    "fp_best_delta",
    "fp_race_pace_delta",
    "fp_laps",
]

TARGETS = {
    "pole": {
        "label": "Pole position",
        "column": "pole",
        "rows_column": "quali_pos",
        "train_columns": ("quali_pos",),
        # the pole feature set never includes the target round's
        # qualifying, so this model can also predict a round before its
        # qualifying has run (the race milestones need the grid and cannot)
        "prequali": True,
        "features": POLE_FEATURES,
        "baseline_sort": (("quali_form_season", True), ("driver_number", True)),
        "baseline_note": "best average qualifying position this season",
        "pre_scored": True,
    },
    "winner": {
        "label": "Race winner",
        "column": "winner",
        "rows_column": "grid",
        "train_columns": ("finish", "grid"),
        "features": WINNER_FEATURES,
        "baseline_sort": (("grid", True), ("driver_number", True)),
        "baseline_note": "the driver starting from pole (grid P1)",
    },
    "podium": {
        "label": "Race podium",
        "column": "podium",
        "rows_column": "grid",
        "train_columns": ("finish", "grid"),
        "features": PODIUM_FEATURES,
        # three drivers achieve this one, so the model and the baseline
        # each name three (every other milestone has one pick)
        "picks": 3,
        "baseline_sort": (("quali_pos", True), ("grid", True), ("driver_number", True)),
        "baseline_note": "the top three in qualifying",
    },
    "first_dnf": {
        "label": "First retirement",
        "column": "first_dnf",
        "rows_column": "grid",
        "train_columns": ("finish", "grid"),
        "features": FIRST_DNF_FEATURES,
        "baseline_sort": (("driver_dnf_count_before", False), ("driver_form_season", False), ("driver_number", True)),
        "baseline_note": "the driver with the most retirements this season",
    },
    "fastest_lap": {
        "label": "Fastest lap",
        "column": "fastest_lap",
        "rows_column": "grid",
        "train_columns": ("finish", "grid"),
        "features": FASTEST_LAP_FEATURES,
        "baseline_sort": (("driver_fl_before", False), ("quali_delta", True), ("driver_number", True)),
        "baseline_note": "most fastest laps this season, then the fastest qualifier",
    },
    "sprint_pole": {
        "label": "Sprint pole",
        "column": "sprint_pole",
        "rows_column": "sprint_quali_pos",
        "train_columns": ("sprint_quali_pos",),
        # the sprint sessions happen before the weekend's Grand Prix
        # qualifying, so both sprint models can also predict before it
        "prequali": True,
        "features": SPRINT_POLE_FEATURES,
        "baseline_sort": (("sprint_quali_form_season", True), ("quali_form_season", True), ("driver_number", True)),
        "baseline_note": "best previous sprint-quali form, then best season quali form",
        "pre_scored": True,
    },
    "sprint_win": {
        "label": "Sprint winner",
        "column": "sprint_win",
        "rows_column": "sprint_quali_pos",
        "train_columns": ("sprint_finish",),
        "prequali": True,
        "features": SPRINT_WIN_FEATURES,
        "baseline_sort": (("sprint_quali_pos", True), ("driver_number", True)),
        "baseline_note": "the sprint pole sitter (sprint grid P1)",
        "pre_scored": True,
    },
    "champion": {
        "label": "Championship winner",
        "column": "champion",
        # every entrant is scored: `points` is never NaN (the upcoming-round
        # loaders default it to 0.0), so the model ranks the full field in
        # post, pre AND prequali modes alike
        "rows_column": "points",
        # masks the HISTORY pool, not the target frame (season_history)
        "train_columns": ("finish",),
        # the standings are known before qualifying, so this model also
        # predicts a round whose quali has not run
        "prequali": True,
        "features": CHAMPION_FEATURES,
        "baseline_sort": (("champ_points_before", False),
                          ("driver_wins_before", False),
                          ("driver_number", True)),
        "baseline_note": "the current championship leader (most points, then most wins)",
        # trains on complete seasons BEFORE the target year (champion_history),
        # never on the target season's own rounds — see CHAMPION_FEATURES
        "season_history": True,
    },
}

setup = common.setup
utc_now = common.utc_now
session_utc = common.session_utc


def _finished_like(status):
    """Classified as running the full distance — not a retirement: "Finished",
    the old "+N Lap(s)" classifications, the 2026 "Lapped", and disqualifications
    (a DSQ completed the race; the stewards removed the result afterwards)."""
    text = str(status)
    return (text == "Finished" or text == "Lapped" or text == "Disqualified"
            or text.startswith("+"))


def sprint_quali_features(year, round_number):
    """Sprint qualifying order (best SQ lap times; SQ session results are
    empty in fastf1 3.8.x), falling back to the sprint session's grid."""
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
    """Sprint race result (sprint quali order comes from
    sprint_quali_features; the sprint runs before the race on sprint
    weekends, so it is valid pre-race information)."""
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
    fp12 = common.practice_features(year, round_number, PRACTICE_SESSIONS_QUALI,
                                    mirror_only=mirror_only)
    if not fp12.empty:
        for col in FP12_COLS:
            frame[col] = frame["driver_number"].map(fp12[col.replace("fp12_", "fp_", 1)])
    fp = common.practice_features(year, round_number, PRACTICE_SESSIONS_RACE,
                                  mirror_only=mirror_only)
    if not fp.empty:
        for col in FP_COLS:
            frame[col] = frame["driver_number"].map(fp[col])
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


def race_lap_facts(year, round_number):
    """({driver number -> laps completed}, fastest-lap driver number) from
    the official race classification on Jolpica/Ergast.

    Deliberately not from session.laps: that is F1's live-timing archive,
    which has required an F1 TV login since October 2026 and refuses
    datacenter addresses (the refresh workflow's runner) even with one.
    Raises DataNotLoadedError while the classification, or its fastest-lap
    ranking, is unpublished, so an incomplete round is never saved."""
    content = Ergast().get_race_results(season=year, round=round_number,
                                        limit=100).content
    if not content or content[0].empty:
        raise DataNotLoadedError("race classification not published yet")
    results = content[0]
    numbers = results["number"].astype(int).astype(str)
    laps_done = {num: int(laps) for num, laps in zip(numbers, results["laps"])
                 if pd.notna(laps)}
    if "fastestLapRank" not in results.columns:
        raise DataNotLoadedError("fastest-lap ranking not published yet")
    fastest = numbers[(results["fastestLapRank"] == 1).to_numpy()]
    if fastest.empty:
        raise DataNotLoadedError("fastest-lap ranking not published yet")
    return laps_done, fastest.iloc[0]


def first_retirements(dnf_laps):
    """Car numbers that retired on the fewest completed laps (several on a
    tie, e.g. a lap-1 pile-up); empty when nobody retired."""
    if not dnf_laps:
        return set()
    earliest = min(dnf_laps.values())
    return {num for num, laps in dnf_laps.items() if laps == earliest}


def load_completed_round(year, round_number, event_name):
    quali = fastf1.get_session(year, round_number, "Q")
    quali.load(laps=False, telemetry=False, weather=False, messages=False)
    race = fastf1.get_session(year, round_number, "R")
    race.load(laps=False, telemetry=False, weather=False, messages=False)
    qres = quali.results
    rres = race.results
    # a round saved without its qualifying order would never be re-fetched
    if qres.empty or qres["Position"].isna().all():
        raise DataNotLoadedError("qualifying classification not published yet")
    pole_time = common.pole_seconds(qres)
    laps_done, fl_driver = race_lap_facts(year, round_number)

    dnf_cars = {}
    quali_pos = {}
    for num in qres.index:
        pos = qres.at[num, "Position"]
        if pd.notna(pos):
            quali_pos[str(num)] = float(pos)
    for num in rres.index:
        finish = rres.at[num, "Position"]
        retired = pd.notna(finish) and not _finished_like(rres.at[num, "Status"])
        if retired:
            dnf_cars[str(num)] = int(laps_done.get(str(num), 0))
    first_dnf_cars = first_retirements(dnf_cars)

    points_map = {}
    for num in rres.index:
        value = rres.at[num, "Points"]
        points_map[str(num)] = float(value) if pd.notna(value) else 0.0
    rows = []
    for num in rres.index:
        row = rres.loc[num]
        grid = row["GridPosition"]
        grid = float(grid) if pd.notna(grid) and grid > 0 else np.nan
        finish = row["Position"]
        finish = float(finish) if pd.notna(finish) else np.nan
        status = str(row["Status"])
        # DNS rows (finish NaN) never retired *during* the race
        dnf = bool(pd.notna(finish) and not _finished_like(status))
        rows.append({
            "round": round_number,
            "event": event_name,
            "driver_number": str(num),
            "driver": row["Abbreviation"],
            "team": row["TeamName"],
            "grid": grid,
            "quali_pos": quali_pos.get(str(num), np.nan),
            "quali_time": common.best_quali_seconds(qres, num),
            "quali_delta": np.nan,
            "finish": finish,
            "points": points_map.get(str(num), 0.0),
            "status": status,
            "pole": int(quali_pos.get(str(num), np.nan) == 1),
            "winner": int(finish == 1),
            "dnf": int(dnf),
            "first_dnf": int(str(num) in first_dnf_cars),
            "fastest_lap": int(fl_driver == str(num)),
        })
    frame = pd.DataFrame(rows, columns=RAW_COLUMNS)
    frame["quali_delta"] = frame["quali_time"] - pole_time
    return _merge_weekend_features(frame, year, round_number)


def load_upcoming_round(year, round_number, event_name):
    """Pre-race frame from the (already run) qualifying results; race
    outcomes stay unknown, but the pole flag is known so the pole model's
    call can be scored against it."""
    quali = fastf1.get_session(year, round_number, "Q")
    quali.load(laps=False, telemetry=False, weather=False, messages=False)
    qres = quali.results
    pole_time = common.pole_seconds(qres)
    rows = []
    for num in qres.index:
        row = qres.loc[num]
        pos = row["Position"]
        grid = float(pos) if pd.notna(pos) else np.nan
        rows.append({
            "round": round_number,
            "event": event_name,
            "driver_number": str(num),
            "driver": row["Abbreviation"],
            "team": row["TeamName"],
            "grid": grid,
            "quali_pos": grid,
            "quali_time": common.best_quali_seconds(qres, num),
            "quali_delta": np.nan,
            "finish": np.nan,
            "points": 0.0,
            "status": "",
            "pole": int(grid == 1),
            "winner": 0,
            "dnf": 0,
            "first_dnf": 0,
            "fastest_lap": 0,
        })
    frame = pd.DataFrame(rows, columns=RAW_COLUMNS)
    frame["quali_delta"] = frame["quali_time"] - pole_time
    return _merge_weekend_features(frame, year, round_number)


def practice_entrants(year, round_number, sessions=PRACTICE_SESSIONS_RACE):
    for identifier in sessions:
        try:
            session = fastf1.get_session(year, round_number, identifier)
            session.load(laps=False, telemetry=False, weather=False, messages=False)
            if not session.results.empty:
                return session.results
        except Exception:
            continue
    return None


def load_upcoming_round_prequali(year, round_number, event_name, fallback):
    """Pre-quali frame for the pole model: qualifying has not happened yet,
    so there are no quali results. Entrants come from the first practice
    session with results, or from the last completed round when no practice
    has run either. The quali columns stay NaN and the pole flag is unknown
    (0 for every driver), so the model's call is only scored once the round
    completes."""
    results = practice_entrants(year, round_number)
    if results is not None:
        entries = [(str(num), results.at[num, "Abbreviation"], results.at[num, "TeamName"])
                   for num in results.index]
    else:
        entries = [(str(r.driver_number), r.driver, r.team) for r in fallback.itertuples()]
    rows = []
    for num, driver, team in entries:
        rows.append({
            "round": round_number,
            "event": event_name,
            "driver_number": num,
            "driver": driver,
            "team": team,
            "grid": np.nan,
            "quali_pos": np.nan,
            "quali_time": np.nan,
            "quali_delta": np.nan,
            "finish": np.nan,
            "points": 0.0,
            "status": "",
            "pole": 0,
            "winner": 0,
            "dnf": 0,
            "first_dnf": 0,
            "fastest_lap": 0,
        })
    frame = pd.DataFrame(rows, columns=RAW_COLUMNS)
    return _merge_weekend_features(frame, year, round_number)


def collect_season(year, schedule, refresh=False, rate_limit_wait=None,
                   recheck_rounds=()):
    return common.collect_season(
        year, schedule,
        filename="extras_season_{year}.csv",
        required_columns=RAW_COLUMNS,
        result_column="finish",
        load_round=load_completed_round,
        refresh=refresh,
        rate_limit_wait=rate_limit_wait,
        recheck_rounds=recheck_rounds,
    )


def build_features(data):
    df = data.copy()
    df["driver_number"] = df["driver_number"].astype(str)
    df = df.sort_values(["round", "driver_number"]).reset_index(drop=True)
    df["team_id"] = pd.factorize(df["team"])[0]

    # round-local team aggregates
    df["team_quali_delta"] = df.groupby(["round", "team"], sort=False)["quali_delta"].transform("mean")
    df["team_race_mean"] = df.groupby(["round", "team"], sort=False)["finish"].transform("mean")
    df["team_race_points"] = df.groupby(["round", "team"], sort=False)["points"].transform("sum")
    df["team_dnf_mean"] = df.groupby(["round", "team"], sort=False)["dnf"].transform("mean")
    df["team_quali_mean"] = df.groupby(["round", "team"], sort=False)["quali_pos"].transform("mean")
    df["team_fp12_best_delta"] = df.groupby(["round", "team"], sort=False)["fp12_best_delta"].transform("mean")
    df["team_fp12_race_pace_delta"] = df.groupby(["round", "team"], sort=False)["fp12_race_pace_delta"].transform("mean")

    # sprint milestone targets, derived from the stored sprint quali/race
    # columns (no CSV schema change): 0 everywhere on non-sprint weekends
    df["sprint_pole"] = (df["sprint_quali_pos"] == 1).astype(int)
    df["sprint_win"] = (df["sprint_finish"] == 1).astype(int)
    # podium target, likewise derived (no CSV schema change): a classified
    # top-three finish — the timing position includes retirees, and NaN
    # (DNS) rows never compare true
    df["podium"] = (df["finish"] <= 3).astype(int)

    # driver history is keyed on the three-letter code, not the car number:
    # a mid-season substitution must start with its own (empty) history, not
    # inherit the seat's previous occupant's form
    by_driver = df.groupby("driver", sort=False)
    # race form (all shifted: information from before the round)
    df["driver_last_finish"] = by_driver["finish"].transform(lambda s: s.shift(1))
    df["driver_form_3"] = by_driver["finish"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["driver_form_season"] = by_driver["finish"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["driver_points_before"] = by_driver["points"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["team_form_3"] = by_driver["team_race_mean"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["team_form_season"] = by_driver["team_race_mean"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["team_points_before"] = by_driver["team_race_points"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    # milestone history
    df["driver_wins_before"] = by_driver["winner"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["driver_podiums_before"] = by_driver["podium"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["driver_fl_before"] = by_driver["fastest_lap"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["driver_dnf_count_before"] = by_driver["dnf"].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["driver_dnf_last"] = by_driver["dnf"].transform(lambda s: s.shift(1)).fillna(0.0)
    df["driver_dnf_rate_season"] = by_driver["dnf"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["team_dnf_rate_season"] = by_driver["team_dnf_mean"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    # sprint history — a driver's previous sprint results only (shift over
    # the non-null entries, so weekend N sees sprint weekends < N and never
    # its own; NaN between sprints and before the first one)
    df["sprint_quali_pos_last"] = by_driver["sprint_quali_pos"].transform(
        lambda s: s.dropna().shift(1).reindex(s.index))
    df["sprint_quali_form_season"] = by_driver["sprint_quali_pos"].transform(
        lambda s: s.dropna().shift(1).reindex(s.index).expanding(min_periods=1).mean())
    df["sprint_finish_last"] = by_driver["sprint_finish"].transform(
        lambda s: s.dropna().shift(1).reindex(s.index))
    df["sprint_form_season"] = by_driver["sprint_finish"].transform(
        lambda s: s.dropna().shift(1).reindex(s.index).expanding(min_periods=1).mean())
    # quali form
    df["quali_pos_last"] = by_driver["quali_pos"].transform(lambda s: s.shift(1))
    df["quali_form_3"] = by_driver["quali_pos"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["quali_form_season"] = by_driver["quali_pos"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["team_quali_form_3"] = by_driver["team_quali_mean"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["team_quali_form_season"] = by_driver["team_quali_mean"].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    # rolling teammate head-to-head: the margin against whoever shared the
    # garage that round (positive = ahead), averaged over the rounds before
    # this one (NaN until both members of a pairing have a comparable result)
    df["h2h_race_round"] = common.teammate_value(df, "finish") - df["finish"]
    df["h2h_quali_round"] = common.teammate_value(df, "quali_pos") - df["quali_pos"]
    df["h2h_race_season"] = by_driver["h2h_race_round"].transform(
        lambda s: s.shift(1).expanding(min_periods=1).mean())
    df["h2h_quali_season"] = by_driver["h2h_quali_round"].transform(
        lambda s: s.shift(1).expanding(min_periods=1).mean())
    # rookie / driver-change handling: rounds completed before this one
    df["rounds_before"] = by_driver.cumcount().astype(float)
    df["circuit_type_id"] = df["event"].map(common.circuit_type_id)
    return df


# --- championship model (cross-season target) --------------------------------

def _sprint_points(year):
    """Points awarded per sprint finishing position in `year`'s rules — the
    stored `points` column is race-session points only (fastest-lap point
    included when the era had it), so the title standings are computed as
    race points plus this mapping. Sprints did not exist before 2021."""
    if year <= 2020:
        return {}
    if year == 2021:
        return {1: 3.0, 2: 2.0, 3: 1.0}
    return {1: 8.0, 2: 7.0, 3: 6.0, 4: 5.0, 5: 4.0, 6: 3.0, 7: 2.0, 8: 1.0}


def season_complete(year, schedule, now=None):
    """Whether the `year` championship is decided in the data. Any year
    before the current one is over (F1 seasons never run into the next
    calendar year and the bundled CSVs are kept complete); the current
    year is complete once its calendar holds no un-run race."""
    now = utc_now() if now is None else now
    if year < now.year:
        return True
    for _, row in schedule.iterrows():
        race_utc = session_utc(row, "Race")
        if race_utc is None or race_utc > now:
            return False
    return True


def add_championship_columns(df, year, total_rounds, complete):
    """Championship standings features + champion label for ONE season's
    feature frame (the target season's extras frame or a history frame —
    both must already have run through build_features, since the label's
    tie-breaks use the derived winner/podium columns).

    Adds the corrected title points (race points plus the era's sprint
    points), the driver's standings state before each round (all shift(1)
    style — a round's own sessions never inform its "before" features, so
    an upcoming round's rows carry the standings through the last
    completed round), the team's title points, the rounds remaining, and
    the `champion` flag: 1 on every row of the season's title winner once
    the season is complete, all-0 while it runs (the same unknown-outcome
    convention the pre-mode loaders use for the other milestones). Title
    points accumulate per driver code, so a mid-season substitution starts
    at zero instead of inheriting the seat's previous occupant's tally."""
    df = df.copy()
    by_driver = df.groupby("driver", sort=False)
    df["title_points"] = (df["points"].fillna(0.0)
                          + df["sprint_finish"].map(_sprint_points(year)).fillna(0.0))
    df["champ_points_before"] = by_driver["title_points"].transform(
        lambda s: s.cumsum().shift(1)).fillna(0.0)
    leader = df.groupby("round", sort=False)["champ_points_before"].transform("max")
    # rank(ascending=False): the points leader holds standing 1, ties share it
    df["champ_standing_before"] = df.groupby("round", sort=False)[
        "champ_points_before"].rank(method="min", ascending=False)
    df["champ_gap_before"] = (leader - df["champ_points_before"]).fillna(0.0)
    df["rounds_remaining"] = float(total_rounds) - df["round"]
    # team title points per round, accumulated per driver like the pipeline's
    # other team-point features (a driver who misses rounds accumulates less)
    df["team_title_points"] = df.groupby(["round", "team"], sort=False)[
        "title_points"].transform("sum")
    df["team_title_points_before"] = by_driver["team_title_points"].transform(
        lambda s: s.cumsum().shift(1)).fillna(0.0)
    if complete:
        totals = df.groupby("driver").agg(
            pts=("title_points", "sum"), wins=("winner", "sum"), pod=("podium", "sum"))
        # title points, then the F1 countback criteria (wins, podiums) — a
        # full tie keeps the alphabetically first driver, deterministically
        champion_driver = str(totals.sort_values(
            ["pts", "wins", "pod"], ascending=[False, False, False]).index[0])
        df["champion"] = (df["driver"] == champion_driver).astype(int)
    else:
        df["champion"] = 0
    return df


def _champion_history_frame(raw):
    """One bundled race-season CSV in the extras feature shape: the champion
    pool reuses build_features so every form/history feature is computed
    exactly like the target season's frame, but the race CSVs don't store
    the extras-only columns — derive them (quali positions from best quali
    times, the winner/dnf flags from finish/status, empty fp12 pace). Only
    the champion model's features are consumed downstream; the synthesized
    columns exist so the shared build_features can run."""
    df = raw.copy()
    df["driver_number"] = df["driver_number"].astype(str)
    df = df.sort_values(["round", "driver_number"]).reset_index(drop=True)
    df["quali_pos"] = df.groupby("round")["quali_time"].rank(method="min")
    df["winner"] = (df["finish"] == 1).astype(int)
    df["dnf"] = [int(pd.notna(finish) and not _finished_like(status))
                 for finish, status in zip(df["finish"], df["status"])]
    df["fastest_lap"] = 0
    df["fp12_best_delta"] = np.nan
    df["fp12_race_pace_delta"] = np.nan
    return df


def champion_history(year):
    """Training pool for the championship model: one snapshot frame per
    bundled race season before `year` (data/season_*.csv — read from disk,
    no downloads; the extras CSVs only cover the latest seasons, while the
    race CSVs go back to 2018 and store everything the champion features
    need). Every pool season completed before the target one started, so
    training on it never leaks the target season's outcome. Returns an
    empty frame when no earlier season is bundled."""
    frames = []
    for path in sorted(common.DATA_DIR.glob("season_*.csv")):
        try:
            season_year = int(path.stem.split("_")[1])
        except (IndexError, ValueError):
            continue
        if season_year >= year:
            continue
        try:
            raw = pd.read_csv(path, dtype={"driver_number": str})
        except (OSError, ValueError):
            continue
        if raw.empty:
            continue
        feats = build_features(_champion_history_frame(raw))
        feats = add_championship_columns(
            feats, season_year, int(feats["round"].max()), complete=True)
        feats["season"] = season_year
        frames.append(feats)
    if not frames:
        print(f"No bundled race seasons before {year} — the championship model has no training history")
        return pd.DataFrame()
    pool = pd.concat(frames, ignore_index=True)
    seasons = ", ".join(str(int(f["season"].iloc[0])) for f in frames)
    print(f"Championship history: {len(frames)} completed season(s) ({seasons}), "
          f"{len(pool)} driver-round records")
    return pool


def previous_season(year):
    """The features of the season before `year` from its bundled milestone
    CSV, None when it is not bundled (they only start in 2025). Never
    downloads anything."""
    data = common.previous_season_data("extras_season_{year}.csv", year)
    return None if data is None else build_features(data)


def _train_rounds_count(train):
    """Rounds a trained model saw: the champion pool concatenates seasons
    whose round numbers repeat, so count unique (season, round) pairs
    there and unique rounds everywhere else."""
    if "season" in train.columns:
        return int(train.groupby(["season", "round"]).ngroups)
    return int(train["round"].nunique())


# --- models ------------------------------------------------------------------

def usable_features(frame, feature_names):
    """feature_names minus any column that is entirely NaN in `frame` —
    sklearn's Hist gradient boosting cannot fit a feature with no observed
    values (e.g. quali form with only round 1 trained on, sprint quali
    before the first sprint weekend)."""
    matrix = frame[feature_names].to_numpy(dtype=float)
    return [name for name, col in zip(feature_names, matrix.T) if not np.isnan(col).all()]


def make_classifier(feature_names, profile="fast", tuned_params=None):
    """Thin wrapper over the shared f1_common.make_classifier: it takes the
    feature-name list the milestone specs carry and resolves the team_id
    categorical index from it."""
    categorical = [feature_names.index("team_id")] if "team_id" in feature_names else []
    return common.make_classifier(categorical, profile, tuned_params)


# The classifier tuner moved to f1_common (the twin of tune_hyperparameters);
# the alias keeps the old module surface.
tune_classifier = common.tune_classifier


def target_rows(features, round_number, name):
    """Rows of one round a model predicts over: quali participants for the
    pole model, sprint-quali participants for the sprint models, drivers
    with a grid slot for the race milestones. A pre-quali target has no
    quali positions at all, so a prequali-capable milestone scores every
    entrant of the round instead; completed rounds without candidates
    (a non-sprint weekend for the sprint models) stay empty and surface
    the 'sprint weekends only' error."""
    spec = TARGETS[name]
    rows = features[features["round"] == round_number]
    eligible = rows[rows[spec["rows_column"]].notna()]
    if (eligible.empty and spec.get("prequali")
            and rows["quali_pos"].isna().all()):
        return rows
    return eligible


def pick_count(name):
    """How many drivers a milestone's model and baseline each pick."""
    return TARGETS[name].get("picks", 1)


def share_right(picks, actual):
    """The share of `picks` who achieved the milestone: 0 or 1 for a single
    pick, thirds for the podium's three. NaN while the outcome is unknown."""
    return sum(d in actual for d in picks) / len(picks) if actual else np.nan


def baseline_picks(rows, name):
    """The naive picks for one milestone, best first (the sort in TARGETS;
    NaN values sort last, driver_number breaks ties deterministically)."""
    cols = [c for c, _ in TARGETS[name]["baseline_sort"]]
    ascending = [a for _, a in TARGETS[name]["baseline_sort"]]
    ordered = rows.sort_values(cols, ascending=ascending, na_position="last")
    return [str(d) for d in ordered.head(pick_count(name))["driver"]]


def actual_drivers(features, round_number, name):
    """Set of drivers who actually achieved the milestone in the round
    (empty when the round's outcome is unknown — e.g. a race not yet run,
    or a round where nobody retired). First retirements can be tied (a
    lap-one pile-up), so this is genuinely a set."""
    spec = TARGETS[name]
    rows = features[(features["round"] == round_number) & (features[spec["column"]] == 1)]
    return set(rows["driver"])


def train_model(features, target_round, name, profile="fast", history=None, previous=None):
    """Fit one milestone classifier on its training set.

    Every milestone but the champion trains on all rounds before
    `target_round` of the target season. The champion model is the
    cross-season exception (TARGETS["season_history"]): its label — "this
    driver won this season's title" — is a season-level outcome, so it
    trains on `history` (the complete earlier seasons of champion_history)
    instead; the target season's own rounds never enter its training set.
    The other milestones also train on the previous season's rounds when its
    features are given in `previous` (see previous_season); the backtest
    does that only for the season's first rounds.

    Returns (model, train frame, used feature list, tuned hyperparameters);
    raises ValueError when there is no training data or no positive
    examples (a classifier cannot be fit on a single class). Training rows
    are weighted by recency (recent rounds count more); every fit
    goes through f1_common.train_or_load, which reuses an identical
    previously fitted model (f1_common's fitted-model cache) instead of
    retraining.
    """
    spec = TARGETS[name]
    if spec.get("season_history"):
        if history is None or history.empty:
            raise ValueError("no championship training history (no completed "
                             "earlier seasons are bundled)")
        train = history[history[list(spec["train_columns"])].notna().all(axis=1)]
    else:
        pool = common.training_rounds(features, target_round, previous)
        mask = pd.Series(True, index=pool.index)
        for col in spec["train_columns"]:
            mask &= pool[col].notna()
        train = pool[mask]
    if train.empty:
        raise ValueError(f"no training data before round {target_round}")
    target = train[spec["column"]].to_numpy(dtype=int)
    if np.unique(target).size < 2:
        raise ValueError(f"no {spec['label'].lower()} examples in the training rounds "
                         f"before round {target_round}")
    used = usable_features(train, spec["features"])
    X = train[used].to_numpy(dtype=float)
    categorical = [used.index(name) for name in ("team_id", "circuit_type_id")
                   if name in used] or None
    # recency weighting: pool rounds are keyed season-unique (the champion
    # pool repeats bare round numbers across seasons), in-season rounds decay
    # on the round distance alone
    if "season" in train.columns:
        round_keys = (train["season"].astype(int) * 1000
                      + train["round"].astype(int)).to_numpy()
        weights = common.recency_sample_weights(
            round_keys, common.RECENCY_HALF_LIFE_POOL_ROUNDS)
        options = {"sample_weight": weights}
    else:
        # a pool with the previous season (negative round numbers) decays
        # more slowly and bounds the tuner, as in the race pipeline
        options = common.round_fit_options(train["round"].to_numpy())
    model, tuned = common.train_or_load(
        f"extras:{name}", X, target, train["round"].to_numpy(),
        profile=profile, categorical_features=categorical, classifier=True,
        **options)
    return model, train, used, tuned


def predict_round(model, features, target_round, name, use_features=None):
    """Score every eligible driver of the round; rows sorted by predicted
    probability (ties broken by the driver_number pre-sort). Returns an
    empty frame when the round has no eligible candidates (e.g. a
    non-sprint weekend for the sprint milestones)."""
    spec = TARGETS[name]
    use_features = spec["features"] if use_features is None else use_features
    rows = target_rows(features, target_round, name).copy()
    if rows.empty:
        return rows
    rows = rows.sort_values("driver_number")
    rows["probability"] = model.predict_proba(rows[use_features].to_numpy(dtype=float))[:, 1]
    rows["pred_rank"] = rows["probability"].rank(method="first", ascending=False).astype(int)
    return rows.sort_values("pred_rank")


def backtest_records(features, min_train_rounds, profile="fast", milestone="pole",
                     history=None, opener=None):
    """Rolling backtest of ONE milestone model (selected with the
    `milestone` key of TARGETS / the CLI --milestone flag / the web-app
    Milestone selectbox); one metrics dict per predicted round. The champion
    model additionally receives its cross-season `history` pool — every
    round then trains on the same pool (the target season contributes no
    training rows), so what varies per round is only the standings state
    the model scores.

    Each record carries the hit flags for the model top pick, the model
    top-3 and the naive baseline, the predicted/baseline/actual driver
    names, and the probability the model assigned to its own pick and to
    the actual driver. For the podium `hit` and `base` are the share of the
    three picks that finished on it (see share_right), `picks`, `baseline`
    and `actual` name three drivers, and the two probabilities are averages
    over them. Rounds without a first retirement (nobody retired)
    score NaN when the first-retirement model is selected, so hit rates
    average only over rounds where the milestone exists. Completed rounds
    with no eligible candidates at all (non-sprint weekends for the sprint
    milestones) are skipped, while a pre-quali target round rides along as
    the last row with NaN hits — its outcome is not known yet, exactly
    like the race-milestone rows of a pre-mode round. Prints one live
    progress line per trained model (streamed into the web app's log).

    A round with fewer than `min_train_rounds` earlier rounds is skipped,
    unless `opener` holds the previous season's features (previous_season):
    then it trains on that season too, and its record says so
    (`with_previous`). The champion model ignores `opener`.
    """
    spec = TARGETS[milestone]
    if spec.get("season_history"):
        opener = None
    rounds = sorted(features["round"].unique())
    tune_note = " (tuning hyperparameters)" if profile == "optimized" else ""
    n_picks = pick_count(milestone)
    records = []
    for r in rounds:
        train_previous = common.backtest_previous(rounds, r, min_train_rounds, None, opener)
        if train_previous is False:
            continue
        # a completed round with no eligible candidates (a non-sprint
        # weekend for the sprint milestones) has nothing to predict or
        # score; an upcoming pre-quali target has no results yet either,
        # but rides along unscored instead of being skipped
        round_rows = features.loc[features["round"] == r]
        if (round_rows[spec["rows_column"]].notna().sum() == 0
                and round_rows["finish"].notna().any()):
            continue
        event = str(features.loc[features["round"] == r, "event"].iloc[0])
        rec = {"round": r, "event": event, "with_previous": train_previous is not None,
               "dnf_any": int(((features["round"] == r) & (features["dnf"] == 1)).any())}
        common.vprint(1, f"backtest round {r:>2}  {event}: training {spec['label'].lower()} model{tune_note}...")
        try:
            model, train, used, _ = train_model(features, r, milestone, profile, history,
                                               train_previous)
        except ValueError:
            rec.update({"hit": np.nan, "top3": np.nan, "base": np.nan,
                        "picks": None, "actual": None, "baseline": None,
                        "pick_proba": np.nan, "actual_proba": np.nan})
            records.append(rec)
            continue
        rec["train_rounds"] = _train_rounds_count(train)
        ranked = predict_round(model, features, r, milestone, used)
        actual = actual_drivers(features, r, milestone)
        favourites = ranked.head(n_picks)
        picks = [str(d) for d in favourites["driver"]]
        top3 = [str(d) for d in ranked.head(3)["driver"]]
        base = baseline_picks(target_rows(features, r, milestone), milestone)
        # tied first retirements are one right answer, so the best chance
        # among them counts; the podium's three are three
        actual_proba = ranked.loc[ranked["driver"].isin(actual), "probability"].agg(
            "mean" if n_picks > 1 else "max")
        rec.update({
            "hit": share_right(picks, actual),
            "top3": float(any(d in actual for d in top3)) if actual else np.nan,
            "base": share_right(base, actual),
            "picks": " / ".join(picks),
            "actual": " / ".join(sorted(actual)) if actual else None,
            "baseline": " / ".join(base),
            "pick_proba": float(favourites["probability"].mean()),
            "actual_proba": float(actual_proba) if actual else np.nan,
        })
        records.append(rec)
        if common.VERBOSITY >= 2 and pd.notna(rec.get("hit")):
            outcome = (f"{round(n_picks * rec['hit'])} of {n_picks}" if n_picks > 1
                       else "hit" if rec["hit"] == 1 else "miss")
            common.vprint(2, f"  round {r:>2} result: pick {rec['picks']} "
                          f"({100 * rec['pick_proba']:.0f}%) | baseline {rec['baseline']} "
                          f"| actual {rec['actual']} | {outcome}")
    return records


def _hit_rate(records, field):
    values = [rec[field] for rec in records if pd.notna(rec.get(field))]
    return float(np.mean(values)) if values else np.nan


def backtest_report(records, milestone="pole"):
    spec = TARGETS[milestone]
    label = spec["label"].lower()
    n_picks = pick_count(milestone)
    what = f"model top {n_picks}" if n_picks > 1 else "model top pick"
    print(f"\n=== Rolling backtest: {label} ({what} vs naive baselines) ===")
    if common.VERBOSITY >= 1:
        pick_width, base_width, actual_width = (15, 15, 15) if n_picks > 1 else (6, 9, 10)
        print(f"{'rd':>3}  {'event':<26} {'pick':>{pick_width}} {'baseline':>{base_width}} "
              f"{'actual':>{actual_width}} {'hit':>6}")
        for rec in records:
            hit = rec.get("hit")
            if n_picks > 1:
                mark = f"{round(n_picks * hit)}/{n_picks}" if pd.notna(hit) else "?"
            else:
                mark = "hit" if hit == 1 else ("-" if pd.notna(hit) else "?")
            actual = rec.get("actual") or "—"
            if milestone == "first_dnf" and not rec.get("dnf_any"):
                actual = "no retirement"
            print(f"{rec['round']:>3}  {rec['event']:<26} {str(rec.get('picks') or '—'):>{pick_width}} "
                  f"{str(rec.get('baseline') or '—'):>{base_width}} {actual:>{actual_width}} {mark:>6}")
    if not records:
        print("not enough completed rounds for a backtest yet")
        return
    n = len(records)
    n_scored = sum(1 for rec in records if pd.notna(rec.get("hit")))
    if milestone == "first_dnf":
        denom = f" ({n_scored} rounds with a retirement)"
    elif milestone.startswith("sprint_"):
        denom = " (sprint weekends)"
    else:
        denom = ""
    print(f"\nMean over {n} predicted rounds{denom}:")
    titles = (("model top-1 hit", "model top-3 hit", "baseline hit") if n_picks == 1
              else ("model drivers right", "model at least one", "baseline drivers right"))
    for title, field in zip(titles, ("hit", "top3", "base")):
        rate = _hit_rate(records, field)
        print(f"{title:<22}" + (f"{100 * rate:>9.0f}%" if pd.notna(rate) else "        –"))


def final_predictions(features, target, profile="fast", milestone="pole",
                      history=None):
    """Train ONE final milestone model (the `milestone` key of TARGETS) on
    its training set and score the target round's drivers — the rounds
    before `target` for every milestone but the champion, whose model
    trains on the cross-season `history` pool instead (see train_model).

    Returns a single entry holding the milestone name, the model, its
    training frame, the feature list it actually used, the hyperparameters
    the profile picked, the ranked prediction table (with probabilities),
    the picks (three for the podium), the naive baseline's, the share of
    the model's that was right ("hit"), and the actual milestone
    drivers when already known (milestones with pre_scored in TARGETS —
    pole, sprint pole and sprint winner — are all decided before the race,
    so they are scored even in pre mode; the other race milestones only in
    post mode; the champion only once the season is complete). When the
    model cannot train or the round has no eligible candidates (e.g. a
    non-sprint weekend), the entry carries an "error" message instead.
    Prints one live progress line (streamed into the web app's log).
    """
    spec = TARGETS[milestone]
    tune_note = " (tuning hyperparameters)" if profile == "optimized" else ""
    common.vprint(1, f"training final {spec['label'].lower()} model{tune_note}...")
    try:
        model, train, used, tuned = train_model(features, target, milestone, profile,
                                                history)
    except ValueError as exc:
        return {"name": milestone, "error": str(exc)}
    table = predict_round(model, features, target, milestone, used)
    if table.empty:
        suffix = " (sprint weekends only)" if milestone.startswith("sprint_") else ""
        return {"name": milestone,
                "error": f"no {spec['label'].lower()} candidates for this round{suffix}"}
    actual = sorted(actual_drivers(features, target, milestone))
    picks = [str(d) for d in table.head(pick_count(milestone))["driver"]]
    return {
        "name": milestone,
        "model": model,
        "train": train,
        "features": used,
        "params": tuned,
        "table": table,
        "top1": picks[0],
        "top3": [str(d) for d in table.head(3)["driver"]],
        "picks": picks,
        "baseline": baseline_picks(target_rows(features, target, milestone), milestone),
        "actual": actual,
        "hit": share_right(picks, actual) if actual else None,
        "train_rounds": _train_rounds_count(train),
    }


def importance_scores(model, feature_names, X, y, n_repeats=5):
    """Permutation importance (log-loss increase when shuffled) as a
    DataFrame, ordered like the CLI report (descending importance)."""
    from sklearn.inspection import permutation_importance  # lazy: slow import (see f1_common)
    result = permutation_importance(
        model, X, y,
        scoring="neg_log_loss",
        n_repeats=n_repeats,
        random_state=42,
    )
    order = np.argsort(result.importances_mean)[::-1]
    return pd.DataFrame({
        "feature": [feature_names[i] for i in order],
        "importance": result.importances_mean[order],
        "std": result.importances_std[order],
    })


def importance_frame(pred):
    """Permutation importance for the final model, as a DataFrame."""
    if "error" in pred:
        return pd.DataFrame(columns=["feature", "importance", "std"])
    used = pred["features"]
    return importance_scores(
        pred["model"], used, pred["train"][used].to_numpy(dtype=float),
        pred["train"][TARGETS[pred["name"]]["column"]].to_numpy(dtype=int))


def importance_report(pred, width=24):
    if "error" in pred:
        return
    scores = importance_frame(pred)
    print(f"\nFeature importance ({TARGETS[pred['name']]['label']} model, permutation, "
          "increase in log loss when shuffled):")
    for row in scores.itertuples():
        spread = f" ±{row.std:.3f}" if common.VERBOSITY >= 2 else ""
        print(f"  {row.feature:<{width}} {row.importance:+.3f}{spread}")


def final_report(features, year, target, event_name, mode, profile="fast",
                 milestone="pole", history=None):
    pred = final_predictions(features, target, profile, milestone, history)
    spec = TARGETS[milestone]
    print(f"\n=== Prediction: {year} {event_name} (round {target}) — {spec['label']} ===")
    if mode == "pre" and spec.get("pre_scored"):
        print(f"pre-race mode: the {spec['label'].lower()} is already decided (it happens "
              "before the race), so the model's call is scored below")
    if mode == "prequali":
        print("pre-quali mode: the weekend's qualifying has not happened yet, so this model")
        if milestone == "champion":
            print("predicts from the standings, practice and season form — its call is")
            print("scored once the season is complete")
        else:
            print("predicts from practice, sprint and season-form information — run again later")
            print("in the weekend to score the call")
    if "error" in pred:
        print(f"\nNo model — {pred['error']}")
        return pred
    print(f"\n{spec['label']} — predicted: {' / '.join(pred['picks'])}")
    print(f"baseline pick ({spec['baseline_note']}): {' / '.join(pred['baseline'])}")
    table = pred["table"] if common.VERBOSITY >= 2 else pred["table"].head(5)
    for i, (_, row) in enumerate(table.iterrows(), 1):
        print(f"  {i:>2}  {row['driver']:<4} {row['team']:<20} {100 * row['probability']:>5.1f}%")
    if pred["actual"]:
        n_picks = len(pred["picks"])
        verdict = (f"{round(n_picks * pred['hit'])} of {n_picks} right" if n_picks > 1
                   else "hit" if pred["hit"] else "miss")
        print(f"  actual: {' / '.join(pred['actual'])}  ({verdict})")
    elif mode == "post" or spec.get("pre_scored"):
        print("  actual: not known yet")
    if profile == "optimized":
        untuned = "fast defaults (no clearly better combination found)"
        print(f"\nTuned hyperparameters ({spec['label']} model): "
              f"{common.format_params(pred['params']) or untuned}")
    if common.VERBOSITY >= 1:
        importance_report(pred)
    return pred


def practice_done_by(row, now):
    for name in ("Practice 3", "Practice 2", "Practice 1"):
        utc = session_utc(row, name)
        if utc is not None and utc < now - PRACTICE_BUFFER:
            return True
    return False


def is_sprint_weekend(row):
    """Whether the schedule row's weekend has sprint sessions (fastf1
    names them 'Sprint' and 'Sprint Qualifying') — the sprint models can
    only ever be trained or scored on these weekends."""
    return any(row.get(f"Session{i}") in ("Sprint", "Sprint Qualifying")
               for i in range(1, 6))


def _prequali_note(row, now):
    if not practice_done_by(row, now):
        print(f"\nNo practice sessions have finished yet, so the model relies on")
        print("season form only - run again after practice (or qualifying) for sharper predictions")


def _upcoming_quali_mode(row, now):
    """(round, mode, event) for an upcoming weekend a pre-quali-capable
    milestone predicts: 'pre' once its qualifying has run, 'prequali'
    before that (with the no-practice note when needed)."""
    quali_utc = session_utc(row, "Qualifying")
    if quali_utc is not None and quali_utc < now:
        return int(row["RoundNumber"]), "pre", str(row["EventName"])
    _prequali_note(row, now)
    return int(row["RoundNumber"]), "prequali", str(row["EventName"])


def resolve_target(args, year, schedule, data):
    completed = sorted(data["round"].unique())
    if not completed:
        raise SystemExit(f"no completed rounds found for the {year} season")
    now = utc_now()
    upcoming = []
    for _, row in schedule.iterrows():
        race_utc = session_utc(row, "Race")
        if race_utc is not None and race_utc > now:
            upcoming.append(row)

    # which milestones can run before a round's qualifying: the pole model
    # on any weekend (its feature set never includes the target round's
    # qualifying) and the sprint models on sprint weekends, where both
    # sprint sessions happen before qualifying. The race milestones need
    # the grid and keep requiring quali to be done.
    milestone = getattr(args, "milestone", None) or "pole"
    prequali_ok = bool(TARGETS[milestone].get("prequali"))
    sprint_only = milestone.startswith("sprint_")

    if args.next:
        if not upcoming:
            raise SystemExit("no upcoming race left on this season's calendar")
        row = upcoming[0]
        if sprint_only and not is_sprint_weekend(row):
            sprints = [r for r in upcoming if is_sprint_weekend(r)]
            if sprints:
                nxt = sprints[0]
                raise SystemExit(
                    f"the next round ({row['EventName']}) is not a sprint weekend - the "
                    f"next sprint weekend is round {int(nxt['RoundNumber'])} "
                    f"({nxt['EventName']}), use --predict-round {int(nxt['RoundNumber'])}")
            raise SystemExit(f"the next round ({row['EventName']}) is not a sprint weekend "
                             "and none is left on this season's calendar")
        if prequali_ok:
            return _upcoming_quali_mode(row, now)
        quali_utc = session_utc(row, "Qualifying")
        if quali_utc is None or quali_utc > now:
            raise SystemExit(f"qualifying for the {row['EventName']} has not happened yet, retry after quali")
        return int(row["RoundNumber"]), "pre", str(row["EventName"])

    if args.predict_round is not None:
        rn = args.predict_round
        match = schedule[schedule["RoundNumber"] == rn]
        if match.empty:
            raise SystemExit(f"round {rn} is not on the {year} calendar")
        row = match.iloc[0]
        race_utc = session_utc(row, "Race")
        quali_utc = session_utc(row, "Qualifying")
        if race_utc is not None and race_utc < now:
            if rn in completed:
                return rn, "post", str(row["EventName"])
            raise SystemExit(f"round {rn} happened recently but is not in the cache yet, retry in a few hours")
        if sprint_only and not is_sprint_weekend(row):
            raise SystemExit(f"round {rn} ({row['EventName']}) is not a sprint weekend - "
                             "the sprint models have nothing to predict")
        if quali_utc is not None and quali_utc < now:
            return rn, "pre", str(row["EventName"])
        if prequali_ok:
            _prequali_note(row, now)
            return rn, "prequali", str(row["EventName"])
        raise SystemExit(f"cannot predict round {rn}: qualifying has not happened yet")

    if upcoming:
        row = upcoming[0]
        if sprint_only:
            # the sprint models skip non-sprint weekends entirely: predict
            # the next sprint weekend, or review the last completed sprint
            # round once none is left on the calendar
            sprints = [r for r in upcoming if is_sprint_weekend(r)]
            if sprints:
                srow = sprints[0]
                if int(srow["RoundNumber"]) != int(row["RoundNumber"]):
                    print(f"\nThe next round ({row['EventName']}) is not a sprint weekend,")
                    print("so the sprint models jump to the next sprint weekend on the calendar")
                return _upcoming_quali_mode(srow, now)
            sprint_done = data.loc[data["sprint_quali_pos"].notna(), "round"]
            if not sprint_done.empty:
                last = int(sprint_done.max())
                last_event = str(data.loc[data["round"] == last, "event"].iloc[0])
                print(f"\nNo sprint weekend is left on the {year} calendar,")
                print("so the sprint models demonstrate on the last completed sprint round instead")
                return last, "post", last_event
            last_event = str(data.loc[data["round"] == completed[-1], "event"].iloc[0])
            print(f"\nNo sprint weekend is left or completed in the {year} season yet,")
            print("so the sprint models demonstrate on the last completed round instead")
            return completed[-1], "post", last_event
        quali_utc = session_utc(row, "Qualifying")
        if quali_utc is not None and quali_utc < now:
            print(f"\nNext round ({row['EventName']}) has qualifying done -> predicting its milestones")
            return int(row["RoundNumber"]), "pre", str(row["EventName"])
        if prequali_ok:
            print(f"\nQualifying for the next round ({row['EventName']}) has not happened yet,")
            print(f"so the {milestone.replace('_', ' ')} model predicts it before qualifying runs")
            _prequali_note(row, now)
            return int(row["RoundNumber"]), "prequali", str(row["EventName"])
        last_event = str(data.loc[data["round"] == completed[-1], "event"].iloc[0])
        print(f"\nQualifying for the next round ({row['EventName']}) has not happened yet,")
        print(f"so the models demonstrate on the last completed round instead")
        return completed[-1], "post", last_event

    last_event = str(data.loc[data["round"] == completed[-1], "event"].iloc[0])
    print(f"\nThe {year} season is finished -> demonstrating on the final round")
    return completed[-1], "post", last_event


def main():
    parser = argparse.ArgumentParser(
        description="F1 milestone prediction (pole, winner, podium, first retirement, "
                    "fastest lap, sprint pole, sprint winner, championship winner) "
                    "using fastf1 and gradient boosting")
    parser.add_argument("--season", type=int, default=None,
                        help="season year (default: current year, falls back to previous year)")
    parser.add_argument("--predict-round", type=int, default=None,
                        help="round number to predict (default: auto-select)")
    parser.add_argument("--next", action="store_true",
                        help="predict the next race weekend's milestones (the race milestones "
                             "require its qualifying to be done; the pole, sprint and "
                             "championship models also predict before it)")
    parser.add_argument("--min-train-rounds", type=int, default=MIN_TRAIN_ROUNDS,
                        help="minimum completed rounds needed before first prediction (default: 5)")
    parser.add_argument("--milestone", choices=list(TARGETS), default="pole",
                        help="which milestone model to run: pole, winner, podium, "
                             "first_dnf, fastest_lap, sprint_pole, sprint_win or "
                             "champion — only this one model is trained and "
                             "backtested (default: pole)")
    parser.add_argument("--model", choices=common.MODEL_PROFILES, default="fast",
                        help="model profile: 'fast' uses fixed hyperparameters, "
                             "'optimized' tunes them per model by minimizing "
                             "cross-validated log loss (better calibrated picks, slower run)")
    parser.add_argument("--refresh", action="store_true",
                        help="re-download season data, ignoring the local cache")
    common.add_verbosity_args(parser)
    common.add_model_cache_args(parser)
    args = parser.parse_args()
    common.apply_verbosity(args)
    common.apply_model_cache(args)

    setup()
    year = args.season or datetime.now().year
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    data = collect_season(year, schedule, refresh=args.refresh)
    if data.empty:
        year -= 1
        print(f"\nNo completed rounds this season yet, falling back to {year}")
        schedule = fastf1.get_event_schedule(year, include_testing=False)
        data = collect_season(year, schedule, refresh=args.refresh)
        if data.empty:
            raise SystemExit("no race data available")

    target, mode, event_name = resolve_target(args, year, schedule, data)
    if mode == "prequali":
        completed_rounds = sorted(data["round"].unique())
        fallback = data[data["round"] == completed_rounds[-1]]
        upcoming = load_upcoming_round_prequali(year, target, event_name, fallback)
        data = pd.concat([data[data["round"] != target], upcoming], ignore_index=True)
    elif mode == "pre":
        upcoming = load_upcoming_round(year, target, event_name)
        data = pd.concat([data[data["round"] != target], upcoming], ignore_index=True)

    spec = TARGETS[args.milestone]
    features = build_features(data)
    history = None
    if args.milestone == "champion":
        # championship standings features + label for the target season, and
        # the cross-season training pool (complete seasons before this one)
        features = add_championship_columns(
            features, year, int(schedule["RoundNumber"].max()),
            season_complete(year, schedule))
        history = champion_history(year)
    print(f"\nMilestone: {spec['label'].lower()}")
    print(f"Dataset: {features['round'].nunique()} rounds, {len(features)} driver-round records")
    print(f"Features: {', '.join(spec['features'])}")

    backtest_report(backtest_records(features, args.min_train_rounds, args.model,
                                     args.milestone, history), args.milestone)
    final_report(features, year, target, event_name, mode, args.model, args.milestone,
                 history)


if __name__ == "__main__":
    main()
