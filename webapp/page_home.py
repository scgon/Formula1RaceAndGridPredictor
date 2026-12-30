"""Homepage for the F1 Race & Grid Predictor web app."""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "pipelines"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import _bootstrap
_bootstrap.fresh_modules()

import pandas as pd
import streamlit as st

import f1_common
import webapp_common as wc

st.title("Formula 1 Race & Grid Predictor")
st.caption("Machine-learning predictions for F1 race results, qualifying grids, weekend "
           "milestones, championship standings and fantasy lineups, built on "
           "[fastf1](https://github.com/theOehrly/fastf1) data and gradient boosting.")

# --- next race banner -----------------------------------------------------
try:
    schedule = wc.get_schedule(wc.CURRENT_YEAR)
    now = f1_common.utc_now()
    upcoming = None
    for _, row in schedule.iterrows():
        race_utc = f1_common.session_utc(row, "Race")
        if race_utc is not None and race_utc > now:
            upcoming = (row, race_utc)
            break
    if upcoming is not None:
        row, race_utc = upcoming
        days = (race_utc - now).days
        when = f"in {days} day{'s' if days != 1 else ''}" if days >= 0 else "today"
        st.info(f"**Next race:** Round {int(row['RoundNumber'])} — {row['EventName']} "
                f"({row.get('Country', '')}), race on {race_utc:%A %d %B %Y} ({when}, UTC).",
                icon=":material/calendar_month:")
    else:
        st.info(f"The {wc.CURRENT_YEAR} season is over — predictions can be reviewed on past rounds.",
                icon=":material/flag:")
except Exception:
    st.caption("Race calendar unavailable (offline) — predictions still work from cached data.")

# --- the pipelines ---------------------------------------------------------
st.subheader("Six pipelines: race and qualifying order, custom races, championship, milestones, and fantasy")

race_col, grid_col, champ_col, extras_col, fantasy_col = st.columns(5)

with race_col:
    st.markdown("##### :material/sports_score: Race prediction")
    st.markdown(
        "Predicts the **finishing order** of a Grand Prix — after qualifying with both "
        "models, or before it with the direct model alone (no grid to anchor the gain "
        "model to yet).\n\n"
        "- **Gain model** — predicts positions gained/lost vs the grid (finish − grid)\n"
        "- **Direct model** — predicts the absolute finishing position\n"
        "- **Baseline** — simply keeping grid order\n"
    )
    with st.expander("Race features"):
        st.markdown(
            "- Grid position, quali gap to pole, team quali gap\n"
            "- FP1–FP3 pace: best-lap and long-run stint deltas, lap counts\n"
            "- Sprint qualifying & sprint race results (sprint weekends)\n"
            "- Driver form: last finish, 3-race rolling and season average\n"
            "- Team form: 3-race rolling and season average\n"
            "- Championship points (driver & team) before the round\n"
            "- Team identity (categorical)"
        )
    wc.page_link("webapp/page_race.py", label="Open race prediction", icon=":material/sports_score:")

with grid_col:
    st.markdown("##### :material/timer: Qualifying prediction")
    st.markdown(
        "Predicts the **qualifying classification** before it runs.\n\n"
        "- **Anchor model** — predicts the change vs each driver's previous quali result\n"
        "- **Direct model** — predicts the absolute quali position\n"
        "- **Baseline** — repeating the previous qualifying order (persistence)\n"
    )
    with st.expander("Qualifying features"):
        st.markdown(
            "- FP1/FP2 pace, plus FP3 and sprint-race results once they have run\n"
            "- Sprint qualifying position & gap (sprint weekends)\n"
            "- Previous quali result, 3-round and season quali form\n"
            "- Team quali form and championship points\n"
            "- Team identity (categorical)\n\n"
            "Sessions beyond FP1/FP2 are optional: predictions before they run rely on "
            "Friday practice and historical form."
        )
    wc.page_link("webapp/page_quali.py", label="Open qualifying prediction", icon=":material/timer:")

with champ_col:
    st.markdown("##### :material/leaderboard: Championship prediction")
    st.markdown(
        "Projects the **final championship points table** — as of any completed round — "
        "for drivers or constructors.\n\n"
        "- **Remaining-points model** — predicts the points still to be scored, anchored "
        "at the current standings\n"
        "- **Direct model** — predicts the final points total outright\n"
        "- **Baseline** — run-rate extrapolation (current points + average per round × "
        "remaining rounds)\n"
    )
    with st.expander("Championship features"):
        st.markdown(
            "- Points so far, scoring rate (season & last 3 rounds) and the run-rate "
            "projection itself\n"
            "- Standings position, gap to the leader\n"
            "- Finish and quali-gap form, wins, podiums, retirement record\n"
            "- Team points, pace and reliability\n"
            "- Driver and team identity (categorical) — learned from past seasons\n\n"
            "A season's final points are only known once it ends, so models train on "
            "every complete bundled season and are backtested leave-one-season-out; the "
            "forecast season never trains its own forecast."
        )
    wc.page_link("webapp/page_championship.py", label="Open championship prediction",
                 icon=":material/leaderboard:")

with extras_col:
    st.markdown("##### :material/emoji_events: Milestones & extras")
    st.markdown(
        "Eight small classifiers, each predicting one weekend milestone — pick one and "
        "only it runs.\n\n"
        "- **Pole position** — day-before-quali information (FP1/FP2, sprint quali, quali form)\n"
        "- **Race winner** — from the grid, practice pace, sprint results and form\n"
        "- **Race podium** — every driver's percent chance of a top-three finish; the best three are the picks\n"
        "- **First retirement** — adds driver/team reliability history\n"
        "- **Fastest lap** — one-lap pace, race pace and past fastest laps\n"
        "- **Sprint pole / Sprint winner** — Friday practice plus past sprint and quali form (sprint weekends only)\n"
        "- **Championship winner** — every driver's title chance from the standings, form and practice pace\n"
        "- **Baselines** — best quali form, grid P1, the top three in qualifying (podium), most retirements, most fastest laps, sprint pole sitter, points leader\n"
    )
    with st.expander("Milestone models"):
        st.markdown(
            "Each model scores every driver with a probability; the top pick is the "
            "prediction (the top three for the podium, scored by how many finished on it). First-retirement and fastest-lap targets come from race lap "
            "data, so this pipeline keeps its own season files (`extras_season_*.csv`); "
            "the sprint targets are derived from the stored sprint quali and sprint "
            "race results. The championship winner model instead trains on every "
            "bundled *past* season (`season_*.csv`), because a season's champion is "
            "only known once it ends."
        )
    wc.page_link("webapp/page_extras.py", label="Open milestones & extras", icon=":material/emoji_events:")

with fantasy_col:
    st.markdown("##### :material/stars: Fantasy optimizer")
    st.markdown(
        "Predicts expected F1 Fantasy points and selects the globally optimal legal roster.\n\n"
        "- **5 drivers + 2 constructors**\n"
        "- **DRS booster** doubles one driver's score\n"
        "- **Hard budget cap** (default $100M)\n"
        "- Delta and direct points models"
    )
    with st.expander("Fantasy model"):
        st.markdown(
            "Driver and constructor projections use shifted fantasy scoring form, practice pace, "
            "qualifying/grid data, sprint results, points and DNF rate. The optimizer enumerates "
            "legal rosters rather than greedily selecting points-per-million."
        )
    wc.page_link("webapp/page_fantasy.py", label="Open fantasy optimizer", icon=":material/stars:")

st.divider()
st.subheader(":material/tune: Custom race predictor")
st.markdown(
    "Design a hypothetical race by selecting a reference season, circuit and complete "
    "qualifying order. The custom model predicts the finishing positions using the supplied "
    "grid plus historical driver, team and circuit form; it does not require a live session."
)
wc.page_link("webapp/page_custom_race.py", label="Open custom race predictor", icon=":material/tune:")

st.divider()

# --- methodology -----------------------------------------------------------
st.subheader("How models are evaluated")
st.markdown(
    "Every pipeline runs a **rolling backtest**: for each completed round (or season, for "
    "the championship pipeline — leave-one-season-out, each past season forecast using "
    "only earlier complete seasons), the models are retrained on earlier data only, then "
    "predict. Reported metrics: mean absolute error (positions or points), podium/champion "
    "hit rate and rank correlation — always compared against the naive baseline. "
    "Models are `HistGradientBoostingRegressor` (the order pipelines) or "
    "`HistGradientBoostingClassifier` (the milestone classifiers) with a fixed seed: "
    "identical data gives identical predictions.\n\n"
    "Each prediction page offers two **model profiles**: *Fast* (fixed hyperparameters, "
    "quickest run) and *Optimized* (every model tunes its hyperparameters by minimizing "
    "cross-validated error — MAE for the order models, log loss for the milestone "
    "classifiers — on the data it trains on; usually better, but a slower run). "
    "*Optimized* is only offered when the app runs locally — the hosted deployment "
    "disables it to keep runs quick."
)

# --- cached data status ----------------------------------------------------
st.subheader("Cached data")
rows = []
for kind, pattern, target in (("Race", "season_*.csv", "finish"),
                              ("Qualifying", "quali_season_*.csv", "quali_pos"),
                              ("Extras", "extras_season_*.csv", "finish")):
    for path in sorted(f1_common.DATA_DIR.glob(pattern)):
        try:
            df = pd.read_csv(path)
            rows.append({
                "Pipeline": kind,
                "Season": path.stem.split("_")[-1],
                "Rounds": df["round"].nunique(),
                "Records": len(df),
                "Last updated": pd.Timestamp(path.stat().st_mtime, unit="s").strftime("%Y-%m-%d %H:%M"),
            })
        except Exception:
            continue
if rows:
    st.table(pd.DataFrame(rows))
    st.caption("Season CSVs are bundled with the app and kept current by a scheduled job; "
               "the fastf1 session cache lives in `cache/` (not tracked). "
               "Each prediction page has a *Reload season data* button to pick up newly completed rounds.")
else:
    st.warning("No season data cached yet — run either prediction page once to download it.")

with st.expander("Prefer the command line?"):
    st.markdown(
        "All pipelines also run as command-line scripts. See the "
        "[GitHub README](https://github.com/scgon/Formula1RaceAndGridPredictor#quick-start-cli) "
        "for setup, dependencies and the full list of flags. This hosted app runs on a free "
        "shared cloud container — if it feels throttled or hits rate limits, running the "
        "project locally (`python -m streamlit run app.py`) is faster and avoids them."
    )
