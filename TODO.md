# TODO / Ideas

## Modeling

- [ ] **Weather features** — air/track temp and rainfall from fastf1 `session.weather_data` for quali and race. Wet sessions are where the models most likely mispredict; also worth a "session was wet" flag as a training feature on past rounds.
- [ ] **Prediction uncertainty** — quantile variants of the models (`HistGradientBoostingRegressor(loss="quantile")`); show a P10–P90 predicted range per driver in the app instead of a single position. A cheaper alternative: conformal intervals from the rolling backtest residuals.
- [ ] **Retirement-aware race predictions** — condition the position models on the extras pipeline's first-DNF classifier and reliability features: for example, sample likely retirements and re-rank the survivors instead of leaving retirees at their timing positions.
- [ ] **Cross-season training (race/grid pipelines)** — pre-train on previous seasons (with a year/era adjustment) so the first backtest rounds aren't stuck near the baseline order. Carry prior-season driver histories into the feature frames too, so experienced drivers do not look like debutants early in a season. The championship and custom-race pipelines already train across seasons; the order pipelines are still single-season.
- [ ] **Learned ensemble weights** — replace the fixed 50/50 gain-or-anchor/direct blend with weights learned from strictly out-of-fold backtest predictions. Compare against the simple average to make sure the extra flexibility earns its keep.
- [ ] **Monotonic constraints** — `HistGradientBoosting` accepts `monotonic_cst`: a worse grid slot should never improve the predicted finish, worse quali form never help. Cheap to try against the current unconstrained fits.
- [ ] **Safety-car / red-flag conditions** — per-round flag for SC/VSC/red-flag incidents (derivable from `status`); chaos races are where the models most likely mispredict.
- [ ] **Calibrated milestone probabilities** — the extras classifiers currently expose raw `predict_proba` scores. Fit a strictly walk-forward sigmoid or isotonic calibrator, report Brier score and log loss alongside hit rate, and add a reliability plot to check whether a 70% pick really wins about 70% of the time.
- [ ] **Backtest confidence and significance** — bootstrap rounds (or use paired per-round differences) to put intervals around MAE, rank correlation and hit-rate improvements over the baselines. This would make small-sample gains, especially for sprint milestones, easier to distinguish from luck.

## Data / features

- [ ] Tyre & stint features from practice — compounds used, stint lengths, long-run pace.
- [ ] Telemetry-derived features — top speed / sector-time deltas from practice laps (fastf1 telemetry).
- [ ] Pit-stop / strategy features for the race pipeline (stop counts, pit-lane times).
- [ ] Track-specific driver/team history — career quali/race record at the same circuit (some drivers and teams consistently out- or under-perform their season form at particular tracks).
- [ ] **Backfill the extras bundle** — the extras CSVs only cover 2025–2026 (lap data costs ~25–30 API calls/round); collect 2018–2024 offline with `--wait-on-limit` and bundle them, so the extras backtest spans regulation eras like the race pipeline's does.
- [ ] **Qualifying-segment features** — retain Q1/Q2/Q3 best times, elimination stage and improvement between segments for pre-race models, rather than reducing qualifying to final position and one best lap.
- [ ] **Team development trends** — measure changes in each team's pace relative to the field over rolling windows, not just its results. A sustained midfield jump after an upgrade can be hidden by one unlucky finish.

## Web app

- [ ] **Prediction history** — persist each run's final predictions (e.g. a `predictions/` CSV store committed by the refresh workflow), then compare against actuals later: a "how have we done" page.
- [ ] **Season scoreboard** — model vs baseline podium/pole points across all completed rounds. Partially done: the Podium points / Pole points tables already score both models per round (+15 exact slot, +5 wrong slot) — still open: score the baselines with the same helpers and a dedicated cross-season view.
- [ ] CSV download buttons for the prediction/backtest tables.
- [ ] Predicted-vs-actual movement chart in review mode — a per-driver grid → predicted → actual slope/dumbbell view. The lane diagram already shows predicted vs actual, but its starting-grid lane only appears in prediction mode.
- [ ] Shareable run state — encode the sidebar settings in `st.query_params` so a configured prediction survives a page reload and can be linked.
- [ ] Settings-keyed run cache — keep the last few run bundles in `session_state` (keyed on the settings snapshot) so switching back to previous settings re-renders instantly instead of re-running the pipeline.
- [ ] Colorblind-safe palette option — team colors are the only identity encoding on most tables and charts; offer an accessible fallback palette.
- [ ] **Custom-race page: show the backtest and the importance chart** — the pipeline already computes `backtest_records` and `importance_frame` for the reference season, but the page renders only the predicted order and the podium box. Adding the reference season's rolling backtest (and the model's permutation importance) next to the hypothetical result would show how much the custom grid should be trusted.
- [ ] **Custom-race page: grid editing ergonomics** — the dropdown grid is one widget per position (22 of them); drag-and-drop or a paste-a-grid text box (`VER,PIA,RUS,…`) would make it much faster to try "what if he had started P1".
- [ ] **Custom-race scenario comparison** — save two or more hypothetical grids and show their predicted orders side by side, including each driver's finish delta versus a baseline grid. This would make "what changed?" much easier to see than rerunning one scenario at a time.
- [ ] **Per-driver prediction explanations** — complement global permutation importance with local reason codes for a selected driver (for example, grid position helped while recent team form hurt), using held-out feature perturbations rather than training-set attributions.
- [ ] **Backtest explorer** — filter per-round results by model lane, circuit type, sprint weekend and season, and summarize the selected slice. This would reveal where a lane wins instead of relying only on season-wide averages.

## Engineering

- [ ] **Notebook sync** — generate the notebooks from the pipeline modules (or make them thin wrappers importing `pipelines/`) to end the manual cell-by-cell sync. The extras pipeline has no inline notebook at all.
- [ ] **Tests for the custom-race pipeline** — `pipelines/predict_custom_race.py` is covered by the CLI `--help` smoke test only: add `tests/test_custom_race_pipeline.py` (grid replacement, duplicate/missing drivers, the all-NaN `usable_features` guard, the circuit-alias normalization, a small end-to-end train+predict cycle) and a permanent AppTest for `webapp/page_custom_race.py` (it must click an autofill button before the run button — the page refuses to run with an empty grid).
- [ ] Parallelize the backtest across rounds (folds are independent) with joblib.
- [ ] Lint/format setup (ruff) + pre-commit hooks.
- [ ] Notify on refresh-data failures — the 6-hour scheduled workflow keeps the hosted app fed; GitHub's default failure emails are easy to miss, so add an explicit notify step or a stale-data banner in the app.
- [ ] **Round-level ingestion validation** — check for duplicate drivers, missing entrants, impossible positions, inconsistent driver/team pairs and truncated rounds as data is collected. Warn or quarantine the affected round before it contaminates feature history; the current bundle tests mostly validate stored schemas after the fact.
- [ ] **Golden-output regression tests** — check a tiny deterministic pipeline fixture into the suite and compare ranked predictions and backtest summaries against it. This would automate part of the manual CLI parity diff used to catch unintended model changes.
- [ ] **Cache and runtime observability** — add verbose per-stage timings and fitted-model cache hit/miss counters, with an optional summary after web-app runs. This would show whether slow runs are dominated by downloads, tuning, fitting or rendering.

## Maybe / exploratory

- [ ] Multi-season backtest report (e.g. 2018–2026) to test race/grid feature robustness across regulation eras. The championship pipeline's leave-one-season-out backtest already spans every complete bundled season; the order pipelines' backtests are single-season.
- [ ] Driver championship-position feature (title pressure / consistency signals) — the champion milestone model already uses `champ_standing_before`/`champ_gap_before`; still open for the race/grid pipelines.
- [ ] Penalty-aware grid prediction — announced engine/gearbox drops aren't in any fastf1 feed; a small hand-curated penalty overlay could correct the pre-race grid before the model runs.
- [ ] Learning-to-rank formulation — pairwise/listwise objective on finishing order instead of per-driver regression (e.g. XGBoost `rank:pairwise`), matched to the rank-correlation metric the backtest already reports.
- [ ] Constructors-title milestone — the champion extras model scores the drivers' title only; a team-level twin (labels derivable from the bundled race CSVs) would mirror it for the constructors'.
- [ ] **Residual-based calibration of position models** — turn rolling backtest residuals into per-driver win/podium (and P10–P90 interval) probabilities.
- [ ] **Championship scenario simulator** — simulate the remaining rounds from the race models to produce distributions of final points, title probabilities and possible clinch scenarios. Compare its title probabilities with the champion classifier rather than treating either as ground truth.
- [ ] **Multi-round fantasy planner** — optimize a sequence of transfers and DRS boost choices over several upcoming races under the budget and transfer rules, instead of optimizing each roster in isolation.
