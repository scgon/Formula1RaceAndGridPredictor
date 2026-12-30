"""Streamlit glue for the F1 prediction web app.

No pipeline logic lives here — this module only wires the six pipelines
(predict_race / predict_grid / predict_championship / predict_extras /
predict_fantasy / predict_custom_race, all built on f1_common) into
Streamlit via the run helpers. The custom-race pipeline has its own page
(webapp/page_custom_race.py) and calls it directly; the "custom" kind here
only maps it to the race CSV it reads.

Execution is button-gated: changing a widget never starts the pipeline.
Pressing **Run prediction** executes the whole pipeline once and stores a
render bundle in st.session_state; every rerun afterwards just renders from
that bundle. **Reload season data** refreshes the data layer only (it can
download newly completed rounds, or a full re-download when the force
checkbox is set — the checkbox alone never triggers a download).

Because the data layer is not Streamlit-cached, collect/download progress is
streamed live into a log element: collect_season prints the round it is
currently fetching (round number + event name) before each download.
"""

import colorsys
import io
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse

import pandas as pd
import streamlit as st
from fastf1.exceptions import RateLimitExceededError

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "pipelines"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import f1_common
import predict_championship
import predict_custom_race
import predict_extras
import predict_fantasy
import predict_grid
import predict_race

f1_common.setup()

# The "custom" kind shares the race pipeline's CSV: the custom-race pipeline
# trains on the bundled race seasons (it never downloads a session of its own).
MODULES = {"race": predict_race, "grid": predict_grid, "extras": predict_extras,
           "championship": predict_championship, "fantasy": predict_fantasy,
           "custom": predict_race}

CURRENT_YEAR = datetime.now().year


class TargetUnavailable(Exception):
    """Raised when the CLI would SystemExit (e.g. qualifying not done yet)."""


# ---------------------------------------------------------------------------
# stdout capture
# ---------------------------------------------------------------------------

@contextmanager
def capture_stdout(log_element=None, refresh_secs=0.3):
    """Collect everything printed inside the block into a StringIO.

    If log_element is an st.empty placeholder, its content is refreshed live
    (throttled) while the block runs. Nested captures tee their text into
    their parent (or the real console), so progress printed by inner helpers
    of an outer capture still streams into the outer log element.
    """
    buffer = io.StringIO()
    parent = sys.stdout

    class _Writer(io.TextIOBase):
        def __init__(self):
            self._last = 0.0

        def write(self, text):
            buffer.write(text)
            if parent is not None:
                try:
                    if isinstance(parent, _Writer):
                        parent.write_raw(text)
                    else:
                        parent.write(text)
                except Exception:
                    pass
            self._update_element()
            return len(text)

        def write_raw(self, text):
            buffer.write(text)
            self._update_element()
            return len(text)

        def _update_element(self):
            if log_element is not None:
                now = time.time()
                if now - self._last >= refresh_secs:
                    self._last = now
                    try:
                        log_element.code(buffer.getvalue(), language=None)
                    except Exception:
                        pass

    sys.stdout = _Writer()
    try:
        yield buffer
    finally:
        sys.stdout = parent
        if log_element is not None:
            text = buffer.getvalue()
            try:
                if text:
                    log_element.code(text, language=None)
            except Exception:
                pass


# ---------------------------------------------------------------------------
# cached lookups (no elements, no downloads of session data)
# ---------------------------------------------------------------------------

# How long a fetched event schedule stays fresh, in seconds. fastf1 downloads
# the schedule from a static, community-maintained file (theOehrly/f1schedule)
# that is corrected after the fact once the real calendar firms up — a round's
# sprint sessions can appear there only weeks into the season. The hosted
# app's process lives for days (live code pulls do not restart it), so a
# schedule pinned for the process lifetime goes silently stale: the cloud app
# once kept rejecting a round as "not a sprint weekend" that the updated
# schedule clearly marked as one, while local runs — always a fresh process —
# saw the correction.
SCHEDULE_TTL = 12 * 3600
_schedule_cache = {}  # year -> [schedule, time.monotonic() of the fetch]


def get_schedule(year):
    """Season event schedule, re-fetched at most every SCHEDULE_TTL seconds.

    Deliberately not @st.cache_resource: that pins the frame for the whole
    process lifetime with no way to refresh (see SCHEDULE_TTL above). This
    module-level TTL cache instead re-downloads the (single, tiny) schedule
    file when the entry ages out — one API call, far below the rate limit —
    and serves the last good copy if that refresh fails (rate limit, network),
    retrying on the next rerun instead of erroring the page. It raises only
    when there is no copy to fall back on.
    """
    now = time.monotonic()
    cached = _schedule_cache.get(year)
    if cached is not None and now - cached[1] < SCHEDULE_TTL:
        return cached[0]
    import fastf1
    f1_common.setup()
    try:
        schedule = fastf1.get_event_schedule(year, include_testing=False)
    except Exception:
        if cached is None:
            raise
        return cached[0]
    _schedule_cache[year] = [schedule, now]
    return schedule


def _bundled_team_colors(year):
    """{team -> hex color} for `year` from the bundled data/team_colors.csv
    (the rows scripts/refresh_data.py writes via f1_common.season_team_colors).
    Serves a fresh container — including Streamlit Community Cloud, whose
    cold fastf1 cache plus the shared per-process API budget made the old
    live lookup fail and pin a colorless (all-gray) app — without a single
    API call. {} when the file or the year is not bundled."""
    try:
        frame = pd.read_csv(f1_common.TEAM_COLORS_CSV)
    except (OSError, ValueError):
        return {}
    rows = frame[frame["year"] == year]
    return {str(team): str(color) for team, color in zip(rows["team"], rows["color"])}


@st.cache_resource(show_spinner=False, ttl=3600)
def team_colors(year):
    """Team name -> hex color for the season's teams, then expanded with
    every historical name of each team (see TEAM_LINEAGES) so frames using
    either the CSV's or fastf1's naming find their color.

    The bundled data/team_colors.csv comes first: it renders without any
    fastf1 session download, so cold containers (Community Cloud) show
    colors even while the API rate limit is exhausted. Only years the
    bundle does not cover fall back to f1_common.season_team_colors, i.e.
    a live race-session download. The ttl keeps a failed fallback lookup
    from being cached for the rest of the app process's lifetime (the
    failure mode behind the cloud's gray tables/charts)."""
    colors = _bundled_team_colors(year)
    if not colors:
        try:
            colors = f1_common.season_team_colors(year, get_schedule(year))
        except Exception:
            colors = {}  # colors degrade to gray; never crash the render
    return expand_team_aliases(colors)


# The season CSVs carry historical constructor names (Alpine F1 Team, RB F1
# Team, Red Bull, Sauber, ...) while fastf1 results use the current name for
# the same team — and pre-race rows built from fastf1 sessions mix both
# within one season. Each set below is one team's naming lineage: whichever
# name a frame carries, the lookup resolves it to the name the season's
# fastf1 color map actually contains.
TEAM_LINEAGES = (
    {"Red Bull", "Red Bull Racing"},
    {"Renault", "Alpine", "Alpine F1 Team"},
    {"Sauber", "Alfa Romeo", "Alfa Romeo Racing", "Kick Sauber", "Audi"},
    {"Toro Rosso", "AlphaTauri", "RB", "RB F1 Team", "Racing Bulls"},
    {"Force India", "Racing Point", "Aston Martin"},
    {"Cadillac", "Cadillac F1 Team"},
)


def expand_team_aliases(colors):
    """Color map with every historical name of each mapped team added, so a
    frame using either naming scheme finds its team's color."""
    expanded = dict(colors)
    for lineage in TEAM_LINEAGES:
        known = [name for name in lineage if name in colors]
        if not known:
            continue
        for name in lineage:
            expanded.setdefault(name, colors[known[0]])
    return expanded


def completed_round_numbers(schedule):
    """Calendar-based completed rounds (race started >COMPLETION_BUFFER ago)."""
    return [rn for rn, _name in f1_common.completed_rounds(schedule)]


def bundled_years(kind=None):
    """Years whose season CSVs are bundled in the repo (race + grid CSVs
    present; for kind="extras" an extras CSV too — the extras data only
    covers seasons it was generated for, and its first collection also
    downloads race lap data). kind="championship" needs the race CSVs only
    (the championship pipeline reads those, deriving sprint points from
    them — no data format of its own); kind="custom" reads the race CSVs
    too — the custom-race pipeline designs a race from a bundled season.

    Selecting a bundled year never triggers a bulk season download — only
    rounds completed since the CSV snapshot (plus the upcoming round's
    sessions) are fetched, which keeps the app far below the F1 API's hard
    limit of 500 uncached calls per hour.
    """
    years = set()
    for path in f1_common.DATA_DIR.glob("season_*.csv"):
        try:
            year = int(path.stem.split("_")[1])
        except (IndexError, ValueError):
            continue
        if (kind in ("championship", "fantasy", "custom")
                or (f1_common.DATA_DIR / f"quali_season_{year}.csv").exists()):
            years.add(year)
    if kind == "extras":
        years = {y for y in years
                 if (f1_common.DATA_DIR / f"extras_season_{y}.csv").exists()}
    return sorted(years)


# ---------------------------------------------------------------------------
# data + pipeline execution (uncached — runs only on button press)
# ---------------------------------------------------------------------------

def load_season(kind, year, force_refresh=False, train_seasons="auto"):
    """Collect season data for one pipeline ("race" / "grid" / "extras" /
    "championship" — the championship kind shares the race pipeline's CSV),
    reusing the local CSV cache; falls back to the previous year if the
    requested season has no completed rounds yet, mirroring the CLI — except on
    the opening weekend, which the race and grid pipelines can predict from
    the previous season (unless train_seasons is "one"). Returns
    {year, data, schedule, log}; data is None when nothing is available."""
    mod = MODULES[kind]
    with capture_stdout() as log:
        used_year = year
        schedule = get_schedule(used_year)
        data = mod.collect_season(used_year, schedule, refresh=force_refresh)
        opener = (kind in ("race", "grid") and train_seasons != "one"
                  and data.empty and mod.opener_ready(used_year, schedule))
        if data.empty and not opener and used_year > 2018:
            used_year -= 1
            print(f"\nNo completed rounds in {year} yet, falling back to {used_year}")
            schedule = get_schedule(used_year)
            data = mod.collect_season(used_year, schedule, refresh=force_refresh)
    if data.empty and not opener:
        return {"year": used_year, "data": None, "schedule": schedule, "log": log.getvalue()}
    return {"year": used_year, "data": data, "schedule": schedule, "log": log.getvalue()}


def resolve_target(kind, selection, year, schedule, data, milestone=None, min_train=None):
    """Map a UI selection onto the pipeline's resolve_target.

    selection: None (auto), "next", or an integer round number.
    milestone: the selected extras milestone — the extras pipeline resolves
    an upcoming round differently per milestone (the pole model can run
    before qualifying, the race milestones cannot); race/grid ignore it.
    min_train: the selected first-backtest-round minimum — the championship
    pipeline gates a forecast round on completed rounds before it;
    race/grid/extras ignore it.
    Returns (round, mode, event_name, log); raises TargetUnavailable with the
    CLI message when the round cannot be predicted.
    """
    mod = MODULES[kind]
    args = SimpleNamespace(
        next=selection == "next",
        predict_round=selection if isinstance(selection, int) else None,
        milestone=milestone,
        min_train_rounds=min_train,
    )
    with capture_stdout() as log:
        try:
            target, mode, event_name = mod.resolve_target(args, year, schedule, data)
        except SystemExit as exc:
            raise TargetUnavailable(str(exc.code)) from None
    return target, mode, event_name, log.getvalue()


def prepare_features(kind, season, target, mode, event_name, milestone=None):
    """Season data + (in pre/prequali mode) the upcoming round, turned into
    features. Returns {"features", "mode", "log"} — mode is the possibly
    downgraded target mode: a race pre target whose qualifying results the
    provider has not ingested yet has no grid, so it downgrades to prequali
    and the direct model predicts alone. For the champion milestone (extras
    only) the championship standings columns are added on top."""
    mod = MODULES[kind]
    data = season["data"]
    with capture_stdout() as log:
        if kind == "race":
            data, mode = mod.add_upcoming_round(data, season["year"], target, mode, event_name)
        elif kind == "grid":
            data = mod.add_upcoming_round(data, season["year"], target, mode, event_name)
        elif mode == "prequali":
            # extras: pole model before the round's quali
            completed = sorted(data["round"].unique())
            fallback = data[data["round"] == completed[-1]]
            upcoming = mod.load_upcoming_round_prequali(season["year"], target, event_name, fallback)
            data = pd.concat([data[data["round"] != target], upcoming], ignore_index=True)
        elif mode == "pre":
            if kind == "fantasy":
                # checked loader downgrades to prequali when quali produced
                # no results yet (data-provider lag) — no grid to anchor to
                completed = sorted(data["round"].unique())
                fallback = data[data["round"] == completed[-1]]
                upcoming, mode = mod.load_upcoming_round_checked(
                    season["year"], target, event_name, fallback)
            else:  # extras builds the upcoming frame from quali results
                upcoming = mod.load_upcoming_round(season["year"], target, event_name)
            data = pd.concat([data[data["round"] != target], upcoming], ignore_index=True)
        features = (mod.build_features(data, year=season["year"]) if kind == "fantasy"
                    else mod.build_features(data))
        if kind == "extras" and milestone == "champion":
            year = season["year"]
            schedule = season["schedule"]
            features = mod.add_championship_columns(
                features, year, int(schedule["RoundNumber"].max()),
                mod.season_complete(year, schedule))
    return {"features": features, "mode": mode, "log": log.getvalue()}


def run_pipeline(kind, year, data_version, force_refresh, selection, min_train,
                 profile="fast", train_seasons="auto", from_start=False, retirement_odds=False):
    """Execute the full pipeline once with the given settings. train_seasons
    is the CLI's --train-seasons choice (see train_seasons_input). from_start
    (the first backtest round left on Auto) lets the backtest's first rounds,
    which this season alone cannot train, learn from the previous season.
    retirement_odds is the CLI's --retirement-odds, for the race only.

    Returns a render bundle for the page (stored in st.session_state by the
    caller), or {"error": message} when the run failed. Download progress is
    streamed live into a log element while data is collected.
    """
    mod = MODULES[kind]
    label = "race" if kind == "race" else "qualifying"
    main_mode = "gain" if kind == "race" else "anchor"
    tune_note = " (tuning hyperparameters per model)" if profile == "optimized" else ""
    log_box = st.empty()
    try:
        # one capture spans the whole run: download progress, then the
        # per-model training lines the pipelines print during the backtest
        # and final-model phases, all streamed live into the log element.
        with capture_stdout(log_box, refresh_secs=0.3):
            season = load_season(kind, year, force_refresh, train_seasons)
            if season["data"] is None:
                return {"error": f"No {label} data available for this or the previous season."}
            used_year = season["year"]
            target, mode, event_name, resolve_log = resolve_target(
                kind, selection, used_year, season["schedule"], season["data"],
                min_train=min_train)
            prep = prepare_features(kind, season, target, mode, event_name)
            features = prep["features"]
            if retirement_odds:
                features = mod.add_retirement_odds(features, used_year)
            # a race pre target whose qualifying results the provider has
            # not ingested yet downgrades to prequali: no grid to anchor
            # the gain model to, so only the direct model runs
            downgraded = kind == "race" and mode == "pre" and prep["mode"] == "prequali"
            mode = prep["mode"]
            # pre-quali race prediction: no grid yet, so the gain model has
            # nothing to anchor to and only the direct model runs
            direct_only = kind == "race" and mode == "prequali"
            previous = mod.previous_season(used_year, target, train_seasons)
            if previous is None and features["round"].min() >= target:
                return {"error": f"Round {target} has no earlier round this season to learn from. "
                                 "Set **Training seasons** to both seasons to predict it."
                        if used_year - 1 in bundled_years(kind) else
                        f"Round {target} cannot be predicted: there is no earlier data to learn from."}
            opener = mod.previous_season(used_year, 1, "both") if from_start else None
            with st.spinner(f"Running rolling backtest (one model pair per round){tune_note}..."):
                records = mod.backtest_records(features, min_train, profile, previous=previous,
                                               opener=opener)
            with st.spinner("Training final models and computing permutation importance..."):
                if direct_only:
                    pred = mod.final_predictions(features, target, profile, models="direct",
                                                 previous=previous)
                    imp_main = None
                else:
                    pred = mod.final_predictions(features, target, profile, previous=previous)
                    imp_main = mod.importance_frame(pred, main_mode)
                imp_direct = mod.importance_frame(pred, "direct")
        grid_note = None
        if downgraded:
            grid_note = (
                "Qualifying has finished, but the results provider has no classification "
                "for it yet — there is no grid to anchor the gain model to, so the direct "
                "model predicts the finish order from practice, sprint and season-form "
                "features, exactly like a pre-qualifying run. The backtest below still "
                "scores both models on completed rounds. Run the prediction again later "
                "for the grid-anchored forecast.")
        return {
            "settings": (year, data_version, force_refresh, selection, min_train, profile,
                         train_seasons, from_start, retirement_odds),
            "requested_year": year,
            "year": used_year,
            "both_seasons": previous is not None,
            "retirement_odds": retirement_odds,
            "entrants_assumed": bool(target == 1 and entrants_assumed(features)),
            "target": target,
            "mode": mode,
            "grid_note": grid_note,
            "event": event_name,
            "resolve_log": resolve_log,
            "season_log": season["log"],
            "prep_log": prep["log"],
            "features": features,
            "records": records,
            "main": pred["direct"] if direct_only else pred[main_mode],
            "blend": pred.get("blend"),
            "train_rounds": int(pred["train"]["round"].nunique()),
            "imp_main": imp_main,
            "imp_direct": imp_direct,
            "tuned_params": ({"direct": pred["direct_params"]} if direct_only
                             else ({main_mode: pred[f"{main_mode}_params"],
                                    "direct": pred["direct_params"]}
                                   if profile == "optimized" else None)),
        }
    except TargetUnavailable as exc:
        return {"error": str(exc)}
    except RateLimitExceededError:
        return {"error": "The F1 data API rate limit was hit (500 calls per hour) — "
                         "this clears within the hour. Rounds fetched so far are saved; "
                         "press Run prediction again later. On the hosted app the limit is "
                         "shared with other visitors — running the project locally "
                         "(`python -m streamlit run app.py`) avoids it."}
    except Exception as exc:  # download failures etc.
        return {"error": f"Pipeline failed: {type(exc).__name__}: {exc}"}
    finally:
        log_box.empty()


def run_extras_pipeline(year, data_version, force_refresh, selection, min_train,
                        profile="fast", milestone="pole", from_start=False):
    """Execute the extras pipeline for ONE selected milestone model
    (the `milestone` key of predict_extras.TARGETS: pole, winner, podium,
    first_dnf, fastest_lap, sprint_pole, sprint_win or champion) with the
    given settings.

    Returns a render bundle for the extras page (stored in
    st.session_state by the caller), or {"error": message} when the run
    failed. Download progress and the per-model training lines stream live
    into a log element, like run_pipeline. from_start as for run_pipeline.
    """
    log_box = st.empty()
    tune_note = " (tuning hyperparameters per model)" if profile == "optimized" else ""
    try:
        with capture_stdout(log_box, refresh_secs=0.3):
            season = load_season("extras", year, force_refresh)
            if season["data"] is None:
                return {"error": "No milestone data available for this or the previous season."}
            used_year = season["year"]
            target, mode, event_name, resolve_log = resolve_target(
                "extras", selection, used_year, season["schedule"], season["data"],
                milestone)
            prep = prepare_features("extras", season, target, mode, event_name,
                                    milestone)
            features = prep["features"]
            # the champion model trains cross-season: its pool is every
            # bundled race season before this one (read from disk, no
            # downloads) — the extras CSVs alone only cover recent seasons
            history = (predict_extras.champion_history(used_year)
                       if milestone == "champion" else None)
            with st.spinner(f"Running rolling backtest (one {milestone.replace('_', ' ')} "
                            f"model per round){tune_note}..."):
                opener = (predict_extras.previous_season(used_year)
                          if from_start and milestone != "champion" else None)
                records = predict_extras.backtest_records(features, min_train, profile,
                                                          milestone, history, opener)
            with st.spinner("Training final model and computing permutation importance..."):
                pred = predict_extras.final_predictions(features, target, profile, milestone,
                                                       history)
                imp = predict_extras.importance_frame(pred)
        return {
            "settings": (year, data_version, force_refresh, selection, min_train, profile,
                         milestone, from_start),
            "requested_year": year,
            "year": used_year,
            "target": target,
            "mode": mode,
            "event": event_name,
            "resolve_log": resolve_log,
            "season_log": season["log"],
            "prep_log": prep["log"],
            "features": features,
            "records": records,
            "milestone": milestone,
            "pred": pred,
            "imp": imp,
            "train_rounds": pred.get("train_rounds", 0),
            "tuned_params": ({milestone: pred["params"]}
                             if profile == "optimized" and "error" not in pred else None),
        }
    except TargetUnavailable as exc:
        return {"error": str(exc)}
    except RateLimitExceededError:
        return {"error": "The F1 data API rate limit was hit (500 calls per hour) — "
                         "this clears within the hour. Rounds fetched so far are saved; "
                         "press Run prediction again later. On the hosted app the limit is "
                         "shared with other visitors — running the project locally "
                         "(`python -m streamlit run app.py`) avoids it."}
    except Exception as exc:  # download failures etc.
        return {"error": f"Pipeline failed: {type(exc).__name__}: {exc}"}
    finally:
        log_box.empty()


def run_championship_pipeline(year, data_version, force_refresh, selection, min_train,
                              profile="fast", championship="drivers",
                              first_season=None):
    """Execute the championship pipeline once with the given settings: load
    the target season's data, build cross-season snapshots, run the
    leave-one-season-out backtest and project the final standings as of the
    selected snapshot round for the selected championship (drivers /
    constructors — only that one trains and forecasts). first_season scopes
    the backtest to that season and later (None = auto: every complete
    bundled season with training data — see first_backtest_season_control).

    Returns a render bundle for the championship page (stored in
    st.session_state by the caller), or {"error": message} when the run
    failed. Download progress and the per-model training lines stream live
    into a log element, like run_pipeline. The pred entry mirrors the
    extras pipeline's: it carries an "error" message instead of the models
    when they cannot train (e.g. the earliest bundled season selected as
    target — nothing before it to train on).
    """
    log_box = st.empty()
    tune_note = " (tuning hyperparameters per model)" if profile == "optimized" else ""
    try:
        with capture_stdout(log_box, refresh_secs=0.3):
            season = load_season("championship", year, force_refresh)
            if season["data"] is None:
                return {"error": "No championship data available for this or the previous season."}
            used_year = season["year"]
            target, mode, event_name, resolve_log = resolve_target(
                "championship", selection, used_year, season["schedule"],
                season["data"], min_train=min_train)
            with st.spinner("Building championship snapshots (all bundled seasons)..."):
                with capture_stdout() as train_log:
                    features = predict_championship.load_feature_seasons(
                        used_year, season["data"], season["schedule"], get_schedule,
                        championship)
            with st.spinner(f"Running rolling backtest (one forecast per season round){tune_note}..."):
                records = predict_championship.backtest_records(
                    features, min_train, profile, "both", championship,
                    first_season)
            with st.spinner("Training final models and computing permutation importance..."):
                pred = predict_championship.final_predictions(
                    features, used_year, target, profile, "both", championship)
                imp_main = predict_championship.importance_frame(pred, "remaining")
                imp_direct = predict_championship.importance_frame(pred, "direct")
        return {
            "settings": (year, data_version, force_refresh, selection, min_train, profile,
                        championship, first_season),
            "requested_year": year,
            "year": used_year,
            "target": target,
            "mode": mode,
            "event": event_name,
            "rounds_total": int(season["schedule"]["RoundNumber"].max()),
            "resolve_log": resolve_log,
            "season_log": season["log"],
            "train_log": train_log.getvalue(),
            "features": features,
            "records": records,
            "championship": championship,
            "first_season": first_season,
            "pred": pred,
            "train_seasons": pred.get("train_seasons", 0),
            "imp_main": imp_main,
            "imp_direct": imp_direct,
            "tuned_params": ({"remaining": pred["remaining_params"],
                              "direct": pred["direct_params"]}
                             if profile == "optimized" and "error" not in pred else None),
        }
    except TargetUnavailable as exc:
        return {"error": str(exc)}
    except RateLimitExceededError:
        return {"error": "The F1 data API rate limit was hit (500 calls per hour) — "
                         "this clears within the hour. Rounds fetched so far are saved; "
                         "press Run prediction again later. On the hosted app the limit is "
                         "shared with other visitors — running the project locally "
                         "(`python -m streamlit run app.py`) avoids it."}
    except Exception as exc:  # download failures etc.
        return {"error": f"Pipeline failed: {type(exc).__name__}: {exc}"}
    finally:
        log_box.empty()


def run_fantasy_pipeline(year, data_version, force_refresh, selection, min_train,
                         profile="fast", budget=100.0, models="both"):
    """Execute the fantasy team optimizer pipeline with the given settings.

    Returns a render bundle for page_fantasy (stored in st.session_state by
    the caller), or {"error": message} when the run failed. Download progress
    and training output stream live into a log element.
    """
    mod = MODULES["fantasy"]
    log_box = st.empty()
    tune_note = " (tuning hyperparameters per model)" if profile == "optimized" else ""
    try:
        with capture_stdout(log_box, refresh_secs=0.3):
            season = load_season("fantasy", year, force_refresh)
            if season["data"] is None:
                return {"error": "No fantasy data available for this or the previous season."}
            used_year = season["year"]
            target, mode, event_name, resolve_log = resolve_target(
                "fantasy", selection, used_year, season["schedule"], season["data"],
                min_train=min_train)
            prep = prepare_features("fantasy", season, target, mode, event_name)
            features = prep["features"]
            mode = prep["mode"]

            with st.spinner(f"Running rolling fantasy backtest{tune_note}..."):
                records = mod.backtest_records(features, min_train, profile, models,
                                               budget=budget, year=used_year)
            with st.spinner("Training models and optimizing team under budget..."):
                pred = mod.final_predictions(features, target, profile, models,
                                             budget=budget, year=used_year)
                imp_delta = (mod.importance_frame(pred, "delta")
                             if pred.get("delta_model") is not None else None)
                imp_direct = (mod.importance_frame(pred, "direct")
                              if pred.get("direct_model") is not None else None)

        return {
            "settings": (year, data_version, force_refresh, selection, min_train, profile, budget, models),
            "requested_year": year,
            "year": used_year,
            "target": target,
            "mode": mode,
            "event": event_name,
            "budget": budget,
            "models": models,
            "resolve_log": resolve_log,
            "season_log": season["log"],
            "prep_log": prep["log"],
            "features": features,
            "records": records,
            "pred": pred,
            "optimal": pred["team_optimal"],
            "alternatives": pred["alternatives"],
            "archetypes": pred["archetypes"],
            "blend_team": pred.get("blend_team"),
            "actual_dream": pred["actual_dream"],
            "d_board": pred["d_board"],
            "c_board": pred["c_board"],
            "train_rounds": pred.get("train_rounds", 0),
            "imp_delta": imp_delta,
            "imp_direct": imp_direct,
            "tuned_params": ({"delta": pred["delta_params"], "direct": pred["direct_params"]}
                             if profile == "optimized" else None),
        }
    except TargetUnavailable as exc:
        return {"error": str(exc)}
    except RateLimitExceededError:
        return {"error": "The F1 data API rate limit was hit (500 calls per hour) — "
                         "this clears within the hour. Rounds fetched so far are saved; "
                         "press Run prediction again later. On the hosted app the limit is "
                         "shared with other visitors — running the project locally "
                         "(`python -m streamlit run app.py`) avoids it."}
    except Exception as exc:
        return {"error": f"Pipeline failed: {type(exc).__name__}: {exc}"}
    finally:
        log_box.empty()


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------


def season_inputs(kind):
    """Sidebar season + data controls. Returns (year, force_refresh, reload_pressed).

    Only seasons with bundled CSVs are selectable, so public visitors can't
    trigger a full-season download (~450 API calls) by browsing years — the
    scheduled data-refresh workflow keeps the bundle current. The year after
    the latest bundled one is offered as a preview: once its first round
    completes it behaves like any bundled season; before that the app falls
    back to the previous season's data (the same fallback the CLI uses).
    Nothing here executes the pipeline: the force checkbox only takes effect
    on the next Reload/Run press, and Reload refreshes the data layer only.

    The custom-race kind is the exception: it designs a race from a bundled
    season, so it offers the bundled seasons only — a season with no bundled
    rounds has no race to design.
    """
    available = bundled_years(kind)
    if available and kind == "custom":
        options = sorted(available)
        default = CURRENT_YEAR if CURRENT_YEAR in options else max(options)
        help_text = ("Seasons with bundled historical data, kept current by a scheduled "
                     "job. The custom race is designed from a bundled season — the "
                     "rounds it actually visited are the circuits you can pick.")
    elif available:
        options = sorted(set(available) | {max(available) + 1})
        default = CURRENT_YEAR if CURRENT_YEAR in options else max(options)
        help_text = ("Seasons with bundled historical data, kept current by a scheduled "
                     "job. The year after the last bundled season becomes fully usable "
                     "as its rounds complete; until then the app falls back to the "
                     "previous season.")
    else:
        options = [CURRENT_YEAR]
        default = CURRENT_YEAR
        help_text = "First use of a season downloads its full history (~several minutes)."
    year = st.selectbox(
        "Season", options, index=options.index(default), key=f"{kind}_season",
        help=help_text,
    )
    force_refresh = st.checkbox(
        "Force full re-download (`--refresh`)",
        help="Ignore the local CSV cache and re-fetch every session. Applied on the next "
             "Reload season data or Run prediction press — checking this alone downloads nothing.",
        key=f"{kind}_refresh",
    )
    reload_pressed = st.button(
        "Reload season data", key=f"{kind}_reload",
        help="Re-check fastf1 for newly completed rounds (only new rounds are downloaded, "
             "everything when the force checkbox is set). Press Run prediction afterwards "
             "to refresh the results.")
    return int(year), force_refresh, reload_pressed


def target_selectbox(kind, schedule, completed_rounds, milestone=None):
    """Round selector. Returns None (auto), "next", or a round number.

    For the sprint milestones only sprint weekends are listed (the sprint
    models have nothing to predict anywhere else), and "Next on the
    calendar" is offered only while the next upcoming round is one of
    them."""
    label = {"race": "Target race", "grid": "Target qualifying",
             "extras": "Target weekend", "fantasy": "Target weekend"}[kind]
    rounds_schedule = schedule
    show_next = True
    help_text = ("Auto follows the same logic as the CLI: predict the next "
                 "event if it can be predicted, otherwise review the last completed round.")
    if kind == "extras" and (milestone or "").startswith("sprint_"):
        rounds_schedule = schedule[schedule.apply(predict_extras.is_sprint_weekend, axis=1)]
        help_text += (" Sprint milestones exist on sprint weekends only, so just those "
                      "are listed.")
        now = f1_common.utc_now()
        upcoming = [row for _, row in schedule.iterrows()
                    if (f1_common.session_utc(row, "Race") or now) > now]
        show_next = bool(upcoming) and predict_extras.is_sprint_weekend(upcoming[0])
    options = {"Auto (recommended)": None}
    if show_next:
        options["Next on the calendar"] = "next"
    for _, row in rounds_schedule.iterrows():
        rn = int(row["RoundNumber"])
        state = "completed" if rn in completed_rounds else "upcoming"
        options[f"Round {rn} — {row['EventName']} ({state})"] = rn
    choice = st.selectbox(label, list(options), key=f"{kind}_target",
                          help=help_text)
    return options[choice]


def snapshot_round_selectbox(kind, schedule, completed_rounds):
    """Round selector for the championship page: the round the standings are
    projected AS OF. Unlike the round pipelines there are no pre/post modes —
    an un-run round carries no information, so only completed rounds are
    offered. Returns None (auto = the season's last completed round) or a
    round number."""
    options = {"Auto (latest completed round)": None}
    for _, row in schedule.iterrows():
        rn = int(row["RoundNumber"])
        if rn in completed_rounds:
            options[f"As of round {rn} — {row['EventName']}"] = rn
    choice = st.selectbox(
        "Forecast as of", list(options), key=f"{kind}_snapshot",
        help="The final standings are projected from the championship state at the end of "
             "this round — only completed rounds carry information. Auto picks the "
             "season's last completed round; for a completed season an earlier round "
             "gives a genuine retro-forecast to compare against the actual final table.")
    return options[choice]


def entrants_assumed(features):
    """Whether the upcoming round's entrants had to be copied from the last
    race, because no entry list was published yet."""
    return "entrants_assumed" in features and bool((features["entrants_assumed"] == True).any())  # noqa: E712


def train_seasons_input(kind):
    """Sidebar selectbox for the training seasons (the CLI --train-seasons
    flag): "auto", "both" or "one"."""
    until = MODULES[kind].PREVIOUS_SEASON_UNTIL
    auto = ("both seasons" if until is None else f"both seasons up to round {until}, then one")
    options = {f"Auto ({auto})": "auto", "Both seasons": "both", "This season only": "one"}
    choice = st.selectbox(
        "Training seasons", list(options), key=f"{kind}_train_seasons",
        help="Both seasons: the models also learn from the whole season before, which is what "
             "makes round 1 predictable. This season only: just the rounds before the "
             "predicted one. In backtests the previous season made qualifying predictions "
             "clearly better and race predictions only slightly.")
    return options[choice]


def retirement_odds_input(kind):
    """Sidebar toggle for the race page (the CLI --retirement-odds flag)."""
    return st.toggle(
        "Retirement odds", value=MODULES[kind].RETIREMENT_ODDS, key=f"{kind}_retirement_odds",
        help="On: the models learn from the drivers who reached the flag, and the order is each "
             "driver's average finish over simulated races in which cars retire. It also gives "
             "every driver a win and podium chance. On by default because it predicted the order "
             "better in backtests: 3.17 places off on average against 3.27, over the 93 races "
             "of 2023 to 2026.")


def train_seasons_caption(result):
    """What the models of this run learned from."""
    year = result["year"]
    # int(): an Auto target is a numpy integer, and a list times a numpy bool fails
    seasons = ([str(year - 1)] * int(result["both_seasons"])
               + [str(year)] * int(result["target"] > 1))  # nothing before round 1
    st.caption(f"Trained on {result['train_rounds']} round{'s' * (result['train_rounds'] != 1)} "
               f"from {' and '.join(seasons)}."
               + (" The entry list is not published yet, so the drivers and teams shown are "
                  f"those of the last {year - 1} race." if result["entrants_assumed"] else ""))


#: The First backtest round selectbox's default.
AUTO_FIRST_BACKTEST = "Auto (recommended)"


def first_backtest_control(kind, completed, from_round_one=False):
    """Sidebar selectbox picking the first round the backtest predicts.

    "Auto (recommended)" — the default — applies the pipeline default
    (MIN_TRAIN_ROUNDS completed rounds of training data before the first
    predicted round); on the race, qualifying and milestone pages it also
    predicts the rounds before that, which then learn from the previous
    season too where it is bundled (see first_backtest_auto). An explicit round starts the backtest there, with all
    completed rounds before it training the first model. The earliest
    explicit round differs per pipeline: the race backtest can predict
    round 2 (trained on round 1 only), while the qualifying anchor model
    needs each driver's previous quali result — which round-1 entrants
    don't have — so qualifying backtests start at round 3. With the previous
    season in the training set (from_round_one) neither limit applies. The championship
    page reuses the same semantics (rounds completed before the first
    leave-one-season-out forecast; its separate *Forecast as of* selectbox
    picks the projection snapshot). Returns the equivalent
    `min_train_rounds` for the pipeline.
    """
    skip = 0 if from_round_one else 2 if kind == "grid" else 1
    explicit = completed[skip:]
    options = {AUTO_FIRST_BACKTEST: None}
    for rn in explicit:
        options[f"Round {rn}"] = rn
    if kind in ("race", "grid", "extras"):
        help_text = (f"Auto starts at round 1. The rounds with fewer than "
                     f"{f1_common.MIN_TRAIN_ROUNDS} completed rounds before them also learn "
                     "from the previous season, when it is bundled. An explicit round "
                     "starts the backtest there; all rounds before it train the first model.")
    else:
        help_text = (f"Auto starts at the first round with the pipeline default of "
                     f"{f1_common.MIN_TRAIN_ROUNDS} completed rounds before it. An explicit "
                     "round starts the backtest there; all rounds before it train the "
                     "first model.")
    if kind == "grid" and not from_round_one:
        help_text += (" Round 2 cannot be predicted: the anchor model needs each "
                      "driver's previous qualifying result.")
    choice = st.selectbox("First backtest round", list(options),
                          key=f"{kind}_first_backtest", help=help_text)
    selected = options[choice]
    if selected is None:
        return f1_common.MIN_TRAIN_ROUNDS
    return sum(1 for r in completed if r < selected)


def first_backtest_auto(kind):
    """Whether the First backtest round selectbox (first_backtest_control) is
    on Auto: then the race, qualifying and milestone backtests also predict
    the season's first rounds, with the previous season added to their
    training set where it is bundled."""
    return st.session_state.get(f"{kind}_first_backtest", AUTO_FIRST_BACKTEST) == AUTO_FIRST_BACKTEST


def first_backtest_season_control(kind, complete_seasons):
    """Sidebar selectbox picking the earliest season the championship backtest
    forecasts. "Auto (recommended)" — the default — forecasts every complete
    bundled season that has at least one earlier complete season to train on
    (the earliest bundled season is never forecast: nothing exists to train
    its forecasts on, whatever this picks). An explicit season scopes the
    leave-one-season-out backtest to that season and later — fewer seasons
    means a faster backtest weighted towards the recent eras. The final
    forecast is unaffected: it always trains on every complete earlier
    season. Returns None (auto) or the year."""
    options = {"Auto (recommended)": None}
    for year in complete_seasons:
        options[str(year)] = year
    choice = st.selectbox(
        "First backtest season", list(options), key=f"{kind}_first_season",
        help="Auto backtests every complete bundled season that has at least one "
             "earlier complete season to train on. An explicit season backtests that "
             "season and later only — a smaller backtest runs faster and weights the "
             "metrics towards recent eras. This scopes the evaluation only: the final "
             "forecast always trains on every complete earlier season.")
    return options[choice]


def on_community_cloud():
    """Whether the app is served by Streamlit Community Cloud — every
    Community Cloud app lives at a *.streamlit.app URL, so the request URL
    identifies the deployment (st.context.url since Streamlit 1.45, well
    under the >=1.55 requirements pin). Locally, under AppTest (where the
    URL is None) and on any other host this is False, so fail-open: the
    optimized model profile stays selectable everywhere except the cloud.
    """
    try:
        host = urlparse(st.context.url or "").hostname or ""
        return host.endswith(".streamlit.app")
    except Exception:
        return False


def model_profile_input(kind):
    """Sidebar selectbox for the model profile (the CLI --model flag).

    "Fast" keeps the project's fixed hyperparameters; "Optimized" runs a
    small hyperparameter search per trained model (minimizing
    cross-validated MAE over the training rounds) — usually a better MAE,
    but the backtest takes noticeably longer. The optimized profile is
    offered only off Streamlit Community Cloud: its multi-minute searches
    would stall the shared cloud container, so it is hidden there (and
    still available via the CLI or a local streamlit run).
    """
    options = ("Fast", "Optimized")
    if on_community_cloud():
        options = ("Fast",)
    choice = st.selectbox(
        "Model profile", options, key=f"{kind}_model_profile",
        help="Fast: fixed hyperparameters, quickest run. Optimized: every model tunes its "
             "hyperparameters by minimizing cross-validated MAE on the rounds it trains on — "
             "better predictions on average, but the run takes longer.")
    if len(options) == 1:
        st.caption("The slower *Optimized* profile is disabled on this hosted app — its "
                   "per-model hyperparameter searches would hog the shared container for "
                   "minutes per run. Run the app locally to use it.")
    return "optimized" if choice == "Optimized" else "fast"


def tuned_params_expander(result, labels):
    """Expander listing the hyperparameters the optimized profile picked for
    the final models (rendered only for optimized runs)."""
    params = result.get("tuned_params")
    if not params:
        return
    with st.expander("Tuned hyperparameters (this run)"):
        st.caption("Chosen per model by minimizing cross-validated MAE over the training "
                   "rounds; the fast profile's fixed values were always a candidate, so the "
                   "search never scores worse than Fast on that validation.")
        untuned = "fast defaults (no clearly better combination found)"
        for key, label in labels.items():
            picked = f1_common.format_params(params.get(key)) or untuned
            st.markdown(f"**{label} model**: {picked}")


def log_expander(title, text):
    with st.expander(title):
        st.code(text.strip() or "(no output)", language=None)


def degenerate_training_note(order_desc):
    """Caption flagging a final prediction whose models trained on a single
    round: with the project's model settings, one round of rows is too few
    for a single tree split, so the prediction basically reproduces
    `order_desc` (the baseline)."""
    st.caption(
        f":material/info: This round's models were trained on a single round of data — "
        f"too few rows for the model to make a single tree split, so the predictions "
        f"below basically reproduce {order_desc}.")


def early_rounds_note(records, year, both_seasons=False):
    """Caption naming the backtest rounds that learned from the previous
    season too although the page's own model did not (the season's first
    rounds, see first_backtest_auto); None when there are none."""
    if both_seasons:
        return None
    early = [int(rec["round"]) for rec in records if rec.get("with_previous")]
    if not early:
        return None
    many = len(early) > 1
    return (f"{'Rounds' if many else 'Round'} {', '.join(map(str, early))} also learned from "
            f"{year - 1}: this season had too few rounds before {'them' if many else 'it'} "
            "to learn from alone.")


def degenerate_backtest_note(bt, train_cols, order_desc):
    """Same caveat as degenerate_training_note, for backtest results: flags
    every round whose models trained on fewer than two rounds."""
    flagged = sorted(int(r) for r in bt.loc[(bt[train_cols] < 2).any(axis=1), "round"])
    if not flagged:
        return
    rounds_txt = ", ".join(f"round {r}" for r in flagged)
    were = "was" if len(flagged) == 1 else "were"
    st.caption(
        f":material/info: {rounds_txt} {were} predicted by models trained on a single round "
        f"of data — too few rows for the model to make a single tree split, so those "
        f"predictions basically reproduce {order_desc}.")


def page_link(path, label, icon):
    """st.page_link that degrades to a caption when the page is executed
    standalone (no st.navigation context, e.g. AppTest.from_file)."""
    try:
        st.page_link(path, label=label, icon=icon)
    except Exception:
        st.caption(f"**{label}** — open via the sidebar navigation")


# ---------------------------------------------------------------------------
# colors
# ---------------------------------------------------------------------------

# Streamlit's default theme backgrounds (the app ships no config.toml, so
# these are what light and dark mode actually render on).
LIGHT_BACKGROUND = (255, 255, 255)
DARK_BACKGROUND = (14, 17, 23)
CONTRAST_TARGET = 4.5  # WCAG AA contrast for normal-size text


def theme_is_dark():
    """Whether the app currently renders in dark mode. Streamlit reruns the
    script when the user switches themes, so tables and charts pick up
    re-adjusted colors on the switch. Falls back to light mode outside a
    script run (bare imports, non-Streamlit contexts)."""
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


def _parse_hex(hex_color):
    """'#RRGGBB' -> (r, g, b), or None when it is not a valid hex color."""
    try:
        return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    except (TypeError, ValueError, IndexError):
        return None


def _relative_luminance(rgb):
    def channel(value):
        value /= 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(rgb_a, rgb_b):
    """WCAG contrast ratio between two colors (1..21)."""
    lum_a, lum_b = _relative_luminance(rgb_a), _relative_luminance(rgb_b)
    low, high = min(lum_a, lum_b), max(lum_a, lum_b)
    return (high + 0.05) / (low + 0.05)


def _fit_lightness(rgb, background, dark, target=CONTRAST_TARGET):
    """Same hue and saturation, lightness shifted just far enough toward
    white (dark mode) or black (light mode) to reach the target contrast."""
    hue, light, sat = colorsys.rgb_to_hls(*(v / 255 for v in rgb))

    def at(lightness):
        return tuple(round(c * 255) for c in colorsys.hls_to_rgb(hue, lightness, sat))

    # the original color failed, the extreme (white on dark / black on
    # light) always passes — bisect for the closest passing lightness
    if dark:
        low, high = light, 1.0
    else:
        low, high = 0.0, light
    for _ in range(24):
        mid = (low + high) / 2
        if _contrast(at(mid), background) >= target:
            if dark:
                high = mid
            else:
                low = mid
        elif dark:
            low = mid
        else:
            high = mid
    best = high if dark else low
    rgb_out = at(best)
    for _ in range(8):  # 8-bit rounding can land a hair under the target
        if _contrast(rgb_out, background) >= target:
            break
        best = min(1.0, best + 0.02) if dark else max(0.0, best - 0.02)
        rgb_out = at(best)
    return rgb_out


def readable_color(hex_color, fallback="#999999", dark=None):
    """Team color adjusted to stay readable as text in the active theme.

    Colors that already contrast well pass through unchanged; the rest keep
    their hue and saturation but are darkened (light mode) or brightened
    (dark mode) until they reach WCAG-AA contrast against the theme
    background — so every team color reads clearly in both modes.
    """
    rgb = _parse_hex(hex_color) or _parse_hex(fallback)
    if dark is None:
        dark = theme_is_dark()
    background = DARK_BACKGROUND if dark else LIGHT_BACKGROUND
    if _contrast(rgb, background) < CONTRAST_TARGET:
        rgb = _fit_lightness(rgb, background, dark)
    return "#{:02x}{:02x}{:02x}".format(*rgb)


PODIUM_STYLES = {
    1: "background-color: #FFD700; color: #4a3200; font-weight: 600",   # gold
    2: "background-color: #C0C0C0; color: #333333; font-weight: 600",   # silver
    3: "background-color: #CD7F32; color: #ffffff; font-weight: 600",   # bronze
}


def position_css(value):
    """Cell style for a position column: gold/silver/bronze for P1/P2/P3."""
    if pd.isna(value):
        return ""
    try:
        return PODIUM_STYLES.get(int(value), "")
    except (TypeError, ValueError):
        return ""


def zero_error_css(value):
    """Cell style for an error column: green when the prediction was exact."""
    if pd.isna(value):
        return ""
    try:
        return "background-color: #b7f0c8; color: #0b5c2a; font-weight: 600" if float(value) == 0 else ""
    except (TypeError, ValueError):
        return ""


# The probability heat map's blue, per theme. Dark mode needs the lighter
# tint AND a stronger, gamma-stretched opacity ramp: the light-mode blue,
# kept translucent over the near-black theme background, stayed within
# ~1.5:1 of it at the probabilities these models actually produce (top
# picks are ~20-40%), so the heat map was effectively invisible in dark
# mode. The brighter blue tops out at a clearly visible cell while light
# text can still reach WCAG-AA contrast on it.
PROBABILITY_FILL_LIGHT = (0, 98, 255)
PROBABILITY_FILL_DARK = (96, 165, 250)


def probability_css(value, dark=None):
    """Cell style for the extras page's probability column: a translucent
    blue fill whose opacity tracks the probability, with the text color
    fitted for WCAG-AA contrast against the fill *blended over the theme
    background*. Light mode is the original pastel ramp with navy text.
    Dark mode uses a lighter blue with a stronger, stretched ramp (a dark
    translucent fill over the near-black background was invisible) and
    flips the text to dark navy on the rare cell bright enough that no
    light color can contrast with it.
    """
    if pd.isna(value):
        return ""
    if dark is None:
        dark = theme_is_dark()
    p = float(value)
    if dark:
        fill_rgb = PROBABILITY_FILL_DARK
        alpha = 0.06 + 0.9 * p ** 0.75  # stretched: visible at realistic probabilities
    else:
        fill_rgb = PROBABILITY_FILL_LIGHT
        alpha = 0.12 + 0.6 * p  # fill opacity tracks the probability
    base = DARK_BACKGROUND if dark else LIGHT_BACKGROUND
    blend = tuple(round(alpha * c + (1 - alpha) * b)
                  for c, b in zip(fill_rgb, base))
    text = (211, 232, 255) if dark else (11, 47, 107)  # light blue / navy
    if _contrast(text, blend) < CONTRAST_TARGET:
        text = _fit_lightness(text, blend, dark)
        if _contrast(text, blend) < CONTRAST_TARGET:
            # the fill is too bright for light text (only deep in dark
            # mode's ramp) — flip polarity, keeping the flipped color when
            # it already passes so the fit can't drift past a passing hue
            flipped = (11, 47, 107) if dark else (211, 232, 255)
            if _contrast(flipped, blend) >= CONTRAST_TARGET:
                text = flipped
            else:
                text = _fit_lightness(flipped, blend, not dark)
    return (f"background-color: rgba({fill_rgb[0]}, {fill_rgb[1]}, {fill_rgb[2]}, {alpha}); "
            f"color: #{text[0]:02x}{text[1]:02x}{text[2]:02x}")


def team_css(team, colors, bold=False):
    css = f"color: {readable_color(colors.get(team))}"
    if bold:
        css += "; font-weight: 700"
    return css


def team_by_driver(frame):
    """driver -> team, taken from a frame's own driver/team rows. When a
    driver appears in several rows (a whole season in `features`), the last
    row wins — the driver's most recent team — matching the
    `features.groupby("driver")["team"].last()` lookup the pages used to
    build by hand."""
    return dict(zip(frame["driver"], frame["team"]))


def style_driver_team_columns(styled, frame, colors, bold_driver=True):
    """Team-color the Driver and Team columns of a prediction table.

    `frame` is the source frame the display table was built from: each
    driver resolves through its own row's team (so a mid-season driver
    swap keeps the right color), and the Team column is colored by its own
    team-keyed value. One shared helper keeps every page consistent —
    previously the race/quali pages passed the Driver cell straight into the
    team-keyed color map and the extras page made the mirror mistake on the
    Team column, so one of the two columns silently fell back to gray on
    every page.
    """
    lookup = team_by_driver(frame)
    styled = styled.map(
        lambda driver: team_css(lookup.get(driver, ""), colors, bold=bold_driver),
        subset=["Driver"])
    styled = styled.map(lambda team: team_css(team, colors), subset=["Team"])
    return styled


def driver_md(driver, driver_teams, colors):
    """One driver name as a markdown :color[...] directive in the driver's
    team color (theme-adjusted like every other team color on the site).

    Alert boxes (st.success / st.info) escape raw HTML, but the custom-color
    markdown directive is processed at the markdown AST level and therefore
    renders inside them too (streamlit >= 1.55, pinned in requirements.txt).
    Boldness stays under the caller's control: wrap the returned text in
    **...** for bold. `driver_teams`: driver -> team map (team_by_driver).
    """
    hex_color = readable_color(colors.get(driver_teams.get(driver, "")))
    return f':color[{driver}]{{foreground="{hex_color}"}}'


def drivers_md(drivers, driver_teams, colors, sep=" · "):
    """Several driver names joined by sep, each in their team's color."""
    return sep.join(driver_md(d, driver_teams, colors) for d in drivers)


def bold_row_style(row):
    """Bold every cell of a row (for Total rows in points tables)."""
    return ["font-weight: 700"] * len(row)


# ---------------------------------------------------------------------------
# charts (Streamlit-native)
# ---------------------------------------------------------------------------

def predicted_order_chart(rows, cut_lines, colors, slot_label="position"):
    """Notebook-style 'final predicted grids' diagram as a native Streamlit
    chart (Altair, rendered with theme="streamlit" so it matches the app):
    one lane per model, team-colored driver codes placed at their predicted
    slot, dashed reference lines at the given cuts.

    rows: list of (label, DataFrame, position_column), top to bottom
    (the first entry renders as the bottom lane).
    cut_lines: {position: label} for the dashed reference lines.
    colors: team -> hex color map (raw team colors; driver codes and cut
    lines are adjusted for the active theme via readable_color).
    """
    lane_names = [label for label, _, _ in rows]
    pieces = []
    for label, frame, col in rows:
        piece = frame[["driver", "team", col]].dropna(subset=[col]).rename(columns={col: "position"})
        piece["lane"] = label
        pieces.append(piece)
    data = pd.concat(pieces, ignore_index=True)
    data["position"] = data["position"].astype(float)
    n_slots = int(data["position"].max())
    teams = list(dict.fromkeys(data["team"]))
    import altair as alt  # lazy: slow import, only needed to draw
    scale = alt.Scale(domain=teams,
                      range=[readable_color(colors.get(t, "#999999")) for t in teams])
    lane_order = list(reversed(lane_names))  # first list entry = bottom lane

    lanes = alt.Chart(data).mark_text(fontSize=16, fontWeight="bold").encode(
        x=alt.X("position:Q", title=slot_label,
                scale=alt.Scale(domain=[0.3, n_slots + 0.7]),
                axis=alt.Axis(values=list(range(1, n_slots + 1)), tickMinStep=1)),
        y=alt.Y("lane:N", title=None, sort=lane_order,
                axis=alt.Axis(labelFontSize=13)),
        text="driver:N",
        color=alt.Color("team:N", scale=scale, legend=None),
        tooltip=["lane:N", "driver:N", "team:N",
                 alt.Tooltip("position:Q", title=slot_label, format=".0f")],
    ).properties(height=30 + 45 * len(rows))

    if cut_lines:
        cuts = pd.DataFrame({"position": list(cut_lines.keys()),
                             "label": list(cut_lines.values()),
                             "lane": lane_names[0]})
        guide_color = readable_color("#888888")
        rules = alt.Chart(cuts).mark_rule(color=guide_color, strokeDash=[5, 5]).encode(x="position:Q")
        cut_labels = alt.Chart(cuts).mark_text(fontSize=10, color=guide_color, dy=-15).encode(
            x="position:Q", y=alt.Y("lane:N", sort=lane_order), text="label:N")
        return rules + lanes + cut_labels
    return lanes


def ranked_bars_chart(table, entrant_col, value_col, colors, x_label,
                       n=None, value_format=".0f", axis_format=None):
    """Horizontal team-colored bars for one ranked projection: the first row
    renders as the top bar (pass the table sorted by the value, descending).
    The generic base of probability_chart; the championship page uses it for
    projected final points (all entrants, not just the top n). entrant_col
    may be "team" itself (the constructors' championship). Render with
    st.altair_chart(..., theme="streamlit")."""
    data = table if n is None else table.head(n)
    # selecting "team" twice would duplicate the column, which Altair rejects
    names = list(dict.fromkeys([entrant_col, "team"]))
    data = data[[*names, value_col]].copy()
    teams = list(dict.fromkeys(data["team"]))
    import altair as alt  # lazy: slow import, only needed to draw
    scale = alt.Scale(domain=teams,
                      range=[readable_color(colors.get(t, "#999999")) for t in teams])
    return alt.Chart(data).mark_bar().encode(
        y=alt.Y(f"{entrant_col}:N", title=None, sort=list(data[entrant_col])),
        x=alt.X(f"{value_col}:Q", title=x_label,
                axis=alt.Axis(format=axis_format or value_format)),
        color=alt.Color("team:N", scale=scale, legend=None),
        tooltip=[*(f"{name}:N" for name in names),
                 alt.Tooltip(f"{value_col}:Q", format=value_format)],
    ).properties(height=30 + 28 * len(data))


def probability_chart(table, colors, n=10, x_label="model probability"):
    """Top-n driver probabilities as a horizontal bar chart, one bar per
    driver in their team's color.

    Native st.bar_chart colors every bar alike, so this mirrors the
    team-color scale of predicted_order_chart; render it with
    st.altair_chart(..., theme="streamlit"). table: the milestone model's
    probability table (driver, team, probability), sorted by probability
    descending (the top pick first) — the first driver renders as the top bar.
    """
    return ranked_bars_chart(table, "driver", "probability", colors, x_label,
                             n=n, value_format=".1%", axis_format="%")
