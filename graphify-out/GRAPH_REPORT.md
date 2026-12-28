# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 53 files · ~107,504 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 31 of 94 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1291 nodes · 2822 edges · 67 communities (54 shown, 13 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 180 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2ae63f57`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- pytest
- _schedule_row
- common.js
- refresh-data.yml
- predict_grid.py
- test_race_pipeline.py
- test_extras_pipeline.py
- Formula 1 Race & Grid Predictor
- pytest
- test_championship_pipeline.py
- test_webapp_common.py
- opencode
- test_fantasy_pipeline.py
- capture_stdout
- predict_custom_race.py
- pandas
- pathlib
- session_utc
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- f1_common.py
- predict_championship.py
- predict_race.py
- predict_extras.py
- fetch_pyodide.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- export_predictions.py
- test_data_bundle.py
- webapp_common.py
- bench.py
- Architecture
- wait-on-limit
- _loader_frame
- AGENTS.md
- TODO / Ideas
- with
- graphify — Codebase Knowledge Graph
- DataFrame
- test_custom_race_pipeline.py
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- Pipeline architecture
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- test_cli_smoke.py
- export
- Exception
- steps
- on
- fresh_modules
- vprint
- Running the project
- format_params
- worker.js
- env
- deploy
- custom-worker.js

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 76 edges
2. `h()` - 41 edges
3. `td()` - 23 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `_seasons()` - 19 edges
7. `driverTag()` - 19 edges
8. `main()` - 18 edges
9. `table()` - 18 edges
10. `th()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Determinism` --references--> `make_model()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `fetch()`  [INFERRED]
  AGENTS.md → scripts/fetch_pyodide.py
- `Tests` --references--> `optimize_team()`  [INFERRED]
  AGENTS.md → pipelines/predict_fantasy.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Tests` --references--> `readable_color()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py

## Import Cycles
- None detected.

## Communities (67 total, 13 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (31): canonical_team(), backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team() (+23 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.25
Nodes (9): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round() (+1 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.09
Nodes (85): KINDS, MODELS, number(), pointsTable(), record(), standings(), titlePicks(), whole() (+77 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.08
Nodes (27): importance_report(), importance_scores(), make_model(), importance_frame(), importance_frame(), anchor_value(), backtest_records(), backtest_report() (+19 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.17
Nodes (12): Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License, Overview (+4 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.14
Nodes (12): capture_stdout(), _update_element(), write(), write_raw(), get_schedule(), load_season(), prepare_features(), resolve_target() (+4 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.11
Nodes (15): backtest_report(), blend_frames(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season() (+7 more)

### Community 17 - "pandas"
Cohesion: 0.14
Nodes (17): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), load_upcoming_round_prequali(), _merge_weekend_features(), practice_entrants() (+9 more)

### Community 19 - "session_utc"
Cohesion: 0.17
Nodes (9): session_utc(), teammate_value(), utc_now(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), season_complete() (+1 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.15
Nodes (8): _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_share_the_navigation(), test_schema_version_matches_the_export(), test_worker_uses_the_pyodide_that_is_downloaded()

### Community 22 - "test_export_predictions.py"
Cohesion: 0.07
Nodes (18): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+10 more)

### Community 23 - "f1_common.py"
Cohesion: 0.06
Nodes (23): Tests, apply_model_cache(), apply_verbosity(), circuit_type_id(), _load_cached_model(), make_classifier(), _model_cache_key(), normalise_event() (+15 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "predict_race.py"
Cohesion: 0.12
Nodes (16): What the Graph Captures, add_model_cache_args(), add_verbosity_args(), setup(), add_upcoming_round(), backtest_report(), build_features(), collect_season() (+8 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.08
Nodes (23): actual_drivers(), add_championship_columns(), backtest_records(), backtest_report(), baseline_pick(), build_features(), champion_history(), _champion_history_frame() (+15 more)

### Community 27 - "fetch_pyodide.py"
Cohesion: 0.25
Nodes (3): fetch(), main(), package_files()

### Community 28 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "export_predictions.py"
Cohesion: 0.07
Nodes (32): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_championship(), export_custom() (+24 more)

### Community 32 - "test_data_bundle.py"
Cohesion: 0.18
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 33 - "webapp_common.py"
Cohesion: 0.09
Nodes (10): bold_row_style(), bundled_years(), completed_round_numbers(), model_profile_input(), on_community_cloud(), _parse_hex(), _relative_luminance(), season_inputs() (+2 more)

### Community 34 - "bench.py"
Cohesion: 0.22
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 38 - "Architecture"
Cohesion: 0.09
Nodes (15): Architecture, history_pool(), _contrast(), driver_md(), drivers_md(), _fit_lightness(), position_css(), predicted_order_chart() (+7 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 42 - "AGENTS.md"
Cohesion: 0.25
Nodes (7): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo

### Community 43 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 46 - "DataFrame"
Cohesion: 0.20
Nodes (7): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), season_team_colors(), collect_season()

### Community 47 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 49 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "Exception"
Cohesion: 0.21
Nodes (6): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, TargetUnavailable

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 59 - "vprint"
Cohesion: 0.10
Nodes (14): blend_scores(), rank_corr(), recency_sample_weights(), vprint(), backtest_records(), blend_record(), backtest_records(), blend_frames() (+6 more)

### Community 60 - "Running the project"
Cohesion: 0.50
Nodes (4): CLI pipelines, Predictions site, Running the project, Streamlit app

### Community 61 - "format_params"
Cohesion: 0.22
Nodes (4): format_params(), tune_classifier(), tune_hyperparameters(), final_report()

### Community 63 - "env"
Cohesion: 0.33
Nodes (6): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, TOKEN, WRANGLER_SEND_METRICS, env

### Community 64 - "deploy"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, deploy

### Community 65 - "custom-worker.js"
Cohesion: 0.83
Nodes (3): download(), prepare(), step()

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `pandas`, `session_utc`, `f1_common.py`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `fetch_pyodide.py`, `team_colors`, `webapp_common.py`, `AGENTS.md`, `DataFrame`, `Exception`, `fresh_modules`, `vprint`, `format_params`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 75 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 75 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05251141552511415 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `f1_common.py` to `predict_fantasy.py`, `Architecture`, `predict_grid.py`, `predict_custom_race.py`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `vprint`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `Pipeline architecture`, `TODO / Ideas`, `Running the project`, `f1_common.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._