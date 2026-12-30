# Formula 1 Race & Grid Predictor

A Python project that predicts Formula 1 race results, qualifying grids, final championship standings, weekend milestone outcomes, optimal F1 Fantasy lineups, and the outcome of hypothetical races built from a custom qualifying grid, using historical data from fastf1 and machine learning models built with scikit-learn.

[![Tests](https://github.com/scgon/Formula1RaceAndGridPredictor/actions/workflows/tests.yml/badge.svg)](https://github.com/scgon/Formula1RaceAndGridPredictor/actions/workflows/tests.yml)
[![Cloudflare deploy](https://img.shields.io/github/deployments/scgon/Formula1RaceAndGridPredictor/cloudflare?label=Cloudflare%20deploy)](https://github.com/scgon/Formula1RaceAndGridPredictor/deployments)

Predictions site: https://f1-predictions.scgon.workers.dev (updated every six hours)

Live app: https://formula1predictions.streamlit.app (run any season, round and model setting yourself)

## Overview

This project combines six independent prediction pipelines with a Streamlit web app:

- Race prediction: predict finishing positions for an upcoming or completed race
- Grid prediction: predict qualifying positions for an upcoming or completed qualifying session
- Championship prediction: project the final drivers' or constructors' championship points table as of any completed round
- Milestone predictions: predict one selected target per run, such as pole sitter, race winner, race podium (top-three finish), first retirement, fastest lap, sprint pole, sprint winner, or championship winner
- F1 Fantasy optimizer: predict driver fantasy points, then optimize five drivers, two constructors, and a DRS booster under a budget cap
- Custom race prediction: design a hypothetical race from a qualifying order you supply and predict how it would have finished

The app and the CLI both use the same shared data-loading and training logic, so results stay consistent across interfaces.

## Important project files

```text
.
├── app.py                          # Streamlit entry point
├── pipelines/
│   ├── f1_common.py               # shared data loading, feature building, tuning, reports
│   ├── predict_race.py            # race pipeline
│   ├── retirements.py             # retirement odds for the race pipeline
│   ├── win_odds.py                # odds of winning for the race pipeline
│   ├── predict_grid.py            # qualifying/grid pipeline
│   ├── predict_championship.py    # championship standings pipeline
│   ├── milestone_odds.py          # the models behind the milestones
│   ├── predict_extras.py          # milestone pipeline
│   ├── predict_fantasy.py         # fantasy scoring, prediction and lineup optimizer
│   ├── predict_custom_race.py     # hypothetical race from a user-supplied grid
│   └── ...
├── webapp/
│   ├── _bootstrap.py              # stale-module guard for live code pulls
│   ├── page_home.py               # home page
│   ├── page_race.py               # race prediction page
│   ├── page_quali.py              # qualifying prediction page
│   ├── page_championship.py       # championship prediction page
│   ├── page_extras.py             # milestone prediction page
│   ├── page_fantasy.py            # fantasy lineup optimizer page
│   ├── page_custom_race.py        # custom (hypothetical) race page
│   └── webapp_common.py           # app glue, logging, tables, charts, run wrappers
├── notebooks/
│   ├── race_predictions.ipynb     # interactive race pipeline notebook
│   ├── grid_predictions.ipynb     # interactive qualifying pipeline notebook
│   └── championship_predictions.ipynb  # interactive championship pipeline notebook
├── scripts/
│   ├── refresh_data.py            # refresh tracked season CSVs
│   ├── export_predictions.py      # export the predictions for the static site
│   └── fetch_pyodide.py           # download the Python runtime of its custom race page
├── site/                          # static predictions site (plain HTML/CSS/JS)
├── tests/                         # pytest suite (unit, data schema, smoke, AppTest)
├── .github/workflows/
│   ├── refresh-data.yml           # scheduled CSV refresh + static site export and deploy
│   ├── tests.yml                  # CI: runs the test suite on pushes and PRs
│   └── opencode.yml               # optional /oc or /opencode comment workflow
├── data/                          # bundled season CSVs and team_colors.csv
├── cache/                         # fastf1 session cache (gitignored)
├── graphify-out/                  # committed codebase knowledge graph (graph.json + report + viz)
├── requirements.txt               # project dependencies
├── requirements-dev.txt           # test dependencies (pytest)
├── pytest.ini                     # pytest configuration (testpaths, slow marker)
├── AGENTS.md                      # environment and project operational notes
├── TODO.md                        # planned enhancements / future work
├── LICENSE                        # MIT license
└── README.md
```

## Data and caching model

The project uses fastf1 historical data plus a local cache layer:

- `data/*.csv` contains tracked season data bundled with the repo
- `data/team_colors.csv` contains tracked per-season team colors used first by
  the web app, so cold containers can render team-colored tables and charts
  without downloading a race session
- `cache/` stores downloaded fastf1 session data for faster future runs
- `cache/models/` stores fitted models keyed by a hash of their training
  data + hyperparameters + sklearn version, so an identical re-run (same
  settings, same data) reuses the previously fitted model instead of
  retraining. Safe to delete at any time; `--no-model-cache` opts out
- `scripts/refresh_data.py` regenerates or updates bundled CSVs when needed. It
  fetches the rounds of the last 14 days again, to pick up post-race penalties
- Practice laps that F1's live-timing archive does not give out without a login
  come from [TracingInsights](https://github.com/TracingInsights) (Apache-2.0)
- The GitHub workflow in `.github/workflows/refresh-data.yml` refreshes the bundled data on a schedule and on code pushes, then exports the predictions and publishes the static site. It comments on a merged pull request once it is live, and when a deploy fails
- The web app re-fetches the small event schedule at most every 12 hours rather
  than pinning it for the process lifetime. If a refresh fails, it serves the
  last good schedule and retries on a later rerun.

The championship and custom-race pipelines read the bundled race CSVs only —
the championship pipeline derives sprint points from them and the custom-race
pipeline designs a race from them, so neither ever downloads a session of its
own.

This matters because fastf1 has a hard rate limit for uncached API calls. The project treats rate-limit exhaustion as a soft stop: fetched rounds are saved, and the next run resumes from where it left off. The data refresh flow is designed to avoid cold-start bulk downloads from a live app container.

## Codebase knowledge graph

The repository ships a prebuilt [graphify](https://pypi.org/project/graphifyy/)
knowledge graph of its own source in `graphify-out/` — every module, function
and call edge, clustered into communities. It is committed, so it is available
without building anything:

```bash
pip install graphifyy

graphify query "How does the fitted-model cache work?"      # cross-module context
graphify path "train_or_load" "predict_custom_race" --undirected
graphify explain "custom_predictions"                       # one node + its neighbours
graphify affected "train_or_load"                           # what depends on it
graphify god-nodes --top 10                                 # the architectural hubs
```

It answers "who calls this?", "what breaks if I change it?" and "how do these
modules connect?" in one call — much faster than grepping through the whole
repo. After changing code, refresh it with `graphify update .` (incremental,
no API key needed) and commit the updated `graphify-out/`.

`graphify-out/GRAPH_REPORT.md` is a plain-language architecture report and
`graphify-out/graph.html` an interactive map — both are worth opening when you
are new to the project. See [AGENTS.md](AGENTS.md#graphify--codebase-knowledge-graph)
for the full workflow.

## Requirements

- Python 3.10+ (tested on Python 3.14; CI runs the suite on 3.12 and 3.14)
- Dependencies from `requirements.txt`
- Test dependencies from `requirements-dev.txt` (only needed to run the test suite)

Install:

```bash
git clone https://github.com/scgon/Formula1RaceAndGridPredictor.git
cd Formula1RaceAndGridPredictor
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On macOS/Linux, the project also works well with a conda/miniconda environment. The repo's operational notes assume the interpreter from Homebrew Miniconda, but any valid Python environment with the dependencies installed is fine.

## Running the project

### Streamlit app

From the repo root:

```bash
python -m streamlit run app.py
```

The app has seven pages:

- Home: next race, data status, methodology overview
- Race prediction: finish prediction and backtest analysis
- Qualifying prediction: grid prediction and backtest analysis
- Championship prediction: projected final points table for drivers or constructors
- Milestones & extras: pick one milestone model and review driver probabilities
- Fantasy optimizer: select the highest-scoring legal roster under the budget cap
- Custom race: build a hypothetical race from your own qualifying order and see how it would finish

### Predictions site

The static site in `site/` shows every pipeline's predictions for each race of this season and the previous one, chosen from the lists in the header. Its custom race page runs the same Python pipeline in your browser. To view it locally:

```bash
python scripts/export_predictions.py   # predictions and data -> site/data/
python scripts/fetch_pyodide.py        # Python for the custom race page (~40 MB) -> site/pyodide/
python -m http.server 8765 --bind 127.0.0.1 --directory site
```

### CLI pipelines

All pipeline commands should be run with `-u` so output is unbuffered and long runs do not look stalled.

```bash
# Race prediction for the next race (or direct model only before qualifying)
python -u pipelines/predict_race.py --next

# Qualifying prediction for the next qualifying session
python -u pipelines/predict_grid.py --next

# Final championship table projection (drivers by default; add --championship constructors)
python -u pipelines/predict_championship.py
python -u pipelines/predict_championship.py --championship constructors

# Retro-forecast: project a completed season's standings as of an earlier round
python -u pipelines/predict_championship.py --season 2025 --predict-round 10

# Backtest the most recent seasons only (the backtest is the slow part)
python -u pipelines/predict_championship.py --first-backtest-season 2023

# Milestone model for the next target round
python -u pipelines/predict_extras.py --next
python -u pipelines/predict_extras.py --next --milestone winner

# Championship winner prediction for the current season
python -u pipelines/predict_extras.py --next --milestone champion

# Optimal fantasy roster for the next race (default $100M cap)
python -u pipelines/predict_fantasy.py --next
python -u pipelines/predict_fantasy.py --season 2025 --predict-round 12 --budget 100

# Hypothetical race: the season's last bundled round with its real grid
python -u pipelines/predict_custom_race.py

# Hypothetical race: a specific round, with your own qualifying order
# (the order must list every driver of that round exactly once)
python -u pipelines/predict_custom_race.py --season 2025 --round 5 \
    --grid "VER,PIA,RUS,LEC,ANT,SAI,HAM,TSU,GAS,NOR,ALB,LAW,ALO,HAD,BEA,STR,DOO,HUL,OCO,BOR"

# Hypothetical race with a renamed circuit label and the optimized profile
python -u pipelines/predict_custom_race.py --season 2026 --round 10 \
    --circuit "Mexico City Grand Prix" --model optimized

# Specific season and round
python -u pipelines/predict_race.py --season 2025 --predict-round 12
python -u pipelines/predict_grid.py --season 2025 --predict-round 12
python -u pipelines/predict_extras.py --season 2025 --predict-round 12 --milestone first_dnf

# Use the optimized model profile (slower, usually better fit)
python -u pipelines/predict_race.py --next --model optimized

# Force a re-download of season data
python -u pipelines/predict_race.py --refresh
```

Common flags:

```text
--season YEAR
--predict-round N
--next
--championship {drivers,constructors}   # championship pipeline
--first-backtest-season YEAR            # championship backtest scope (default: auto)
--milestone {pole,winner,podium,first_dnf,fastest_lap,sprint_pole,sprint_win,champion}
--budget MILLIONS                       # fantasy salary cap (default: 100)
--model {fast,optimized}              # not the milestones
--models {both,gain,direct,blend}      # race pipeline
--models {both,anchor,direct,blend}    # grid pipeline
--models {both,remaining,direct,blend} # championship pipeline
--models {both,delta,direct,blend}     # fantasy pipeline
--train-seasons {auto,one,both}         # race and grid pipelines, see below
--retirement-odds {on,off}              # race pipeline, see its section below
--refresh
--min-train-rounds N
--no-model-cache
-q, --quiet
-v, --verbose
```

`--train-seasons` chooses what the race and grid models learn from: `one` uses only the season's rounds before the predicted one, `both` adds the whole previous season. `auto` (default) uses both for qualifying, and for the race only up to round 6. The previous season is what makes round 1 predictable. The web app has the same choice in its sidebar (*Training seasons*), the static site as a *Trained on* switch.

The custom-race pipeline has its own small flag set (it never downloads a
session and always trains both models):

```text
--season YEAR
--round N                # round to predict (default: the season's last bundled round)
--circuit NAME           # circuit label (default: the round's event name)
--grid "VER,PIA,..."     # qualifying order as driver codes (default: the round's real grid)
--min-train-rounds N
--model {fast,optimized}              # not the milestones
--no-model-cache
-q, --quiet
-v, --verbose
```

The `--grid` order must name **every driver of the target round exactly
once** — a duplicate or a missing driver is rejected with a clear error.

## Pipeline architecture

### 1) Race pipeline (`pipelines/predict_race.py`)

This pipeline predicts race finishing positions.

Key behavior:

- Uses two models: gain vs direct
- A third **blended** prediction — the element-wise mean of both models' projected finishes, re-ranked — is computed whenever both models train (no fit of its own); `--models blend` reports it alone
- Base comparison is grid order
- Allows for retirements by default (`--retirement-odds on`): the models learn only from drivers who reached the flag, and the order is each driver's average finish over simulated races in which cars can retire. Every driver also gets a win chance, a podium chance, a likely range of finishes and the odds of retiring. The win chances are fitted on who won every bundled race before (`pipelines/win_odds.py`), from the grid, the gap to pole and recent form, or before qualifying from recent form alone. `off` predicts the order without any of it
- Supports three target modes:
  - post: review a completed round
  - pre: predict after qualifying when grid is known
  - prequali: predict before qualifying; the direct model runs alone because there is no grid to anchor the gain model to (so there is no blend either)
- Trains with rolling historical backtests and reports MAE, podium hit rate, rank correlation, etc.

Over the 93 races of 2023 to 2026, retirement odds brought the blended model's average miss from 3.27 to 3.17 places, with an improvement in every season (small in 2026). Compare them yourself with `python -u experiments/retirement_odds/compare.py`.

It is designed to work even when qualifying has not happened yet: the prequali mode uses practice and season-form data without a grid.

### 2) Grid pipeline (`pipelines/predict_grid.py`)

This pipeline predicts qualifying positions.

Key behavior:

- Uses anchor vs direct models
- A third **blended** prediction — the element-wise mean of both models' projected scores, re-ranked — is computed whenever both models train (no fit of its own); `--models blend` reports it alone
- Base comparison is last-quali persistence
- Each input may push a prediction one way only (monotonic constraints): a slower practice lap or worse form can't be learned as an advantage
- Uses FP1/FP2 pace as the core set, with FP3 and sprint-race results included when available
- Supports regular pre-quali predictions even though some features are still NaN before those sessions occur

### 3) Championship pipeline (`pipelines/predict_championship.py`)

This pipeline projects the final championship points table — drivers' or constructors', selected with `--championship` — as of any completed round.

Key behavior:

- Uses two models: remaining-points (final − points so far) vs direct (absolute final total); both are compared against a naive run-rate baseline (current points + season-average per round × remaining rounds)
- A third **blended** projection — the element-wise mean of both models' projected final totals, re-ranked — is computed whenever both models train (no fit of its own); `--models blend` reports it alone
- A snapshot at round N includes round N itself — it is the championship state as of the end of that round, exactly what a live forecast sees
- A mid-season snapshot cannot know its own season's final points, so the models train across seasons: every training row's target is an entrant's final points of a complete earlier season (`data/season_*.csv`; the target season never trains its own forecast)
- The backtest is leave-one-season-out: every complete bundled season is forecast after each of its rounds, each forecast trained only on earlier complete seasons; a season's final round is skipped because there is nothing left to forecast
- `--first-backtest-season YEAR` scopes the backtest to that season and later; the default (auto) forecasts every complete bundled season that has an earlier complete season to train on — the earliest bundled season is never forecast because its forecasts would have no training pool. The setting scopes the evaluation only: the final forecast always trains on every complete earlier season
- Sprint points are derived from the stored sprint finishing positions using the era's scheme (none before 2021, 3-2-1 in 2021, 8-…-1 from 2022), reproducing the official standings of every bundled season
- `--predict-round` retro-forecasts: project a completed season's standings as of an earlier round and compare against the actual final table; for a season in progress the projection is live, anchored at the last completed round

### 4) Milestone pipeline (`pipelines/predict_extras.py`)

This pipeline predicts one milestone at a time, chosen with `--milestone`.

Supported milestones:

- pole
- winner
- podium
- first_dnf
- fastest_lap
- sprint_pole
- sprint_win
- champion

Each milestone has its own small model (`pipelines/milestone_odds.py`). It scores the drivers of a session against each other, so their chances add up to one winner, and learns from every bundled season since 2018. The final prediction is the driver with the best chance. A podium has three right answers, so that model names its three best drivers and is scored by how many of them finished on the podium, against the top three in qualifying scored the same way.

The pipeline stores its own season CSVs (`data/extras_season_*.csv`) because race-lap data and retirement/fastest-lap definitions are not part of the two main season bundles.

Those files are bundled from 2018. For a season without one, the milestones are derived from the race and qualifying files.

The championship model is the one season-level target: it plays out the races left from the standings before the round (points including the era's sprint points) and each driver's recent points. It can also predict before qualifying runs (the standings already exist). Its naive baseline is the current championship leader.

How often the pick was right in 2023-2026, seasons that had no part in designing the models:

| Milestone | Rounds | Model | Naive rule | Chance given to the pick |
| --- | --- | --- | --- | --- |
| Pole | 93 | 33% | 31% | 39% |
| Winner | 93 | 65% | 60% | 57% |
| Podium (drivers right) | 93 | 67% | 64% | 65% |
| First retirement | 83 | 6% | 8% | 8% |
| Fastest lap | 86 | 26% | 29% | 30% |
| Sprint pole | 24 | 33% | 33% | 42% |
| Sprint winner | 24 | 67% | 67% | 59% |
| Champion (from round 6) | 73 | 81% | 79% | 89% |

None of these differences is larger than luck could explain: the naive rules are hard to beat, and who retires first is close to a draw. What the models add is a chance for every driver. `python experiments/milestone_models/compare.py` measures it again in about ten seconds.

### 5) Fantasy optimizer (`pipelines/predict_fantasy.py`)

The fantasy pipeline predicts each driver's expected official F1 Fantasy score for a target weekend, derives constructor projections from those driver scores, and solves the roster problem exactly. The recommended team contains **five drivers, two distinct constructors, and one DRS booster** (the booster doubles the selected driver's points). Every candidate roster is enumerated and scored, so the chosen lineup is globally optimal under the configured hard budget cap rather than a greedy points-per-million heuristic. If the cap cannot fit the minimum roster, the pipeline fails clearly instead of returning an illegal over-budget team.

The delta model predicts deviation from each driver's prior season form; the direct model predicts absolute fantasy points. Both use shifted driver/team form, practice pace, qualifying/grid information, sprint results when available, points, and DNF rate. Team aggregates are calculated at team-round granularity before shifting, preventing the second driver in a round from seeing current-round information. For the current season, prices are fetched from the official public F1 Fantasy game-day feed (`fantasy.formula1.com/feeds/drivers/...`) for the selected target round, including transfer-aware active-driver handling and constructor-name aliases. `data/fantasy_prices.csv` is retained as an offline fallback, followed by bounded performance-based estimates only for assets missing from both sources. Rolling backtests compare the model lineup with a season-form baseline and the hindsight-optimal dream lineup.

Whenever both lanes train, the element-wise mean of their driver projections is optimized as a third **blended** lineup (no fit of its own) and scored in parallel — under the default `--models both` it is reported alongside the direct model's recommendation, and `--models blend` makes the blended lineup the recommendation itself.

### 6) Custom race pipeline (`pipelines/predict_custom_race.py`)

This pipeline predicts a **hypothetical** race: you design the starting grid and the model says how that race would have ended. Like the championship pipeline it reads no live session at all — everything comes from the bundled `data/season_*.csv` files.

Key behavior:

- The custom race is anchored on a real round of a reference season — only the **grid** is replaced. The round's circuit, driver roster and season context are the real ones.
- The round's own rows are *replaced* by the custom ones (not added to), so neither the form features nor the circuit feature can see the race the custom grid stands in for.
- Training uses every race *before* that round: all earlier bundled seasons plus the reference season's earlier rounds. The custom grid is therefore scored out of sample, exactly like the rolling backtest.
- Only pre-race information is used: the grid, driver and team form, points so far, and circuit history. A hypothetical race has no qualifying classification, no practice pace and no sprint result, so the race pipeline's quali-gap/practice/sprint features are deliberately excluded.
- Two models mirror the race pipeline: **gain** (positions gained relative to the custom grid) and **direct** (absolute finishing position). The grid order itself is the baseline.
- Circuit names are normalized with an alias table (`Brazilian`→`São Paulo`, `Mexican`→`Mexico City`, `Sakhir`→`Bahrain`, `70th Anniversary`→`British`, `Styrian`→`Austrian`, `Tuscan`→`Italian`), so a driver's history at a circuit is not split across the eras it was renamed in.
- The rolling backtest of the reference season is printed first, so you can see how the model behaves on that season's real grids before trusting the hypothetical one.
- The optimized profile's hyperparameter search is bounded (4 splits / 40 training rounds) because the training pool spans every earlier season.

## Model profiles

The project supports two model profiles:

- `fast` — fixed hyperparameters, quick and deterministic
- `optimized` — randomized tuning over a seeded search space before fitting each final model

For the race and grid models, tuning minimizes pooled MAE across rolling validation folds. For the championship pipeline, tuning minimizes pooled MAE over leave-one-season-out folds (the fold key is the season year). The milestone models have nothing to tune, so that pipeline has no profile. The custom-race model minimizes pooled MAE like the race pipeline, but with a bounded search window (4 splits, 40 training rounds) because its training pool spans every earlier season.

The fast profile is the default. The optimized profile is slower but often yields better backtest performance. When no candidate beats the fast defaults clearly, the model falls back to the fast hyperparameters.

The models are built with `HistGradientBoostingRegressor`, except the milestones' (small softmax models in NumPy), and the project keeps the fit deterministic with a fixed `random_state` and stable data ordering.

Every other model is fit through `f1_common.train_or_load`, which reuses an identical previously fitted model from `cache/models/` instead of retraining — the optimized profile benefits most, since its per-fit hyperparameter search is skipped too. The models are seeded and deterministic, so a cache hit returns exactly the model a fresh fit would have produced; any change to the data, features or model constants changes the cache key and retrains. Pass `--no-model-cache` to retrain from scratch.

## Feature sets and project logic

Race features include items such as:

- grid position and grid delta to pole
- team and driver form
- practice metrics and relevant session data
- sprint qualifying and sprint race information when available
- championship points and season rolling trends

Grid features include:

- FP1/FP2 pace
- optional FP3 and sprint-race data once those sessions exist
- previous qualifying performance
- driver/team form and points

Championship pipeline features (drivers; a reduced set without the driver-specific columns applies to constructors):

- points so far, scoring rate (season and last-3-rounds) and the run-rate projection itself
- standings position, gap to the leader, leader points, rounds done/remaining
- finish and quali-gap form, best finish, wins, podiums, retirement record
- team points, team pace and team reliability (on driver rows)
- stable driver and team identity codes, learned from past seasons

Milestone features vary by target:

- pole and sprint pole: FP1/FP2 pace and recent qualifying, the driver's and the team's; pole also the best FP3 lap, once that session has run
- race winner / podium / fastest lap: grid, gap to pole and recent races, the driver's and the team's
- first retirement: the race pipeline's retirement odds
- sprint winner: the winner's inputs, from the sprint's own qualifying
- championship model: title points, races left and recent points
- fantasy model: shifted driver/team fantasy scoring form, practice and qualifying pace, sprint results, points, and DNF rate; the optimizer enforces five drivers, two constructors, and one DRS booster under the cap

Custom race features are the pre-race subset a hypothetical grid can carry:

- the custom grid slot and the team's identity
- driver form (last finish, three-round rolling average, season average) and team form
- driver and team points so far
- circuit history: the driver's and the team's average finish at that circuit before, across all bundled seasons

The project is careful about unsupported/NaN feature columns: if a training split has a column with all NaN values, the training logic drops it rather than crashing, which is critical for early-round training and for pre-session predictions.

## Web app behavior

The Streamlit app is built around the same pipeline logic used by the CLI, so predictions remain aligned.

Pages:

- Home
- Race prediction
- Qualifying prediction
- Championship prediction
- Milestones & extras
- Fantasy optimizer
- Custom race

App details:

- Changing sidebar settings does not trigger a run immediately
- The user must press the Run prediction button to execute the pipeline
- Reload season data refreshes cached CSV/session state while showing live progress in the log area
- The app shows live model-training logs for each round and each model
- Review mode sorts by actual result; prediction mode sorts by model prediction
- Driver and team names are color-coded by team, with readable theme-aware contrast adjustments for both dark and light modes
- The extras probability table uses a theme-aware blue heat map; dark mode
  uses a stronger, lighter ramp so probabilities remain readable
- Prediction pages also include feature-importance charts and point-based summaries for podium/pole scoring

The **Custom race** page is the one page with its own controls: it offers a
reference season, a circuit and a model profile in the sidebar, and a grid
builder in the main area — one dropdown per qualifying position, with
duplicate drivers blocked. Two autofill buttons populate the remaining
positions (by championship-points order, or by the circuit's real qualifying
order) and a third clears the grid. The page needs every position filled
before it will run.

The code includes a stale-module guard inside `webapp/_bootstrap.py` to keep the app healthy after a live code pull on Streamlit Community Cloud, where new code can be pulled into an already-running app process without restarting Python.

For repository automation, `.github/workflows/opencode.yml` can run OpenCode
when an issue or pull-request comment starts with, or contains, `/oc` or
`/opencode`. It is read-only with respect to repository contents and requires
the repository's configured `NVIDIA_API_KEY` secret.

## Tests, CI and verification

The test suite is the primary verification tool:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests                 # the whole suite, incl. the slow AppTest runs
python -m pytest tests -m "not slow"   # fast offline subset (~15s)
```

It contains:

- offline unit tests for the shared machinery and the calendar pipelines (race, grid, championship, extras, fantasy), run on synthetic frames (feature-engineering shifts, the all-NaN feature guard, target modes, milestone specs, fantasy scoring and budget optimization, end-to-end train/predict cycles, the fitted-model cache — identical re-runs reuse the fitted model instead of retraining)
- schema checks over the bundled `data/*.csv`, reusing the same required-column definitions as the data-refresh workflow, so a schema change fails here exactly when it would force a season regeneration
- CLI `--help` import smoke tests for all six pipelines
- Streamlit AppTest runs: the homepage renders, plus one full Run per prediction page pinned to the last completed round (marked `slow`; these fetch the small season schedule, so they need network)

The custom-race pipeline is covered by the CLI smoke test only — it has no
unit-test file and no AppTest run yet.

CI (`.github/workflows/tests.yml`) runs the whole suite on pushes and pull requests to main, on a Python 3.12 + 3.14 matrix. Scheduled data-refresh commits use `[skip ci]` and do not trigger it.

Ad-hoc checks, when a quick signal is enough:

A lightweight import smoke test for the CLI entry points is:

```bash
python pipelines/predict_race.py --help
python pipelines/predict_grid.py --help
python pipelines/predict_championship.py --help
python pipelines/predict_extras.py --help
python pipelines/predict_fantasy.py --help
python pipelines/predict_custom_race.py --help
```

A representative AppTest loop for page rendering and button execution (the permanent, round-pinned version lives in `tests/test_webapp_apptest.py`):

```bash
python - <<'PY'
from streamlit.testing.v1 import AppTest

for page, run_key in (
    ("webapp/page_home.py", None),
    ("webapp/page_race.py", "race_run"),
    ("webapp/page_quali.py", "grid_run"),
    ("webapp/page_championship.py", "championship_run"),
    ("webapp/page_extras.py", "extras_run"),
    ("webapp/page_fantasy.py", "fantasy_run"),
):
    at = AppTest.from_file(page, default_timeout=900)
    at.run()
    assert not at.exception and not at.error, page
    if run_key:
        at.sidebar.button(key=run_key).click()
        at.run()
        assert not at.exception and not at.error, page
    print(page, "OK")
PY
```

The loop uses the default auto target. Even right after a qualifying session whose results the provider has not ingested yet, it still renders a prediction: such a round downgrades to a pre-quali-style direct-model run (with a printed note) until the classification is available — run again later for the grid-anchored prediction.

The custom-race page is not part of that loop: it refuses to run until every
qualifying position is filled, so it needs an autofill click first:

```bash
python - <<'PY'
from streamlit.testing.v1 import AppTest

at = AppTest.from_file("webapp/page_custom_race.py", default_timeout=900)
at.run()
at.button(key="custom_autofill_quali").click()
at.run()
at.button(key="custom_race_run").click()
at.run()
assert not at.exception and not at.error
print("webapp/page_custom_race.py OK")
PY
```

Notebook verification:

```bash
python -m nbconvert --to notebook --execute --inplace notebooks/race_predictions.ipynb
python -m nbconvert --to notebook --execute --inplace notebooks/grid_predictions.ipynb
python -m nbconvert --to notebook --execute --inplace notebooks/championship_predictions.ipynb --ExecutePreprocessor.timeout=3600
```

These notebook runs take longer because the backtests and charts execute end-to-end; the championship notebook's leave-one-season-out backtest fits two models per complete-season round in one cell, so it needs the raised per-cell timeout.

## Refresh workflow and operational notes

- A bundled season normally downloads only newly completed rounds
- A brand-new season can still require a full download of many sessions
- The project is intentionally built to keep bundled CSVs current so live web-app users do not hit the API limit on cold starts
- The refresh script updates `data/team_colors.csv` from the latest completed
  round's team colors as a best-effort operation; a failed lookup preserves
  the existing bundled rows
- The refresh script and workflow are designed to handle seasonal schema changes and to resume partial downloads cleanly

Important notes:

- Run with `-u` on CLI jobs
- Do not pipe long jobs through `head`
- For heavy runs under system load, cap threading with `OMP_NUM_THREADS=4`
- The web app runs at the default verbosity level, while CLI jobs support `-q` and `-v`
- Determinism matters: the models are fixed-seed and stable; if metrics change after a code change, the code change affected the model behavior rather than producing random noise

## Future work / backlog

The project includes a `TODO.md` with the active backlog, including ideas such as:

- weather and track-condition features
- prediction uncertainty ranges (quantile models or conformal intervals)
- retirement-aware race predictions (done: `--retirement-odds`)
- cross-season training for the race and grid pipelines (done: the previous season, `--train-seasons`)
- rookie / driver-change handling (done: driver history keyed on three-letter code; rounds-before experience feature)
- circuit-type features (done: 4-way venue clustering with fixed categorical encoding)
- recency-weighted training (done: exponential decay sample_weight with per-pipeline half-lives)
- monotonic constraints (done for qualifying; no clear gain for the race)
- ensembling the gain/anchor and direct models (done: blended lane — mean of both projections, re-ranked)
- safety-car and red-flag conditions
- tyre, telemetry, pit-stop and track-specific history features
- backfilling the extras bundle, so the milestones of earlier seasons need not be derived (done: bundled from 2018)
- prediction history, season scoreboards and CSV downloads in the app
- shareable run state and a settings-keyed run cache
- generating the notebooks from the pipeline modules
- parallelizing the backtest and adding lint/format hooks

The README is intentionally kept current with the codebase; the full backlog is tracked in [TODO.md](TODO.md).

## License

MIT
