"""Milestone prediction: pole sitter, race winner, race podium, first
retirement, fastest-lap driver, sprint pole sitter, sprint winner or
championship winner — ONE small model per run, selected with the CLI
--milestone flag or the web-app Milestone selectbox.

The selected model gives every driver of the target round a chance to achieve
the milestone; the best chance is the predicted driver. A podium has three
right answers, so there the three best chances are the picks, scored by how
many of them finished on it (`picks` in TARGETS). The models themselves are in
milestone_odds: they score the drivers of one session against each other, so
the chances add up to one winner (three podium places), and learn from every
bundled season (past_seasons).

What a model may know follows the weekend. The pole model uses past qualifying
form and practice (FP1/FP2, and FP3 once it has run), so it never needs the
target round's qualifying and runs in three modes: "post" reviews a completed
round, "pre" predicts after qualifying (the pole flag is known, so the call is
scored) and "prequali" predicts before qualifying — entrants come from practice
(or the last completed round). The winner, podium and fastest-lap models use
the grid, the gap to pole and race form; the first retirement uses the
retirement odds of the race pipeline; all four need qualifying to have
happened. The sprint models are the pole and winner models for the sprint
weekend's own sessions, which run before the Grand Prix qualifying: sprint pole
knows FP1 and past form, sprint winner also the sprint grid.

The first-retirement and fastest-lap targets are derived from the laps-completed
and fastest-lap-rank fields of the official race classification (Jolpica/Ergast),
which neither of the other two pipelines stores, so this pipeline keeps its own
season CSV (extras_season_{year}.csv, 2025 onwards). For the seasons before that
past_seasons derives the milestones from the race and qualifying CSVs.

The championship milestone plays out the season's remaining races from the title
standings before the round (points incl. sprint points) and each driver's recent
points. Its label is only known once a season ends; its naive baseline is the
current points leader.

Driver history is keyed on the driver code: a mid-season substitution starts
fresh.
"""

import argparse
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import fastf1
from fastf1.ergast import Ergast
from fastf1.exceptions import DataNotLoadedError

import f1_common as common
import milestone_odds

MIN_TRAIN_ROUNDS = common.MIN_TRAIN_ROUNDS
PRACTICE_BUFFER = timedelta(hours=2)

PRACTICE_SESSIONS_QUALI = ("FP1", "FP2")   # pole models: the day before qualifying
PRACTICE_SESSIONS_FP3 = ("FP3",)           # pole model: hours before, not on sprint weekends
PRACTICE_SESSIONS_RACE = ("FP1", "FP2", "FP3")  # race milestones: pre-race

FP12_COLS = ["fp12_race_pace_delta", "fp12_best_delta", "fp12_laps"]
FP3_COLS = ["fp3_best_delta"]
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
] + FP12_COLS + FP3_COLS + FP_COLS + SPRINT_QUALI_COLS + SPRINT_RACE_COLS

TARGETS = {
    "pole": {
        "label": "Pole position",
        "column": "pole",
        "rows_column": "quali_pos",
        # the pole feature set never includes the target round's
        # qualifying, so this model can also predict a round before its
        # qualifying has run (the race milestones need the grid and cannot)
        "prequali": True,
        "features": milestone_odds.POLE_INPUTS,
        "model": milestone_odds.PlaceOdds,
        "options": {"depth": 3, "optional": milestone_odds.POLE_INPUTS[-1:]},
        "baseline_sort": (("quali_form_season", True), ("driver_number", True)),
        "baseline_note": "best average qualifying position this season",
        "pre_scored": True,
    },
    "winner": {
        "label": "Race winner",
        "column": "winner",
        "rows_column": "grid",
        "features": milestone_odds.RACE_INPUTS,
        "model": milestone_odds.PlaceOdds,
        "baseline_sort": (("grid", True), ("driver_number", True)),
        "baseline_note": "the driver starting from pole (grid P1)",
    },
    "podium": {
        "label": "Race podium",
        "column": "podium",
        "rows_column": "grid",
        "features": milestone_odds.RACE_INPUTS,
        "model": milestone_odds.PlaceOdds,
        "options": {"depth": 3, "places": 3},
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
        "features": milestone_odds.RETIREMENT_INPUTS,
        "model": milestone_odds.FirstOut,
        "baseline_sort": (("driver_dnf_count_before", False), ("driver_form_season", False), ("driver_number", True)),
        "baseline_note": "the driver with the most retirements this season",
    },
    "fastest_lap": {
        "label": "Fastest lap",
        "column": "fastest_lap",
        "rows_column": "grid",
        "features": milestone_odds.RACE_INPUTS,
        "model": milestone_odds.PlaceOdds,
        "baseline_sort": (("driver_fl_before", False), ("quali_delta", True), ("driver_number", True)),
        "baseline_note": "most fastest laps this season, then the fastest qualifier",
    },
    "sprint_pole": {
        "label": "Sprint pole",
        "column": "sprint_pole",
        "rows_column": "sprint_quali_pos",
        # the sprint sessions happen before the weekend's Grand Prix
        # qualifying, so both sprint models can also predict before it
        "prequali": True,
        "features": milestone_odds.QUALI_INPUTS,
        "model": milestone_odds.PlaceOdds,
        "options": {"depth": 3},
        "baseline_sort": (("sprint_quali_form_season", True), ("quali_form_season", True), ("driver_number", True)),
        "baseline_note": "best previous sprint-quali form, then best season quali form",
        "pre_scored": True,
    },
    "sprint_win": {
        "label": "Sprint winner",
        "column": "sprint_win",
        "rows_column": "sprint_quali_pos",
        "prequali": True,
        "features": milestone_odds.SPRINT_INPUTS,
        "model": milestone_odds.PlaceOdds,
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
        # the standings are known before qualifying, so this model also
        # predicts a round whose quali has not run
        "prequali": True,
        "features": milestone_odds.TITLE_INPUTS,
        "model": milestone_odds.TitleRace,
        "baseline_sort": (("champ_points_before", False),
                          ("driver_wins_before", False),
                          ("driver_number", True)),
        "baseline_note": "the current championship leader (most points, then most wins)",
        # with hardly a point scored there is no leader to compare with
        "first_rounds_skipped": MIN_TRAIN_ROUNDS,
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


#: The results give these cars a place too, but they were never in the race.
NOT_STARTED = ("Did not start", "Withdrew")


def _retired(finish, status):
    """Whether a car dropped out during the race."""
    return bool(pd.notna(finish) and str(status) not in NOT_STARTED and not _finished_like(status))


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
    fp3 = common.practice_features(year, round_number, PRACTICE_SESSIONS_FP3,
                                   mirror_only=mirror_only)
    if not fp3.empty:
        for col in FP3_COLS:
            frame[col] = frame["driver_number"].map(fp3[col.replace("fp3_", "fp_", 1)])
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
        if _retired(finish, rres.at[num, "Status"]):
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
        dnf = _retired(finish, status)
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
    """The season's rows with the milestones the CSV does not store and what the
    naive baselines sort by, all of it from earlier rounds. The inputs of the
    models are milestone_odds' own: they look back over several seasons."""
    df = data.copy()
    df["driver_number"] = df["driver_number"].astype(str)
    df = df.sort_values(["round", "driver_number"]).reset_index(drop=True)
    # 0 everywhere on non-sprint weekends
    df["sprint_pole"] = (df["sprint_quali_pos"] == 1).astype(int)
    df["sprint_win"] = (df["sprint_finish"] == 1).astype(int)
    # a classified top-three finish: the timing position includes retirees,
    # and NaN (DNS) rows never compare true
    df["podium"] = (df["finish"] <= 3).astype(int)

    # driver history is keyed on the three-letter code, not the car number:
    # a mid-season substitution must start with its own (empty) history, not
    # inherit the seat's previous occupant's form
    by_driver = df.groupby("driver", sort=False)
    for name, column in (("driver_wins_before", "winner"), ("driver_fl_before", "fastest_lap"),
                         ("driver_dnf_count_before", "dnf")):
        df[name] = by_driver[column].transform(lambda s: s.cumsum().shift(1)).fillna(0.0)
    for name, column in (("driver_form_season", "finish"), ("quali_form_season", "quali_pos")):
        df[name] = by_driver[column].transform(lambda s: s.shift(1).expanding(min_periods=1).mean())
    # previous sprint weekends only (a shift over the non-null entries)
    df["sprint_quali_form_season"] = by_driver["sprint_quali_pos"].transform(
        lambda s: s.dropna().shift(1).reindex(s.index).expanding(min_periods=1).mean())
    return df


# --- championship standings --------------------------------------------------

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
    """The title standings before each round and the champion label for ONE
    season's build_features frame.

    title_points are the round's race points plus the era's sprint points,
    champ_points_before their sum over the earlier rounds (so an upcoming
    round's rows carry the standings through the last completed one),
    rounds_remaining the rounds after this one, and `champion` is 1 on every
    row of the title winner once the season is complete, all 0 while it runs.
    Title points accumulate per driver code, so a mid-season substitution
    starts at zero instead of inheriting the seat's previous occupant's."""
    df = df.copy()
    df["title_points"] = (df["points"].fillna(0.0)
                          + df["sprint_finish"].map(_sprint_points(year)).fillna(0.0))
    df["champ_points_before"] = df.groupby("driver", sort=False)["title_points"].transform(
        lambda s: s.cumsum().shift(1)).fillna(0.0)
    df["rounds_remaining"] = float(total_rounds) - df["round"]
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


# --- earlier seasons ----------------------------------------------------------

#: The bonus point for the fastest lap: these seasons, top-ten finishers only.
FASTEST_LAP_POINT = range(2019, 2025)
RACE_POINTS = dict(enumerate((25, 18, 15, 12, 10, 8, 6, 4, 2, 1), start=1))


def _bundled_milestones(year):
    """A past season in the shape of the milestone CSV: the file itself, or
    what the race and qualifying CSVs tell; None without either.

    Those two hold the pole, the winner and the podium. The first retirement is
    the car classified last of the retired ones, since they are ranked by
    distance (it matches the milestone CSVs in every round of 2025 and 2026, but
    names one car where several went out together). The fastest lap shows in the
    points while it earned one; a race where nobody got it stays without."""
    paths = [common.DATA_DIR / f"{name}_season_{year}.csv" for name in ("extras", "quali")]
    paths.append(common.DATA_DIR / f"season_{year}.csv")
    milestones, quali, race = (pd.read_csv(p, dtype={"driver_number": str}) if p.exists() else None
                               for p in paths)
    if milestones is not None:
        return milestones
    if race is None or quali is None or race.empty:
        return None
    key = ["round", "driver_number"]
    from_quali = {"quali_pos": "quali_pos", "sprint_quali_pos": "sprint_quali_pos",
                  "sprint_quali_delta": "sprint_quali_delta", "fp_race_pace_delta": "fp12_race_pace_delta",
                  "fp_best_delta": "fp12_best_delta", "fp_laps": "fp12_laps",
                  "fp3_best_delta": "fp3_best_delta"}
    data = race.drop(columns="sprint_quali_pos").merge(
        quali[key + list(from_quali)].rename(columns=from_quali), on=key, how="left")
    data["pole"] = (data["quali_pos"] == 1).astype(int)
    data["winner"] = (data["finish"] == 1).astype(int)
    data["dnf"] = [int(_retired(*car)) for car in zip(data["finish"], data["status"])]
    data["first_dnf"] = data["fastest_lap"] = 0
    data.loc[data[data["dnf"] == 1].groupby("round")["finish"].idxmax(), "first_dnf"] = 1
    if year in FASTEST_LAP_POINT:
        bonus = data["points"] - data["finish"].map(RACE_POINTS) == 1
        alone = bonus.groupby(data["round"]).transform("sum") == 1
        data["fastest_lap"] = (bonus & alone).astype(int)
    return data


def past_seasons(year):
    """Every bundled season before `year`, oldest first, as one frame of
    features with a `season` column: what the milestone models learn from
    besides this season's own rounds. Never downloads anything; empty when
    nothing earlier is bundled."""
    frames = []
    for path in sorted(common.DATA_DIR.glob("season_*.csv")):
        season = path.stem.removeprefix("season_")
        if not season.isdigit() or int(season) >= year:
            continue
        data = _bundled_milestones(int(season))
        if data is None or data.empty:
            continue
        features = build_features(data)
        frames.append(add_championship_columns(
            features, int(season), int(features["round"].max()), complete=True)
            .assign(season=int(season)))
    if not frames:
        print(f"No bundled seasons before {year} - the milestone models learn from {year} alone")
        return pd.DataFrame()
    pool = pd.concat(frames, ignore_index=True)
    print(f"Milestone history: {len(frames)} earlier season(s) "
          f"({int(pool['season'].min())}-{int(pool['season'].max())}), {len(pool)} driver-round records")
    return pool


# --- models ------------------------------------------------------------------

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


def predictor(features, name, history=None):
    """The milestone's model over this season's `features` and the seasons in
    `history` (past_seasons). `fit` it on the rounds before any round."""
    spec = TARGETS[name]
    return spec["model"](features, name, history, spec["features"], **spec.get("options", {}))


def predict_round(model, rows):
    """`rows` (target_rows of one round) with their chances from the rounds
    before, best first (ties broken by the driver_number pre-sort), and the
    fitted model. Raises ValueError when there is nothing to learn from."""
    rows = rows.sort_values("driver_number")
    fitted = model.fit(rows)
    rows["probability"] = fitted.chances(model.inputs_of(rows))
    rows["pred_rank"] = rows["probability"].rank(method="first", ascending=False).astype(int)
    return rows.sort_values("pred_rank"), fitted


def backtest_records(features, min_train_rounds=0, milestone="pole", history=None):
    """Rolling backtest of ONE milestone model; one metrics dict per predicted
    round, each from the rounds before it and the earlier seasons in `history`.
    Rounds with fewer than `min_train_rounds` earlier rounds this season are
    skipped (`first_rounds_skipped` in TARGETS sets a minimum).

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
    like the race-milestone rows of a pre-mode round.
    """
    spec = TARGETS[milestone]
    n_picks = pick_count(milestone)
    common.vprint(1, f"backtest: {spec['label'].lower()} model, round by round...")
    model = predictor(features, milestone, history)
    skipped = max(min_train_rounds, spec.get("first_rounds_skipped", 0))
    records = []
    for r in sorted(features["round"].unique())[skipped:]:
        # a completed round with no eligible candidates (a non-sprint
        # weekend for the sprint milestones) has nothing to predict or
        # score; an upcoming pre-quali target has no results yet either,
        # but rides along unscored instead of being skipped
        rows = target_rows(features, r, milestone)
        if rows.empty:
            continue
        rec = {"round": r, "event": str(rows["event"].iloc[0]),
               "dnf_any": int(((features["round"] == r) & (features["dnf"] == 1)).any())}
        records.append(rec)
        try:
            ranked, fitted = predict_round(model, rows)
        except ValueError:
            rec.update({"hit": np.nan, "top3": np.nan, "base": np.nan,
                        "picks": None, "actual": None, "baseline": None,
                        "pick_proba": np.nan, "actual_proba": np.nan})
            continue
        actual = actual_drivers(features, r, milestone)
        favourites = ranked.head(n_picks)
        picks = [str(d) for d in favourites["driver"]]
        top3 = [str(d) for d in ranked.head(3)["driver"]]
        base = baseline_picks(rows, milestone)
        # tied first retirements are one right answer, so the best chance
        # among them counts; the podium's three are three
        actual_proba = ranked.loc[ranked["driver"].isin(actual), "probability"].agg(
            "mean" if n_picks > 1 else "max")
        rec.update({
            "train_rounds": fitted.train_rounds,
            "hit": share_right(picks, actual),
            "top3": float(any(d in actual for d in top3)) if actual else np.nan,
            "base": share_right(base, actual),
            "picks": " / ".join(picks),
            "actual": " / ".join(sorted(actual)) if actual else None,
            "baseline": " / ".join(base),
            "pick_proba": float(favourites["probability"].mean()),
            "actual_proba": float(actual_proba) if actual else np.nan,
        })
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


def final_predictions(features, target, milestone="pole", history=None):
    """The target round's drivers scored by one milestone model, from the
    rounds before it and the earlier seasons in `history` (past_seasons).

    Returns a single entry holding the milestone name, the fitted model, the
    ranked prediction table (with probabilities), the picks (three for the
    podium), the naive baseline's, the share of the model's that was right
    ("hit"), and the actual milestone drivers when already known (milestones
    with pre_scored in TARGETS — pole, sprint pole and sprint winner — are all
    decided before the race, so they are scored even in pre mode; the other
    race milestones only in post mode; the champion only once the season is
    complete). When there is nothing to learn from or the round has no eligible
    candidates (e.g. a non-sprint weekend), the entry carries an "error"
    message instead.
    """
    spec = TARGETS[milestone]
    common.vprint(1, f"predicting the {spec['label'].lower()}...")
    rows = target_rows(features, target, milestone)
    if rows.empty:
        suffix = " (sprint weekends only)" if milestone.startswith("sprint_") else ""
        return {"name": milestone,
                "error": f"no {spec['label'].lower()} candidates for this round{suffix}"}
    try:
        table, fitted = predict_round(predictor(features, milestone, history), rows)
    except ValueError as exc:
        return {"name": milestone, "error": str(exc)}
    actual = sorted(actual_drivers(features, target, milestone))
    picks = [str(d) for d in table.head(pick_count(milestone))["driver"]]
    return {
        "name": milestone,
        "model": fitted,
        "features": spec["features"],
        "table": table,
        "top1": picks[0],
        "top3": [str(d) for d in table.head(3)["driver"]],
        "picks": picks,
        "baseline": baseline_picks(rows, milestone),
        "actual": actual,
        "hit": share_right(picks, actual) if actual else None,
        "train_rounds": fitted.train_rounds,
    }


def importance_frame(pred):
    """How much each input matters to the final model, as a DataFrame."""
    if "error" in pred:
        return pd.DataFrame(columns=["feature", "importance", "std"])
    return pred["model"].importance()


def importance_report(pred, width=24):
    if "error" in pred:
        return
    scores = importance_frame(pred)
    print(f"\nFeature importance ({TARGETS[pred['name']]['label']} model, permutation, "
          "increase in log loss when shuffled):")
    for row in scores.itertuples():
        spread = f" ±{row.std:.3f}" if common.VERBOSITY >= 2 else ""
        print(f"  {row.feature:<{width}} {row.importance:+.3f}{spread}")


def final_report(features, year, target, event_name, mode, milestone="pole", history=None):
    pred = final_predictions(features, target, milestone, history)
    spec = TARGETS[milestone]
    print(f"\n=== Prediction: {year} {event_name} (round {target}) — {spec['label']} ===")
    if mode == "pre" and spec.get("pre_scored"):
        print(f"pre-race mode: the {spec['label'].lower()} is already decided (it happens "
              "before the race), so the model's call is scored below")
    if mode == "prequali":
        print("pre-quali mode: the weekend's qualifying has not happened yet, so this model")
        if milestone == "champion":
            print("predicts from the standings and recent points — its call is")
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
                    "using fastf1")
    parser.add_argument("--season", type=int, default=None,
                        help="season year (default: current year, falls back to previous year)")
    parser.add_argument("--predict-round", type=int, default=None,
                        help="round number to predict (default: auto-select)")
    parser.add_argument("--next", action="store_true",
                        help="predict the next race weekend's milestones (the race milestones "
                             "require its qualifying to be done; the pole, sprint and "
                             "championship models also predict before it)")
    parser.add_argument("--min-train-rounds", type=int, default=0,
                        help="completed rounds this season before the first backtested one "
                             "(default: 0, the earlier seasons are enough to learn from; "
                             "the champion always starts after 5)")
    parser.add_argument("--milestone", choices=list(TARGETS), default="pole",
                        help="which milestone model to run: pole, winner, podium, "
                             "first_dnf, fastest_lap, sprint_pole, sprint_win or "
                             "champion — only this one model is trained and "
                             "backtested (default: pole)")
    parser.add_argument("--refresh", action="store_true",
                        help="re-download season data, ignoring the local cache")
    common.add_verbosity_args(parser)
    args = parser.parse_args()
    common.apply_verbosity(args)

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
    history = past_seasons(year)
    if args.milestone == "champion":
        features = add_championship_columns(
            features, year, int(schedule["RoundNumber"].max()),
            season_complete(year, schedule))
    print(f"\nMilestone: {spec['label'].lower()}")
    print(f"Dataset: {features['round'].nunique()} rounds, {len(features)} driver-round records")
    print(f"Features: {', '.join(spec['features'])}")

    backtest_report(backtest_records(features, args.min_train_rounds, args.milestone, history),
                    args.milestone)
    final_report(features, year, target, event_name, mode, args.milestone, history)


if __name__ == "__main__":
    main()
