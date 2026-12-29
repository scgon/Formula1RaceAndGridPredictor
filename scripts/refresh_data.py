"""Refresh the bundled season CSVs (data/*.csv) and team colors
(data/team_colors.csv).

The web app and all CLI pipelines reuse these files, so a fresh container
never re-downloads whole seasons (fastf1 hard-stops at 500 uncached API
calls/hour, which a cold full-season download would exceed). The scheduled
GitHub workflow (.github/workflows/refresh-data.yml) runs this script to
keep the bundled data current; it can also be run locally for one-off bulk
generation of past seasons, e.g.:

    python scripts/refresh_data.py --years 2018 2019 2020 --wait-on-limit

Explicit --years refresh the race and grid CSVs only, unless the year
already has an extras CSV (keeping it current); collecting extras for a
brand-new season happens through the default run (previous + current
season) or by running the extras pipeline directly once. The championship
pipeline needs no collection of its own — it reads the race CSVs.

Per season the race pipeline is collected before the grid pipeline (so the
grid pipeline's session loads are served from the fastf1 cache the race
pipeline just filled), and the extras pipeline runs last — it loads the most
sessions per round, so it is the likeliest to trip the rate limit (soft
stop: resume by re-running). Every required column comes from Jolpica;
practice pace comes from F1's live-timing archive (which has required an F1 TV
login since October 2026 and refuses CI runners) or else from TracingInsights.
Saved rounds without any are filled in from TracingInsights on every run, so
--years also backfills practice pace of past seasons; what neither source has
is reported as a warning and never fails the run. Rounds of the last
RECHECK_DAYS days are fetched again, to pick up post-race penalties. With
--wait-on-limit, hitting the rate limit makes collection sleep and retry
instead of skipping rounds, so bulk generation takes longer but completes
on its own. Exits non-zero when rounds are still missing (progress is
saved either way; simply run again later).
"""

import argparse
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))

import pandas as pd
import fastf1

import f1_common
import predict_extras
import predict_grid
import predict_race

CSV_NAMES = {"race": "season_{year}.csv", "grid": "quali_season_{year}.csv",
             "extras": "extras_season_{year}.csv"}
MODULES = {"race": predict_race, "grid": predict_grid, "extras": predict_extras}

# Stewards' decisions, reviews and appeals can change a result days after the
# race, so rounds this recent are fetched again although they are saved.
RECHECK_DAYS = 14


def required_columns(kind):
    """Columns a cached CSV of this kind must contain to be reusable — the
    same check collect_season applies (a schema change therefore forces a
    full regeneration of every bundled season)."""
    required = set(MODULES[kind].RAW_COLUMNS)
    if kind == "race":
        required.add("quali_delta")
    return required


def missing_rounds(kind, year, schedule):
    """Completed rounds of `year` that the pipeline's season CSV is missing
    or holds incompletely (a round fetched while the results provider was
    still lagging — e.g. race results published before the qualifying
    classification the grid column comes from — is re-fetched too: its
    pipeline exposes a stale_rounds predicate).
    A CSV with an outdated schema counts as missing everything: it would be
    discarded and re-downloaded by collect_season anyway."""
    path = f1_common.DATA_DIR / CSV_NAMES[kind].format(year=year)
    completed = {rn for rn, _ in f1_common.completed_rounds(schedule)}
    if not completed:
        return []
    have = set()
    frame = None
    if path.exists():
        frame = pd.read_csv(path, dtype={"driver_number": str})
        if "round" in frame.columns and required_columns(kind).issubset(frame.columns):
            have = set(frame["round"].unique())
        else:
            print(f"Season {year} {kind}: cached CSV has an outdated schema — regenerating")
            frame = None
    missing = sorted(completed - have)
    stale = getattr(MODULES[kind], "stale_rounds", None)
    if stale is not None and frame is not None and not frame.empty:
        missing += [rn for rn in stale(frame)
                    if rn in completed and rn not in missing]
    return missing


def recent_rounds(schedule):
    """Completed rounds whose race started within the last RECHECK_DAYS days."""
    since = f1_common.utc_now() - timedelta(days=RECHECK_DAYS)
    completed = {rn for rn, _ in f1_common.completed_rounds(schedule)}
    return [int(ev["RoundNumber"]) for _, ev in schedule.iterrows()
            if int(ev["RoundNumber"]) in completed
            and f1_common.session_utc(ev, "Race") >= since]


def rounds_without_practice(kind, year):
    """Collected rounds in which no driver has a practice pace value."""
    path = f1_common.DATA_DIR / CSV_NAMES[kind].format(year=year)
    if not path.exists():
        return []
    frame = pd.read_csv(path)
    if frame.empty or not {"round", "fp_best_delta"}.issubset(frame.columns):
        return []
    has_pace = frame.groupby("round")["fp_best_delta"].apply(lambda s: s.notna().any())
    return [int(rn) for rn in has_pace[~has_pace].index]


def fill_missing_practice(kind, year):
    """Add practice pace from TracingInsights to saved rounds that have none.
    Only the practice columns change, and no F1 API budget is used."""
    rounds = rounds_without_practice(kind, year)
    if not rounds:
        return
    path = f1_common.DATA_DIR / CSV_NAMES[kind].format(year=year)
    # round_trip: every other value must be written back exactly as it was
    data = pd.read_csv(path, dtype={"driver_number": str}, float_precision="round_trip")
    filled = []
    for rn in rounds:
        rows = MODULES[kind].merge_practice(data[data["round"] == rn].copy(), year, rn,
                                            mirror_only=True)
        if rows["fp_best_delta"].notna().any():
            data.loc[rows.index, rows.columns] = rows
            filled.append(rn)
    if filled:
        data.to_csv(path, index=False)
        print(f"Season {year} {kind}: added practice pace to round(s) "
              f"{', '.join(map(str, filled))}")


def warn_missing_practice(kind, year):
    """Report practice-pace gaps (as an annotation on GitHub Actions). Not a
    failure: the models handle the missing values, and some sessions were
    cancelled or too wet for any pace."""
    rounds = rounds_without_practice(kind, year)
    if rounds:
        prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else "WARNING: "
        print(f"{prefix}Season {year} {kind}: no practice pace for round(s) "
              f"{', '.join(map(str, rounds))}")


def refresh_team_colors(year, schedule):
    """Add `year`'s rows to data/team_colors.csv from the latest completed
    rounds' team colors (f1_common.season_team_colors). A season that is
    already bundled is left alone: its colors do not change, and the lookup
    costs API calls. To refresh one, delete its rows first.

    The web app renders from this bundle precisely so a fresh container
    never needs a live fastf1 session for colors. Best effort: a failed
    lookup (e.g. the API rate limit) only warns — the previously bundled
    rows stay in place and the next run retries."""
    path = f1_common.TEAM_COLORS_CSV
    if path.exists():
        try:
            if year in set(pd.read_csv(path)["year"]):
                print(f"Season {year} team colors: already bundled")
                return
        except (OSError, ValueError, KeyError):
            pass  # unreadable bundle: rebuilt below
    try:
        colors = f1_common.season_team_colors(year, schedule)
    except Exception as exc:
        print(f"Season {year} team colors: lookup failed ({exc}) — keeping the bundled rows")
        return
    if not colors:
        print(f"Season {year} team colors: not available — nothing to bundle")
        return
    others = []
    if path.exists():
        try:
            existing = pd.read_csv(path)
            others = [existing[existing["year"] != year][["year", "team", "color"]]]
        except (OSError, ValueError):
            others = []
    rows = pd.DataFrame({"year": [year] * len(colors),
                         "team": list(colors),
                         "color": list(colors.values())})
    pd.concat([*others, rows], ignore_index=True) \
      .sort_values(["year", "team"], ignore_index=True).to_csv(path, index=False)
    print(f"Season {year} team colors: bundled {len(colors)} teams")


def collect_year(year, wait_on_limit, collect_extras):
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    if not f1_common.completed_rounds(schedule):
        print(f"Season {year}: no completed rounds yet — nothing to collect")
        return True
    ok = True
    # race first (fills the fastf1 cache the others share), grid second
    # (adds sprint quali laps), extras last (adds the race classification's
    # lap counts and fastest-lap ranks). Extras are
    # only collected for the default years (previous + current season) and
    # for years that already have an extras CSV: a cold extras collection
    # costs ~25-30 API calls per round, too expensive to trigger as a
    # side effect of --years on seasons that were never bundled.
    kinds = ("race", "grid", "extras") if collect_extras else ("race", "grid")
    recent = recent_rounds(schedule)
    for kind in kinds:
        left = missing_rounds(kind, year, schedule)
        if not left and not recent:
            print(f"Season {year} {kind}: already complete")
            continue
        if left:
            print(f"Season {year} {kind}: {len(left)} round(s) to fetch")
        MODULES[kind].collect_season(year, schedule, rate_limit_wait=wait_on_limit,
                                     recheck_rounds=recent)
        left = missing_rounds(kind, year, schedule)
        if left:
            print(f"Season {year} {kind}: {len(left)} round(s) still missing — run again later")
            ok = False
        else:
            print(f"Season {year} {kind}: complete")
    for kind in kinds:
        fill_missing_practice(kind, year)
        warn_missing_practice(kind, year)
    refresh_team_colors(year, schedule)
    return ok


def main():
    parser = argparse.ArgumentParser(
        description="Refresh the bundled season CSVs (data/*.csv) for all pipelines.")
    parser.add_argument("--years", type=int, nargs="+", default=None,
                        help="seasons to collect (default: previous and current season)")
    parser.add_argument("--wait-on-limit", action="store_true",
                        help="sleep and retry when the F1 API rate limit is hit, "
                             "instead of skipping the remaining rounds")
    args = parser.parse_args()

    f1_common.setup()
    explicit_years = args.years is not None
    years = args.years or [datetime.now().year - 1, datetime.now().year]
    wait = f1_common.RATE_LIMIT_WAIT_SECS if args.wait_on_limit else None
    ok = True
    for year in sorted(set(years)):
        collect_extras = (not explicit_years
                          or (f1_common.DATA_DIR / f"extras_season_{year}.csv").exists())
        ok = collect_year(year, wait, collect_extras) and ok
    if not ok:
        print("\nSome rounds are still missing — progress is saved; run again later.")
        sys.exit(1)


if __name__ == "__main__":
    main()
