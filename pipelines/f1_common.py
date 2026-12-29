"""Shared helpers for the F1 prediction pipelines.

predict_race.py, predict_grid.py and predict_extras.py remain independent
entry points with their own features, targets and models; this module holds
the machinery they share: fastf1 cache setup, UTC handling, qualifying-lap
extraction, practice-lap features, the season CSV cache, the model factories
(regressor + classifier) and their hyperparameter tuners, the fitted-model
cache (train_or_load — an identical re-run reuses the previously fitted model
instead of retraining), permutation importance and the CLI verbosity gating
(-q/--quiet, -v/--verbose; the web app runs at the default level). The
Streamlit app (app.py) builds on the same functions.

It also carries the cross-pipeline feature machinery every model shares:
the circuit-type encoding (normalised event name -> street / power /
technical / balanced), the teammate head-to-head helper and the
recency-sample-weight decay the training fits apply by round distance.
"""

from __future__ import annotations  # sklearn types stay unevaluated (lazy import)

import argparse
import hashlib
import os
import re
import unicodedata
import warnings
import time
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from datetime import datetime, timedelta, timezone
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote

import joblib
import numpy as np
from numpy.typing import ArrayLike
import pandas as pd

# fastf1 (and requests, which it brings) is only needed to download sessions.
# The custom-race pipeline reads bundled CSVs alone and also runs in the
# browser (Pyodide), where neither is installed: there `fastf1` is None and
# the exception names are placeholders nothing raises.
try:
    import fastf1
    import requests
    from fastf1.exceptions import DataNotLoadedError, ErgastError, RateLimitExceededError
    from requests.exceptions import RequestException
except ModuleNotFoundError as exc:
    if exc.name not in ("fastf1", "requests"):
        raise  # fastf1 is installed but broken: don't hide it
    fastf1 = None

    class DataNotLoadedError(Exception):
        """Placeholder for fastf1's exception."""

    class ErgastError(Exception):
        """Placeholder for fastf1's exception."""

    class RateLimitExceededError(Exception):
        """Placeholder for fastf1's exception."""

    class RequestException(Exception):
        """Placeholder for requests' exception."""

# sklearn is imported inside the functions that use it, never at module level:
# it is by far the slowest import here, and every web-app page (the homepage
# included) imports this module long before anything is fitted.
if TYPE_CHECKING:
    from sklearn.ensemble import HistGradientBoostingRegressor

warnings.filterwarnings("ignore")

# Repo root (this file lives in pipelines/); cache/ and data/ stay at the root
# so pipelines, web app and notebooks all share them.
BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"
DATA_DIR = BASE_DIR / "data"

# Bundled team colors (year, team, color) kept current by the refresh
# workflow — what the web app renders from so a cold container never needs
# a live fastf1 session for colors (see season_team_colors).
TEAM_COLORS_CSV = DATA_DIR / "team_colors.csv"

# ---------------------------------------------------------------------------
# constructor names
# ---------------------------------------------------------------------------

# The season CSVs carry whichever entry-list name a round used, and a team
# that renamed mid-season (four constructors changed name at round 16 of
# 2026: Alpine, Racing Bulls, Cadillac, Red Bull Racing) would otherwise
# split its team-round history, its team_id category and its constructor
# projections across two names. Feature aggregation therefore runs on one
# canonical name per franchise (the current-era name); the stored `team`
# column of the season CSVs is left untouched.
TEAM_CANONICAL_OF = {
    "Red Bull Racing": "Red Bull",
    "Renault": "Alpine",
    "Alpine F1 Team": "Alpine",
    "Toro Rosso": "Racing Bulls",
    "AlphaTauri": "Racing Bulls",
    "RB F1 Team": "Racing Bulls",
    "Sauber": "Audi",
    "Alfa Romeo": "Audi",
    "Alfa Romeo Racing": "Audi",
    "Kick Sauber": "Audi",
    "Force India": "Aston Martin",
    "Racing Point": "Aston Martin",
    "Cadillac F1 Team": "Cadillac",
}


def canonical_team(name) -> str:
    """The franchise-level constructor name used for feature aggregation."""
    return TEAM_CANONICAL_OF.get(str(name), str(name))


# ---------------------------------------------------------------------------
# circuit types
# ---------------------------------------------------------------------------

# The season CSVs spell the same circuit differently across eras ("Mexican
# Grand Prix" until 2020, "Mexico City Grand Prix" from 2021; "Brazilian
# Grand Prix" before the 2021 rename; the 2020 Bahrain race was billed as
# Sakhir, the 2020 British race as the 70th Anniversary race, the Styrian
# and Tuscan races as their own). Event-keyed features are therefore keyed
# on the normalized name with those aliases folded in, so a venue's history
# is not split across the eras it was renamed in.
EVENT_ALIASES = {
    "brazilian": "sao paulo",
    "mexican": "mexico city",
    "sakhir": "bahrain",
    "70th anniversary": "british",
    "styrian": "austrian",
    "tuscan": "italian",
}


def normalise_event(value) -> str:
    """Circuit key: lower case, accent-free, without the 'grand prix' tail."""
    text = unicodedata.normalize("NFKD", str(value))
    text = text.encode("ascii", "ignore").decode()
    text = text.lower().replace("grand prix", " ")
    text = " ".join(text.split())
    return EVENT_ALIASES.get(text, text)


# Track character per normalized venue key: street circuits (walls, low
# average speed, qualifying matters most), power tracks (long full-throttle
# sections), technical tracks (high downforce, corners dominate) and the
# balanced remainder. A coarse 4-way clustering — enough for the trees to
# weigh pace signals per track character without hand-tuning per venue.
CIRCUIT_TYPES = {
    "monaco": "street",
    "singapore": "street",
    "azerbaijan": "street",
    "saudi arabia": "street",
    "las vegas": "street",
    "miami": "street",
    "canadian": "street",
    "russian": "street",
    "italian": "power",
    "belgian": "power",
    "austrian": "power",
    "mexico city": "power",
    "qatar": "power",
    "hungarian": "technical",
    "spanish": "technical",
    "barcelona": "technical",
    "chinese": "technical",
    "dutch": "technical",
    "japanese": "technical",
    "emilia romagna": "technical",
    "united states": "technical",
    "sao paulo": "technical",
}

# Fixed integer encoding of the four types (NOT per-frame factorized): every
# pipeline — including the cross-season ones whose training and prediction
# frames are featurized separately — must agree on which id is which type.
CIRCUIT_TYPE_IDS = {"street": 0.0, "power": 1.0, "technical": 2.0, "balanced": 3.0}

#: The type every venue outside the map gets (the safe default: a misnamed
#: or brand-new event keeps a sensible value instead of crashing or NaN).
DEFAULT_CIRCUIT_TYPE = "balanced"


def circuit_type_id(event) -> float:
    """Fixed categorical id of one event's track character (see
    CIRCUIT_TYPES); unknown venues map to the balanced default."""
    return CIRCUIT_TYPE_IDS[CIRCUIT_TYPES.get(normalise_event(event),
                                              DEFAULT_CIRCUIT_TYPE)]


# ---------------------------------------------------------------------------
# teammate head-to-head
# ---------------------------------------------------------------------------

def teammate_value(df: pd.DataFrame, col: str, keys: Sequence[str] = ("round",)) -> pd.Series:
    """The teammate's value of `col` for every row of a two-driver pairing.

    A pairing is one (round-key, team) group with exactly two rows: each row
    gets the other driver's value. Groups of any other size (a substitute
    third entry, a data glitch) and pairs where the teammate's own value is
    missing produce NaN — there is no comparison to make. `keys` lists the
    columns that identify one race weekend ("round" within one season's
    frame; add "season" when the frame spans several).
    """
    def _other(values: pd.Series) -> pd.Series:
        if len(values) == 2:
            return pd.Series(values.to_numpy()[::-1], index=values.index)
        return pd.Series(np.nan, index=values.index)

    return df.groupby(list(keys) + ["team"], sort=False)[col].transform(_other)


# ---------------------------------------------------------------------------
# recency weighting
# ---------------------------------------------------------------------------

#: Half-life of the recency sample-weight decay, in distinct rounds (see
#: recency_sample_weights): a training round this many distinct rounds older
#: than the newest one carries half its weight. Within-season pipelines use
#: the rounds value; the cross-season training pools (fantasy, custom race,
#: the champion model) a wider one so earlier seasons still teach the
#: general mapping; the championship pipeline decays by season.
RECENCY_HALF_LIFE_ROUNDS = 10.0
RECENCY_HALF_LIFE_POOL_ROUNDS = 40.0
RECENCY_HALF_LIFE_SEASONS = 4.0


def recency_sample_weights(rounds: ArrayLike, half_life: float | None = None) -> np.ndarray:
    """Exponential decay weights over a training set's round keys.

    Every distinct key (round number, season*1000+round, season year — any
    sortable key) is mapped to its ordinal position, so the distance between
    two rows is the number of distinct rounds between them whatever the key
    spacing; the newest round weighs 1.0 and each `half_life` distinct
    rounds of age halves the weight. Recent rounds carry more signal about
    current form, so the fits weight them higher instead of letting every
    training round count equally. Deterministic: the same key array always
    yields the same weights.
    """
    rounds = np.asarray(rounds)
    if half_life is None:
        half_life = RECENCY_HALF_LIFE_ROUNDS
    unique = np.unique(rounds)
    if len(unique) <= 1:
        return np.ones(len(rounds), dtype=float)
    ordinal = np.searchsorted(unique, rounds).astype(float)
    distance = float(len(unique) - 1) - ordinal
    return np.power(0.5, distance / float(half_life))


# ---------------------------------------------------------------------------
# training on the previous season (race and qualifying pipelines)
# ---------------------------------------------------------------------------

#: The --train-seasons choices. "auto" follows the pipeline's own rule
#: (PREVIOUS_SEASON_UNTIL): qualifying always adds the previous season, the
#: race only for the season's first rounds.
TRAIN_SEASONS = ("auto", "one", "both")

#: Previous-season rounds are numbered this much lower in a pooled training
#: set, so they sort before this season's and never share a number with them.
PREVIOUS_ROUND_OFFSET = 1000

#: Bounds on the optimized profile's search over a pooled training set, as in
#: the other pipelines that train across seasons.
POOL_TUNE_MAX_SPLITS = 4
POOL_TUNE_MAX_TRAIN_ROUNDS = 40


def add_train_seasons_args(parser: argparse.ArgumentParser, default: str) -> None:
    parser.add_argument("--train-seasons", choices=TRAIN_SEASONS, default="auto",
                        help="seasons to train on: 'one' uses this season's rounds only, "
                             "'both' adds the whole previous season, which is also what makes "
                             f"round 1 predictable; 'auto' (default) {default}")


def trains_on_both(choice: str, target_round: int, until: int | None) -> bool:
    """Whether a prediction of `target_round` trains on the previous season
    too. `until` is the last round for which "auto" does (None = always)."""
    if choice not in TRAIN_SEASONS:
        raise ValueError(f"unknown training seasons: {choice!r}")
    return choice == "both" or (choice == "auto" and (until is None or target_round <= until))


def previous_season_data(filename: str, year: int) -> pd.DataFrame | None:
    """The bundled data of the season before `year`; None if there is none.
    Never downloads anything."""
    path = DATA_DIR / filename.format(year=year - 1)
    if not path.exists():
        return None
    data = pd.read_csv(path, dtype={"driver_number": str})
    return None if data.empty else data


def training_rounds(features: pd.DataFrame, target_round: int,
                    previous: pd.DataFrame | None = None) -> pd.DataFrame:
    """This season's rounds before `target_round`, after the previous season's
    feature rows when given. Those take on this season's team_id codes, and
    round numbers below zero (see PREVIOUS_ROUND_OFFSET)."""
    current = features[features["round"] < target_round]
    if previous is None:
        return current
    codes = dict(zip(features["team"].map(canonical_team), features["team_id"]))
    names = previous["team"].map(canonical_team)
    for name in names.unique():
        codes.setdefault(name, max(codes.values()) + 1)
    earlier = previous.assign(round=previous["round"] - PREVIOUS_ROUND_OFFSET,
                              team_id=names.map(codes))
    return pd.concat([earlier, current], ignore_index=True) if len(current) else earlier


def backtest_previous(rounds: ArrayLike, target_round: int, min_train_rounds: int,
                      previous: pd.DataFrame | None, opener: pd.DataFrame | None):
    """The previous-season features a backtest prediction of `target_round`
    trains on (None: this season only), or False when the round is skipped.

    `previous` trains every round. A round with fewer than `min_train_rounds`
    earlier rounds this season is skipped, unless `opener` (the previous
    season's features) is given: then it trains on the previous season too,
    the only way the season's first rounds can be predicted honestly."""
    if sum(1 for x in rounds if x < target_round) >= min_train_rounds:
        return previous
    if opener is None:
        return False
    return previous if previous is not None else opener


def round_fit_options(rounds: ArrayLike) -> dict[str, Any]:
    """The train_or_load options that depend on the training rounds: a pooled
    set decays more slowly and bounds the tuner."""
    rounds = np.asarray(rounds)
    if rounds.min() > 0:
        return {"sample_weight": recency_sample_weights(rounds)}
    return {"sample_weight": recency_sample_weights(rounds, RECENCY_HALF_LIFE_POOL_ROUNDS),
            "tune_max_splits": POOL_TUNE_MAX_SPLITS,
            "tune_max_train_rounds": POOL_TUNE_MAX_TRAIN_ROUNDS}


def opener_pending(schedule: pd.DataFrame, session: str, now: pd.Timestamp) -> bool:
    """Whether the season's first weekend is under way and its `session` still
    to come. That is when a season without results can be predicted from the
    previous one: any earlier, not even the entrants are known."""
    first = schedule[schedule["RoundNumber"] == 1]
    if first.empty:
        return False
    practice = session_utc(first.iloc[0], "Practice 1")
    start = session_utc(first.iloc[0], session)
    return practice is not None and start is not None and practice < now < start


# what one right pole or milestone call earns (the podium's 15/5 rule is
# predict_race.podium_points); site/common.js repeats it as POINTS.call
CALL_POINTS = 10
MIN_TRAIN_ROUNDS = 5
STINT_WINDOW = 5
STINT_MIN_LAPS = 3
COMPLETION_BUFFER = timedelta(hours=3)

# fastf1 hard-stops at 500 uncached API requests per hour (500 calls/hour
# against Ergast/Jolpica). collect_season treats that limit as a soft stop:
# with rate_limit_wait=None it saves what it fetched and leaves the rest for
# the next run; with a wait interval it sleeps and retries instead. The wait
# cap bounds the patience of a single call (8 * 10 min ≈ one full rate-limit
# window) before it falls back to the save-and-stop behavior.
RATE_LIMIT_WAIT_SECS = 600
RATE_LIMIT_MAX_WAITS = 8
TRANSIENT_LOAD_RETRY_SECS = 30
TRANSIENT_LOAD_MAX_RETRIES = 5
# Ceiling on the backoff sleeps of one collect_season call, across all its
# rounds: a provider that is down for hours must not eat the workflow timeout.
TRANSIENT_LOAD_MAX_TOTAL_WAIT_SECS = 600

# season_team_colors looks no further back than this many completed rounds.
# Colors come from F1's live-timing archive, which has required an F1 TV login
# since October 2026: when it is unreachable every round fails alike, and
# walking a whole season only burns the hourly API budget.
TEAM_COLOR_LOOKUP_ROUNDS = 3

# F1's live-timing archive needs a login, so practice laps it refuses are read
# from TracingInsights (github.com/TracingInsights, Apache-2.0) instead: one
# JSON file of parallel lists per session, in folders named like fastf1's
# EventName and session name.
PRACTICE_MIRROR_URL = ("https://raw.githubusercontent.com/TracingInsights/"
                       "{year}/main/{event}/{session}/session_laptimes.json")
PRACTICE_MIRROR_TIMEOUT_SECS = 20

# --- verbosity ---------------------------------------------------------------

#: CLI output level, selected with the shared -v/--verbose and -q/--quiet
#: flags (add_verbosity_args / apply_verbosity). The web app never touches
#: it, so it always runs at the default:
#:   0 quiet   backtest summary + final prediction only (no progress lines,
#:             per-round backtest table or feature importance)
#:   1 default today's full output
#:   2 verbose  default plus live per-round backtest metrics,
#:             hyperparameter-tuner decisions and importance spread
VERBOSITY = 1


def set_verbosity(level: int) -> None:
    global VERBOSITY
    VERBOSITY = int(level)


def vprint(level: int, *args: object, **kwargs: object) -> None:
    """print() gated on the current VERBOSITY (prints when VERBOSITY >= level)."""
    if VERBOSITY >= level:
        print(*args, **kwargs)


def add_verbosity_args(parser: argparse.ArgumentParser) -> None:
    """The -v/--verbose and -q/--quiet flags shared by the pipeline CLIs;
    call apply_verbosity(args) right after parse_args."""
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-q", "--quiet", action="store_true",
                       help="print less: only the backtest summary and the final "
                            "prediction (no progress lines, per-round backtest table "
                            "or feature importance)")
    group.add_argument("-v", "--verbose", action="store_true",
                       help="print more: live per-round backtest metrics, "
                            "hyperparameter-tuner decisions and importance spread")


def apply_verbosity(args: argparse.Namespace) -> None:
    set_verbosity(2 if getattr(args, "verbose", False)
                  else 0 if getattr(args, "quiet", False) else 1)

# --- model profiles ---------------------------------------------------------

#: Selectable via the CLI `--model` flag and the web-app sidebar.
#:   fast      — fixed FAST_PARAMS hyperparameters; quickest to run.
#:   optimized — per-fit hyperparameter search (tune_hyperparameters) that
#:               minimizes cross-validated MAE over the training rounds;
#:               slower to run, usually lower MAE.
MODEL_PROFILES = ("fast", "optimized")

#: Seed of every final model (the tuners seed their candidate models with
#: TUNE_RANDOM_STATE instead). Part of the fitted-model cache key, so a
#: change here invalidates every cached model.
MODEL_RANDOM_STATE = 42

FAST_PARAMS = {
    "loss": "absolute_error",
    "learning_rate": 0.08,
    "max_iter": 150,
    "max_leaf_nodes": 15,
    "min_samples_leaf": 20,
    "l2_regularization": 1.0,
}

# Hyperparameter candidates sampled by the optimized profile. loss
# (absolute_error) and the categorical features are not searched.
TUNED_SEARCH_SPACE = {
    "learning_rate": [0.03, 0.06, 0.08, 0.12, 0.2],
    "max_iter": [100, 200, 400],
    "max_leaf_nodes": [3, 7, 15, 31],
    "min_samples_leaf": [5, 10, 20, 40],
    "l2_regularization": [0.0, 0.25, 1.0, 4.0],
}
TUNE_N_ITER = 20
TUNE_MAX_SPLITS = None
TUNE_MIN_IMPROVEMENT = 0.05
TUNE_STRIDE = 2
TUNE_RANDOM_STATE = 42


def setup() -> None:
    CACHE_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)
    if fastf1 is None:
        return
    fastf1.Cache.enable_cache(str(CACHE_DIR))
    try:
        fastf1.logger.set_log_level("WARNING")
    except Exception:
        pass


def utc_now() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc)).replace(tzinfo=None)


def session_utc(row: pd.Series, name: str) -> pd.Timestamp | None:
    for i in range(1, 6):
        if row.get(f"Session{i}") == name:
            value = row.get(f"Session{i}DateUtc")
            if pd.isna(value):
                return None
            return pd.Timestamp(value)
    return None


def completed_rounds(schedule: pd.DataFrame) -> list[tuple[int, str]]:
    """(round_number, event_name) pairs whose race started >COMPLETION_BUFFER ago."""
    now = utc_now()
    rounds = []
    for _, ev in schedule.iterrows():
        race_utc = session_utc(ev, "Race")
        if race_utc is not None and race_utc < now - COMPLETION_BUFFER:
            rounds.append((int(ev["RoundNumber"]), str(ev["EventName"])))
    return rounds


def season_team_colors(year: int, schedule: pd.DataFrame | None = None) -> dict[str, str]:
    """{team name -> hex color} for one season, taken straight from the
    latest completed round's race results (the same source the notebooks
    use), trying at most TEAM_COLOR_LOOKUP_ROUNDS rounds. Needs fastf1 session data: with a cold cache this downloads a
    race session — which is exactly what a fresh app container cannot
    afford once the API rate limit is exhausted — so the web app renders
    from the bundled data/team_colors.csv (written from this function by
    scripts/refresh_data.py) and calls this only for years the bundle does
    not cover.

    Only well-formed hex values are accepted: fastf1 session results can
    carry glitched TeamColor cells (e.g. the literal string 'nan' for Haas
    in Abu Dhabi 2021), which once bundled as '#nan' and rendered that
    team gray everywhere."""
    if schedule is None:
        schedule = fastf1.get_event_schedule(year, include_testing=False)
    recent = completed_rounds(schedule)[-TEAM_COLOR_LOOKUP_ROUNDS:]
    for rn, _name in reversed(recent):
        try:
            session = fastf1.get_session(year, rn, "R")
            session.load(laps=False, telemetry=False, weather=False, messages=False)
            colors = {t: "#" + c for t, c in
                      zip(session.results["TeamName"], session.results["TeamColor"])
                      if re.fullmatch(r"[0-9a-fA-F]{6}", str(c))}
            if colors:
                return colors
        except Exception:
            continue
    return {}


def best_quali_seconds(qres: pd.DataFrame, num: str) -> float:
    if num not in qres.index:
        return np.nan
    times = []
    for col in ("Q1", "Q2", "Q3"):
        if col in qres.columns:
            value = qres.at[num, col]
            if pd.notna(value):
                times.append(pd.Timedelta(value).total_seconds())
    return min(times) if times else np.nan


def pole_seconds(qres: pd.DataFrame) -> float:
    times = [best_quali_seconds(qres, num) for num in qres.index]
    times = [t for t in times if not np.isnan(t)]
    return min(times) if times else np.nan


def clean_practice_laps(laps: pd.DataFrame | None) -> pd.DataFrame:
    if laps is None or laps.empty:
        return pd.DataFrame()
    clean = laps[
        laps["LapTime"].notna()
        & laps["IsAccurate"].fillna(False)
        & laps["PitInTime"].isna()
        & laps["PitOutTime"].isna()
        & (laps["TrackStatus"].astype(str) == "1")
    ][["DriverNumber", "Stint", "LapNumber", "LapTime"]].copy()
    if clean.empty:
        return clean
    clean["DriverNumber"] = clean["DriverNumber"].astype(str)
    clean["seconds"] = clean["LapTime"].dt.total_seconds()
    return clean


def practice_session_frame(laps: pd.DataFrame | None) -> pd.DataFrame | None:
    clean = clean_practice_laps(laps)
    if clean.empty:
        return None
    best_lap = clean.groupby("DriverNumber")["seconds"].min()
    stint_best = {}
    for (num, _), group in clean.groupby(["DriverNumber", "Stint"]):
        if len(group) < STINT_MIN_LAPS:
            continue
        group = group.sort_values("LapNumber")
        pace = group["seconds"].rolling(STINT_WINDOW, min_periods=STINT_MIN_LAPS).mean().min()
        stint_best[num] = min(stint_best.get(num, np.inf), pace)
    if len(stint_best) < 3:
        return None
    stint = pd.Series(stint_best)
    return pd.DataFrame({
        "fp_best_delta": best_lap - best_lap.min(),
        "fp_laps": clean.groupby("DriverNumber").size(),
        "fp_race_pace_delta": stint - stint.min(),
    })


def mirror_practice_laps(year: int, event_name: str, session_name: str) -> pd.DataFrame:
    """One practice session's laps from TracingInsights, with the columns
    clean_practice_laps reads from fastf1's session.laps. Empty when the file
    does not exist (no such session, or not published yet); any other failure
    is printed and also counts as no data. Plain requests, not fastf1's
    session: these downloads must not use up the F1 API's hourly budget."""
    url = PRACTICE_MIRROR_URL.format(year=year, event=quote(event_name),
                                     session=quote(session_name))
    try:
        response = requests.get(url, timeout=PRACTICE_MIRROR_TIMEOUT_SECS)
        if response.status_code == 404:
            return pd.DataFrame()
        response.raise_for_status()
        raw = response.json()
        # missing values are the string "None" in these files
        columns = {key: pd.Series(raw[key], dtype=object).replace("None", np.nan)
                   for key in ("dNum", "stint", "lap", "time", "pin", "pout",
                               "iacc", "status")}
        if len({len(column) for column in columns.values()}) != 1:
            raise ValueError("lists of different lengths")
        return pd.DataFrame({
            "DriverNumber": columns["dNum"].astype(str),
            "Stint": pd.to_numeric(columns["stint"]),
            "LapNumber": pd.to_numeric(columns["lap"]),
            "LapTime": pd.to_timedelta(pd.to_numeric(columns["time"]), unit="s"),
            "PitInTime": pd.to_numeric(columns["pin"]),
            "PitOutTime": pd.to_numeric(columns["pout"]),
            "IsAccurate": columns["iacc"].eq(True),
            "TrackStatus": columns["status"].astype(str),
        })
    except (RequestException, ValueError, TypeError, KeyError) as exc:
        vprint(1, f"  TracingInsights {year} {event_name} {session_name}: "
                  f"unreadable ({type(exc).__name__}: {exc})")
        return pd.DataFrame()


# (year, round, session identifier) -> practice_session_frame of a session that
# had laps. The pipelines read the same sessions, and every load the archive
# refuses costs about 12 API calls. Sessions without laps are not kept: they
# may be published later.
_PRACTICE_FRAMES: dict[tuple[int, int, str], pd.DataFrame | None] = {}


def _practice_frame(year: int, round_number: int, identifier: str,
                    mirror_only: bool) -> pd.DataFrame | None:
    key = (year, round_number, identifier)
    if key in _PRACTICE_FRAMES:
        return _PRACTICE_FRAMES[key]
    try:
        session = fastf1.get_session(year, round_number, identifier)
    except Exception:
        return None  # the weekend has no such session
    laps = None
    if not mirror_only:
        try:
            session.load(laps=True, telemetry=False, weather=False, messages=False)
            laps = session.laps
        except Exception:
            pass
    if laps is None or laps.empty:
        laps = mirror_practice_laps(year, str(session.event["EventName"]), session.name)
    if laps.empty:
        return None
    try:
        frame = practice_session_frame(laps)
    except Exception:
        return None
    _PRACTICE_FRAMES[key] = frame
    return frame


def practice_features(year: int, round_number: int, sessions: Iterable[str],
                      mirror_only: bool = False) -> pd.DataFrame:
    """Aggregate practice pace features over the given session identifiers:
    ("FP1", "FP2", "FP3") for the race pipeline, ("FP1", "FP2") for the grid
    pipeline (day-before-quali constraint). Sessions fastf1 has no laps for
    come from TracingInsights; mirror_only skips fastf1 altogether (for bulk
    backfills, which would exhaust the F1 API's hourly budget)."""
    frames = []
    for identifier in sessions:
        frame = _practice_frame(year, round_number, identifier, mirror_only)
        if frame is not None:
            frames.append(frame)
    if not frames:
        return pd.DataFrame()
    combined = pd.concat(frames)
    return combined.groupby(level=0).agg(
        fp_race_pace_delta=("fp_race_pace_delta", "min"),
        fp_best_delta=("fp_best_delta", "min"),
        fp_laps=("fp_laps", "sum"),
    )


def _keep_cached_columns(frame: pd.DataFrame, cached: pd.DataFrame) -> pd.DataFrame:
    """Fill the columns a re-fetched round has no value in at all from its
    cached rows: a source that has gone away since (practice laps behind the
    live-timing login) must not erase what was collected while it worked."""
    old = cached[cached["round"].isin(frame["round"])].set_index("driver_number")
    for col in frame.columns.intersection(old.columns):
        if frame[col].isna().all() and old[col].notna().any():
            frame[col] = frame["driver_number"].map(old[col])
    return frame


def collect_season(year: int, schedule: pd.DataFrame, *, filename: str,
                   required_columns: Collection[str], result_column: str,
                   load_round: Callable[[int, int, str], pd.DataFrame],
                   refresh: bool = False,
                   rate_limit_wait: float | None = None,
                   stale_rounds: Callable[[pd.DataFrame],
                                          Collection[int]] | None = None,
                   recheck_rounds: Collection[int] = ()
                   ) -> pd.DataFrame:
    """Fetch completed rounds into the season CSV, reusing whatever is cached.

    filename         CSV name pattern, e.g. "season_{year}.csv"
    required_columns columns the cached CSV must contain to be reused
    result_column    column holding classified results ("finish" / "quali_pos")
    load_round       callable (year, round_number, event_name) -> DataFrame
    rate_limit_wait  seconds to sleep before retrying a round when the F1 API
                     rate limit (500 uncached calls/hour) is hit; None stops
                     after the limit instead, leaving the remaining rounds
                     for the next run (already fetched rounds stay in the CSV)
    stale_rounds     optional callable cached-frame -> round numbers of
                     INCOMPLETE cached rounds, re-fetched on every run: the
                     results provider can lag one session behind another
                     (e.g. race results published before the qualifying
                     classification), and a round fetched in that window is
                     saved partial and would otherwise never be re-fetched.
                     The merge dedupes keep="last", so re-fetched rows
                     replace the cached ones; a skipped re-fetch (rate
                     limit, load failure) leaves the cached rows in place.
    recheck_rounds   cached rounds to fetch again although they are complete,
                     because results can still change (post-race penalties);
                     merged like stale ones, and fetched after all others

    Network and Ergast request errors are retried with exponential backoff,
    up to TRANSIENT_LOAD_MAX_TOTAL_WAIT_SECS of sleep per call. A
    DataNotLoadedError is not: the source answered without the data (not
    published yet, or behind the live-timing login), which waiting a few
    minutes cannot change — the round is left for the next run.
    """
    path = DATA_DIR / filename.format(year=year)
    completed = completed_rounds(schedule)

    cached = None
    if path.exists() and not refresh:
        candidate = pd.read_csv(path, dtype={"driver_number": str})
        if set(required_columns).issubset(candidate.columns):
            cached = candidate
        else:
            print("cached season file has an outdated schema, re-downloading")
    have = set(cached["round"].unique()) if cached is not None else set()

    todo = [(rn, name) for rn, name in completed if rn not in have]
    refetching: list[tuple[int, str]] = []
    if cached is not None and stale_rounds is not None and not cached.empty:
        completed_numbers = {rn for rn, _ in completed}
        refetching = [(rn, name) for rn, name in completed
                      if int(rn) in {int(s) for s in stale_rounds(cached)}]
        if refetching:
            print(f"Season {year}: re-fetching {len(refetching)} incomplete "
                  f"cached round(s): {[rn for rn, _ in refetching]}")
    todo += refetching
    planned = {rn for rn, _ in todo}
    rechecking = [(rn, name) for rn, name in completed
                  if rn in recheck_rounds and rn not in planned]
    if rechecking:
        print(f"Season {year}: checking {len(rechecking)} saved round(s) for "
              f"changed results: {[rn for rn, _ in rechecking]}")
    todo += rechecking
    print(f"Season {year}: {len(completed)} completed rounds ({len(have)} cached, "
          f"{len(todo)} to fetch)")

    frames = []
    rate_limited = False
    waits_left = RATE_LIMIT_MAX_WAITS
    transient_waited = 0
    for rn, name in todo:
        retries_left = TRANSIENT_LOAD_MAX_RETRIES
        while True:
            vprint(1, f"  fetching round {rn:>2}  {name} ...")
            try:
                frame = load_round(year, rn, name)
                break
            except RateLimitExceededError:
                if rate_limit_wait is None or waits_left <= 0:
                    print(f"  round {rn:>2} ({name}) skipped: F1 API rate limit "
                          "reached (500 calls/hour)")
                    rate_limited = True
                    break
                waits_left -= 1
                print(f"  API rate limit reached (500 calls/hour) — waiting "
                      f"{rate_limit_wait // 60} min, then retrying round {rn:>2} ...")
                time.sleep(rate_limit_wait)
            except DataNotLoadedError as exc:
                print(f"  round {rn:>2} ({name}) skipped: data not available "
                      f"from the source ({exc})")
                frame = None
                break
            except (RequestException, ErgastError) as exc:
                wait_secs = min(TRANSIENT_LOAD_RETRY_SECS
                                * 2 ** (TRANSIENT_LOAD_MAX_RETRIES - retries_left), 600)
                out_of_time = (transient_waited + wait_secs
                               > TRANSIENT_LOAD_MAX_TOTAL_WAIT_SECS)
                if retries_left <= 0 or out_of_time:
                    print(f"  round {rn:>2} ({name}) skipped after transient load "
                      f"failures: {type(exc).__name__}: {exc}")
                    frame = None
                    break
                retries_left -= 1
                transient_waited += wait_secs
                print(f"  transient load failure ({type(exc).__name__}) — "
                      f"retrying round {rn:>2} in {wait_secs}s "
                      f"({retries_left} retries left) ...")
                time.sleep(wait_secs)
        if rate_limited:
            break
        if frame is None:
            continue
        if frame[result_column].notna().sum() == 0:
            print(f"  round {rn:>2} ({name}) skipped: no classified results yet")
            continue
        vprint(1, f"  fetched round {rn:>2}  {name}")
        if cached is not None and rn in have:
            frame = _keep_cached_columns(frame, cached)
        frames.append(frame)
    if rate_limited:
        print("  Rounds fetched so far are saved; the rest will download on the next run.")

    if cached is not None:
        frames.insert(0, cached)
    if not frames:
        return pd.DataFrame(columns=required_columns)

    data = pd.concat(frames, ignore_index=True)
    data = data.drop_duplicates(subset=["round", "driver_number"], keep="last")
    data = data.sort_values(["round", "driver_number"]).reset_index(drop=True)
    data.to_csv(path, index=False)
    return data


def make_model(categorical_features: Sequence[int], profile: str = "fast",
              tuned_params: dict[str, int | float] | None = None) -> HistGradientBoostingRegressor:
    """HistGradientBoostingRegressor for the given profile.

    fast      — FAST_PARAMS, the project's fixed hyperparameters (quick).
    optimized — the hyperparameters returned by tune_hyperparameters for this
                training set; falls back to FAST_PARAMS when tuned_params is
                None (too little data to tune on).
    """
    if profile not in MODEL_PROFILES:
        raise ValueError(f"unknown model profile: {profile!r}")
    params = dict(FAST_PARAMS)
    if profile == "optimized" and tuned_params:
        params.update(tuned_params)
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(
        categorical_features=categorical_features,
        random_state=MODEL_RANDOM_STATE,
        **params,
    )


# Classifiers need smaller leaves than the regressor defaults: the positive
# class is one driver per round (~1/20 of the rows), so FAST_PARAMS'
# min_samples_leaf=20 would starve the trees. Everything else mirrors
# FAST_PARAMS (no loss key — the classifier picks its own).
CLASSIFIER_FAST_PARAMS = {
    "learning_rate": 0.08,
    "max_iter": 150,
    "max_leaf_nodes": 15,
    "min_samples_leaf": 10,
    "l2_regularization": 1.0,
}


def make_classifier(categorical_features, profile="fast", tuned_params=None):
    """HistGradientBoostingClassifier twin of make_model for the milestone
    pipeline's binary targets (pole, winner, ...), using
    CLASSIFIER_FAST_PARAMS."""
    if profile not in MODEL_PROFILES:
        raise ValueError(f"unknown model profile: {profile!r}")
    params = dict(CLASSIFIER_FAST_PARAMS)
    if profile == "optimized" and tuned_params:
        params.update(tuned_params)
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(
        categorical_features=categorical_features,
        random_state=MODEL_RANDOM_STATE,
        **params,
    )


def tune_hyperparameters(X: ArrayLike, y: ArrayLike, rounds: ArrayLike,
                         categorical_features: Sequence[int] | None = None,
                         n_iter: int = TUNE_N_ITER,
                         random_state: int = TUNE_RANDOM_STATE,
                         max_splits: int | None = None,
                         max_train_rounds: int | None = None,
                         sample_weight: ArrayLike | None = None) -> dict[str, int | float] | None:
    """Search TUNED_SEARCH_SPACE for the combination with the lowest
    cross-validated MAE on one model's training set.

    The CV mimics the rolling backtest: validation rounds are held out one
    at a time, each predicted by a model fit on all earlier rounds only;
    errors are pooled across folds. Shipped defaults validate on every
    TUNE_STRIDE-th training round (strided leave-one-round-out) so the
    score reflects the whole training window rather than the regime of a
    few recent rounds; an explicit `max_splits` restricts validation to
    that many most-recent rounds instead (one fold each), and an explicit
    `max_train_rounds` bounds each fold's training set to that many
    most-recent rounds before its validation round — together they keep
    the search cost proportional when the training pool spans many
    seasons (the final fit outside the tuner still sees every row). The
    FAST_PARAMS combination is always evaluated first and ties keep it.
    Because folds are small, a candidate must beat the fast
    hyperparameters by at least TUNE_MIN_IMPROVEMENT (relative MAE) before
    it is adopted — without that margin the search would chase fold noise
    and could end up worse out-of-sample than the fast profile.
    `sample_weight` (the recency decay of the final fit, sliced per fold)
    weights each fold's training rows the same way the final fit weights
    them; the pooled validation error itself stays unweighted so it keeps
    matching the metric the backtest reports.

    Returns the winning parameter dict, or None when the training set
    covers fewer than two rounds (nothing to cross-validate) or no
    candidate clearly beat the fast hyperparameters — in both cases
    callers fall back to the fast profile.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    rounds = np.asarray(rounds)
    unique = np.unique(rounds)
    if max_splits is not None:
        val_rounds = unique[-min(max_splits, len(unique) - 1):]
    elif TUNE_MAX_SPLITS is None:
        val_rounds = unique[1::TUNE_STRIDE]
    else:
        val_rounds = unique[-min(TUNE_MAX_SPLITS, len(unique) - 1):]
    if len(val_rounds) == 0:
        return None
    # A fold whose training share is all-NaN in some column (e.g. round 1
    # has no form or sprint data) would crash HistGradientBoosting — zero
    # those columns for the fit; a constant column cannot be split on, so
    # the model simply ignores that feature in that fold.
    weights = None if sample_weight is None else np.asarray(sample_weight, dtype=float)
    fold_sets = []
    for r in val_rounds:
        train_mask = rounds < r
        if max_train_rounds is not None:
            prior = np.unique(rounds[train_mask])
            keep = prior[-min(max_train_rounds, len(prior)):]
            train_mask = train_mask & np.isin(rounds, keep)
        X_train = X[train_mask]
        all_nan = np.isnan(X_train).all(axis=0)
        if all_nan.any():
            X_train = X_train.copy()
            X_train[:, all_nan] = 0.0
        fold_weights = None if weights is None else weights[train_mask]
        fold_sets.append((X_train, y[train_mask], fold_weights,
                          X[rounds == r], y[rounds == r]))

    keys = list(TUNED_SEARCH_SPACE)
    combos = list(product(*(TUNED_SEARCH_SPACE[key] for key in keys)))
    fast = tuple(FAST_PARAMS[key] for key in keys)
    rng = np.random.RandomState(random_state)
    sampled = [combo for combo in
               (combos[i] for i in rng.choice(len(combos), size=n_iter, replace=False))
               if combo != fast][:n_iter]
    candidates = [fast] + sampled

    from sklearn.ensemble import HistGradientBoostingRegressor

    def pooled_mae(combo):
        errors = []
        for X_train, y_train, w_train, X_val, y_val in fold_sets:
            model = HistGradientBoostingRegressor(
                categorical_features=categorical_features,
                random_state=random_state,
                loss="absolute_error",
                **dict(zip(keys, combo)),
            )
            if w_train is None:
                model.fit(X_train, y_train)
            else:
                model.fit(X_train, y_train, sample_weight=w_train)
            errors.append(np.abs(model.predict(X_val) - y_val))
        return float(np.concatenate(errors).mean())

    fast_mae = pooled_mae(fast)
    best_params = None
    best_mae = np.inf
    for combo in candidates:
        mae = fast_mae if combo == fast else pooled_mae(combo)
        if mae < best_mae:
            best_mae = mae
            best_params = dict(zip(keys, combo))
    keep_fast = best_mae > fast_mae * (1 - TUNE_MIN_IMPROVEMENT)
    if VERBOSITY >= 2:
        if best_params is None or keep_fast:
            vprint(2, f"  tuner: keeping fast hyperparameters (pooled MAE "
                      f"{fast_mae:.3f}; best found {best_mae:.3f})")
        else:
            vprint(2, f"  tuner: adopting {format_params(best_params)} (pooled MAE "
                      f"{best_mae:.3f} vs fast {fast_mae:.3f})")
    if keep_fast:
        return None
    return best_params


def tune_classifier(X, y, rounds, categorical_features=None,
                    n_iter=TUNE_N_ITER, random_state=TUNE_RANDOM_STATE,
                    max_splits=None, max_train_rounds=None,
                    sample_weight=None):
    """Classifier twin of tune_hyperparameters: search TUNED_SEARCH_SPACE
    for the combination with the lowest pooled cross-validated log loss on
    one model's training set (same rolling folds, same seeded candidate
    sampling, same minimum-improvement rule and fast-values fallback, and
    the same optional most-recent-rounds `max_splits` / `max_train_rounds`
    restrictions and per-fold `sample_weight` recency decay). Folds whose
    training share contains a single class are skipped — a classifier
    cannot be fit on them; when no fold is usable every candidate ties at
    infinity and None (fast values) is returned.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    rounds = np.asarray(rounds)
    unique = np.unique(rounds)
    if max_splits is not None:
        val_rounds = unique[-min(max_splits, len(unique) - 1):]
    elif TUNE_MAX_SPLITS is None:
        val_rounds = unique[1::TUNE_STRIDE]
    else:
        val_rounds = unique[-min(TUNE_MAX_SPLITS, len(unique) - 1):]
    if len(val_rounds) == 0:
        return None
    weights = None if sample_weight is None else np.asarray(sample_weight, dtype=float)
    fold_sets = []
    for r in val_rounds:
        train_mask = rounds < r
        if max_train_rounds is not None:
            prior = np.unique(rounds[train_mask])
            keep = prior[-min(max_train_rounds, len(prior)):]
            train_mask = train_mask & np.isin(rounds, keep)
        X_train = X[train_mask]
        all_nan = np.isnan(X_train).all(axis=0)
        if all_nan.any():
            X_train = X_train.copy()
            X_train[:, all_nan] = 0.0
        fold_weights = None if weights is None else weights[train_mask]
        fold_sets.append((X_train, y[train_mask], fold_weights,
                          X[rounds == r], y[rounds == r]))

    keys = list(TUNED_SEARCH_SPACE)
    combos = list(product(*(TUNED_SEARCH_SPACE[key] for key in keys)))
    fast = tuple(CLASSIFIER_FAST_PARAMS[key] for key in keys)
    rng = np.random.RandomState(random_state)
    sampled = [combo for combo in
               (combos[i] for i in rng.choice(len(combos), size=n_iter, replace=False))
               if combo != fast][:n_iter]
    candidates = [fast] + sampled

    from sklearn.ensemble import HistGradientBoostingClassifier

    def pooled_log_loss(combo):
        losses = []
        for X_train, y_train, w_train, X_val, y_val in fold_sets:
            if np.unique(y_train).size < 2:
                continue
            model = HistGradientBoostingClassifier(
                categorical_features=categorical_features,
                random_state=random_state,
                **dict(zip(keys, combo)),
            )
            if w_train is None:
                model.fit(X_train, y_train)
            else:
                model.fit(X_train, y_train, sample_weight=w_train)
            proba = model.predict_proba(X_val)[:, 1]
            proba = np.clip(proba, 1e-6, 1 - 1e-6)
            losses.append(-(y_val * np.log(proba) + (1 - y_val) * np.log(1 - proba)))
        if not losses:
            return np.inf
        return float(np.concatenate(losses).mean())

    fast_loss = pooled_log_loss(fast)
    best_params = None
    best_loss = np.inf
    for combo in candidates:
        loss = fast_loss if combo == fast else pooled_log_loss(combo)
        if loss < best_loss:
            best_loss = loss
            best_params = dict(zip(keys, combo))
    keep_fast = best_loss > fast_loss * (1 - TUNE_MIN_IMPROVEMENT)
    if VERBOSITY >= 2 and np.isfinite(fast_loss) and np.isfinite(best_loss):
        if best_params is None or keep_fast:
            vprint(2, f"  tuner: keeping fast hyperparameters (pooled log loss "
                      f"{fast_loss:.3f}; best found {best_loss:.3f})")
        else:
            vprint(2, f"  tuner: adopting {format_params(best_params)} "
                      f"(pooled log loss {best_loss:.3f} vs fast {fast_loss:.3f})")
    if keep_fast:
        return None
    return best_params


def format_params(params: Mapping[str, object] | None) -> str:
    """Compact one-line rendering of a hyperparameter dict for reports."""
    if not params:
        return ""
    return ", ".join(f"{key}={value}" for key, value in params.items())


# --- fitted-model cache -------------------------------------------------------

#: Where previously fitted models live (cache/models, beside the fastf1
#: cache; gitignored, ephemeral on the hosted app). Content-addressed: the
#: file name is the sha256 of everything that determines the fitted model
#: (_model_cache_key), so the cache needs no invalidation logic — different
#: data, features, hyperparameter sources or sklearn versions simply
#: produce different keys. Safe to delete at any time; pruned by size
#: (oldest entries first).
MODEL_CACHE_DIR = CACHE_DIR / "models"

#: Whether identical fits reuse the cached model (default) or retrain from
#: scratch; toggled with the shared --no-model-cache CLI flag
#: (add_model_cache_args / apply_model_cache). The web app keeps it on.
MODEL_CACHE = True

#: Once the cache holds more than this, the oldest entries are evicted
#: (fits simply retrain on demand after an eviction).
MODEL_CACHE_MAX_BYTES = 512 * 1024 * 1024


def set_model_cache(enabled):
    global MODEL_CACHE
    MODEL_CACHE = bool(enabled)


def add_model_cache_args(parser):
    """The --no-model-cache flag shared by the pipeline CLIs; call
    apply_model_cache(args) right after parse_args."""
    parser.add_argument("--no-model-cache", dest="model_cache",
                        action="store_false",
                        help="retrain every model from scratch instead of reusing "
                             "identical previously fitted models from cache/models")


def apply_model_cache(args):
    set_model_cache(getattr(args, "model_cache", True))


def _model_cache_key(tag, X, target, rounds, profile, categorical, classifier,
                     tune_max_splits=None, tune_max_train_rounds=None,
                     sample_weight=None):
    """sha256 over everything that determines the fitted model: the exact
    bytes of the arrays it is fit on, the tag naming the pipeline lane, the
    profile, the estimator kind, the categorical column indices, the
    hyperparameter sources, the optional per-call tuner window bounds and
    recency sample weights, and the sklearn version."""
    import sklearn
    h = hashlib.sha256()
    h.update(f"sklearn={sklearn.__version__}".encode())
    h.update(f"|tag={tag}|profile={profile}|classifier={classifier}".encode())
    h.update(f"|random_state={MODEL_RANDOM_STATE}|categorical={categorical}".encode())
    fast_params = CLASSIFIER_FAST_PARAMS if classifier else FAST_PARAMS
    tune_config = (TUNE_N_ITER, TUNE_STRIDE, TUNE_MAX_SPLITS,
                   TUNE_MIN_IMPROVEMENT, TUNE_RANDOM_STATE)
    h.update(f"|params={sorted(fast_params.items())}".encode())
    h.update(f"|search={sorted(TUNED_SEARCH_SPACE.items())}".encode())
    h.update(f"|tune={tune_config}".encode())
    if tune_max_splits is not None:
        h.update(f"|tune_max_splits={tune_max_splits}".encode())
    if tune_max_train_rounds is not None:
        h.update(f"|tune_max_train_rounds={tune_max_train_rounds}".encode())
    if sample_weight is not None:
        h.update(b"|sample_weight=")
        h.update(np.ascontiguousarray(np.asarray(sample_weight, dtype=float)).tobytes())
    for array in (X, target, rounds):
        h.update(b"|")
        h.update(np.ascontiguousarray(np.asarray(array)).tobytes())
    return h.hexdigest()


def _load_cached_model(key):
    """The cache entry for `key`, or None when the cache is off, the entry
    is missing or it cannot be loaded (corrupt file, pickle from an
    incompatible environment) — a miss never fails a run, it just retrains."""
    if not MODEL_CACHE:
        return None
    try:
        entry = joblib.load(MODEL_CACHE_DIR / f"{key}.joblib")
    except Exception:
        return None
    if isinstance(entry, dict) and "model" in entry and "tuned" in entry:
        return entry
    return None


def _store_cached_model(key, entry):
    """Persist one fitted-model entry; an unwritable cache directory is
    ignored (this fit simply reruns next time) — the cache must never fail
    a run. The write goes to a per-process temp file renamed into place, so
    concurrent runs cannot observe a half-written model."""
    if not MODEL_CACHE:
        return
    try:
        MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = MODEL_CACHE_DIR / f"{key}.tmp{os.getpid()}"
        joblib.dump(entry, tmp)
        os.replace(tmp, MODEL_CACHE_DIR / f"{key}.joblib")
        _prune_model_cache()
    except Exception:
        vprint(2, "  model cache: entry could not be saved; this fit will rerun")


def _prune_model_cache():
    """Evict the oldest entries until the cache is back under
    MODEL_CACHE_MAX_BYTES."""
    try:
        files = sorted(MODEL_CACHE_DIR.glob("*.joblib"),
                       key=lambda path: path.stat().st_mtime)
        total = sum(path.stat().st_size for path in files)
        for path in files:
            if total <= MODEL_CACHE_MAX_BYTES:
                break
            total -= path.stat().st_size
            path.unlink()
    except OSError:
        pass


def train_or_load(tag, X, target, rounds, *, profile="fast",
                  categorical_features=None, classifier=False,
                  tune_max_splits=None, tune_max_train_rounds=None,
                  sample_weight=None):
    """Fit one model — or reuse the identical model fitted by a previous
    run. The single choke point every pipeline fit goes through: the only
    place models are tuned, created and fitted. Returns
    (model, tuned hyperparameters).

    The fitted-model cache stores the fitted model together with the tuned
    hyperparameters, so an identical re-run skips the whole tune-and-fit
    cycle and returns exactly the model a fresh fit would have produced
    (the pipelines are seeded and deterministic); the optimized profile
    benefits most, because its hyperparameter search is part of what gets
    skipped. Any change to the data, the features, the profile, the model
    constants or the sample weights produces a new key and retrains (see
    _model_cache_key).

    tag        names the model for the cache and the -v log, e.g.
               "race:gain", "grid:direct", "championship:drivers:remaining"
               or "extras:pole" — belt-and-braces on top of the arrays, and
               the label shown on a cache hit
    X, target  the exact arrays handed to fit
    rounds     the fold array handed to the tuner; part of the key even
               under the fast profile
    profile    "fast" or "optimized"
    categorical_features  indices of the categorical columns in X
    classifier selects the milestone pipeline's classifier twins of the
               factory and tuner
    tune_max_splits  optional per-call tuner fold restriction (most-recent
               rounds, one fold each); part of the cache key when set
    tune_max_train_rounds  optional per-call bound on each fold's training
               set (most-recent rounds before its validation round); part
               of the cache key when set
    sample_weight  optional per-row fit weights (the pipelines pass the
               recency_sample_weights decay); part of the key when set, and
               handed to the tuner so its folds train like the final fit
    """
    if profile not in MODEL_PROFILES:
        raise ValueError(f"unknown model profile: {profile!r}")
    categorical = list(categorical_features) if categorical_features else []
    key = _model_cache_key(tag, X, target, rounds, profile, categorical, classifier,
                           tune_max_splits, tune_max_train_rounds, sample_weight)
    entry = _load_cached_model(key)
    if entry is not None:
        vprint(2, f"  model cache: reusing fitted {tag} model")
        return entry["model"], entry["tuned"]
    tuned = None
    if profile == "optimized":
        tuner = tune_classifier if classifier else tune_hyperparameters
        tuned = tuner(X, target, rounds, categorical_features=categorical or None,
                      max_splits=tune_max_splits,
                      max_train_rounds=tune_max_train_rounds,
                      sample_weight=sample_weight)
    model = (make_classifier(categorical, profile, tuned) if classifier
             else make_model(categorical, profile, tuned))
    if sample_weight is None:
        model.fit(X, target)
    else:
        model.fit(X, target, sample_weight=np.asarray(sample_weight, dtype=float))
    _store_cached_model(key, {"model": model, "tuned": tuned})
    return model, tuned


def rank_corr(a: ArrayLike, b: ArrayLike) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    if np.std(ra) == 0 or np.std(rb) == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def blend_scores(primary: ArrayLike, secondary: ArrayLike) -> np.ndarray:
    """Element-wise NaN-aware mean of two model lanes' raw projections — the
    blended lane's score. The two lanes must already be aligned row for row
    (pass aligned arrays, not differently-indexed Series). A missing value in
    one lane (its anchor is unavailable for that row) leaves the other lane's
    projection; both missing yields NaN, which the callers' rank/sort then
    relegates deterministically."""
    stacked = pd.DataFrame({"a": np.asarray(primary, dtype=float),
                            "b": np.asarray(secondary, dtype=float)})
    return stacked.mean(axis=1).to_numpy()


def importance_scores(model: HistGradientBoostingRegressor, feature_names: Sequence[str],
                      X: ArrayLike, target: ArrayLike, n_repeats: int = 5) -> pd.DataFrame:
    """Permutation importance (MAE increase when shuffled) as a DataFrame,
    ordered like the CLI report (descending importance)."""
    from sklearn.inspection import permutation_importance
    result = permutation_importance(
        model, X, target,
        scoring="neg_mean_absolute_error",
        n_repeats=n_repeats,
        random_state=42,
    )
    order = np.argsort(result.importances_mean)[::-1]
    return pd.DataFrame({
        "feature": [feature_names[i] for i in order],
        "importance": result.importances_mean[order],
        "std": result.importances_std[order],
    })


def importance_report(model: HistGradientBoostingRegressor, feature_names: Sequence[str],
                      X: ArrayLike, target: ArrayLike, label: str,
                      width: int = 24) -> None:
    print(f"\nFeature importance ({label} model, permutation, increase in MAE when shuffled):")
    for row in importance_scores(model, feature_names, X, target).itertuples():
        spread = f" ±{row.std:.3f}" if VERBOSITY >= 2 else ""
        print(f"  {row.feature:<{width}} {row.importance:+.3f}{spread}")
