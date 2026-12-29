# Graph Report - Formula1RaceAndGridPredictor  (2026-12-28)

## Corpus Check
- 57 files · ~119,848 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 32 of 102 files seen (31%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1460 nodes · 3302 edges · 87 communities (71 shown, 16 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 208 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `724d8d20`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- Architecture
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
- numpy
- DataFrame
- compare.py
- pandas
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- make_classifier
- backtest_records
- predict_race.py
- predict_extras.py
- predict_custom_race.py
- bench.py
- _synthetic_training_set
- test_grid_pipeline.py
- AGENTS.md
- RateLimitExceededError
- webapp_common.py
- export_predictions.py
- _fit_lightness
- wait-on-limit
- sys
- importance_scores
- graphify — Codebase Knowledge Graph
- with
- _loader_frame
- f1_common.py
- vprint
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_practice_mirror.py
- compare.py
- argparse
- test_verbosity_flags_map_to_levels
- format_params
- export
- test_train_seasons.py
- steps
- on
- backtest_records
- build_features
- get_prices
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- fastf1
- load_training_seasons
- fetch_pyodide.py
- predict_championship.py
- build_snapshots
- main
- TODO / Ideas
- conftest.py
- teammate_value
- test_custom_race_pipeline.py
- Pipeline architecture
- bundled
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others
- subprocess
- _collect_failing
- _recheck
- training_rounds
- Running the project

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 83 edges
2. `h()` - 56 edges
3. `td()` - 25 edges
4. `vprint()` - 22 edges
5. `driverTag()` - 21 edges
6. `main()` - 20 edges
7. `table()` - 20 edges
8. `th()` - 20 edges
9. `_seasons()` - 19 edges
10. `train_or_load()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Architecture` --references--> `DataNotLoadedError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `fastf1 gotchas` --references--> `DataNotLoadedError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `fastf1 gotchas` --references--> `ErgastError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `fastf1 gotchas` --references--> `RateLimitExceededError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (87 total, 16 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.08
Nodes (19): backtest_records(), backtest_report(), blend_drivers(), calculate_constructor_fantasy_points(), canonical_team(), collect_season(), final_predictions(), final_report() (+11 more)

### Community 1 - "Architecture"
Cohesion: 0.12
Nodes (10): Architecture, _bundled_team_colors(), driver_md(), drivers_md(), expand_team_aliases(), position_css(), probability_chart(), ranked_bars_chart() (+2 more)

### Community 2 - "pytest"
Cohesion: 0.22
Nodes (10): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_first_round_runs_on_the_previous_season() (+2 more)

### Community 3 - "_schedule_row"
Cohesion: 0.16
Nodes (13): _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load(), test_collect_season_stops_soft_on_the_rate_limit() (+5 more)

### Community 4 - "common.js"
Cohesion: 0.08
Nodes (115): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+107 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.12
Nodes (16): add_upcoming_round(), anchor_value(), backtest_records(), blend_frames(), blend_record(), final_predictions(), final_report(), load_upcoming_round() (+8 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.15
Nodes (13): Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License, Model profiles (+5 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.05
Nodes (13): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), _schedule(), test_bundled_team_colors_are_not_looked_up_again() (+5 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.11
Nodes (14): capture_stdout(), _update_element(), write(), write_raw(), entrants_assumed(), get_schedule(), load_season(), prepare_features() (+6 more)

### Community 16 - "numpy"
Cohesion: 0.22
Nodes (5): backtest_report(), train_model(), usable_features(), backtest_report(), usable_features()

### Community 17 - "DataFrame"
Cohesion: 0.16
Nodes (10): clean_practice_laps(), collect_season(), completed_rounds(), _keep_cached_columns(), mirror_practice_laps(), practice_features(), _practice_frame(), practice_session_frame() (+2 more)

### Community 18 - "compare.py"
Cohesion: 0.18
Nodes (10): fastf1 gotchas, collect_year(), fill_missing_practice(), main(), missing_rounds(), recent_rounds(), refresh_team_colors(), required_columns() (+2 more)

### Community 19 - "pandas"
Cohesion: 0.17
Nodes (14): best_quali_seconds(), DataNotLoadedError, pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), race_lap_facts(), load_completed_round() (+6 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.08
Nodes (5): _quali_results(), test_best_quali_seconds(), test_blend_scores_is_the_nan_aware_mean(), test_model_cache_flags_map_to_enabled_state(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.16
Nodes (9): _keys(), _script(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_offer_the_training_seasons(), test_pages_share_the_navigation(), test_podium_points_match_the_pipeline(), test_schema_version_matches_the_export() (+1 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.12
Nodes (11): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exported_custom_race_runs_on_its_own(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export() (+3 more)

### Community 24 - "backtest_records"
Cohesion: 0.15
Nodes (9): backtest_records(), baseline_projection(), blend_projection(), final_predictions(), final_report(), predict_snapshot(), _rank_frame(), train_model() (+1 more)

### Community 25 - "predict_race.py"
Cohesion: 0.11
Nodes (22): opener_pending(), previous_season_data(), session_utc(), utc_now(), opener_ready(), practice_done_by(), resolve_target(), add_upcoming_round() (+14 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.10
Nodes (20): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), collect_season(), final_report(), _finished_like() (+12 more)

### Community 27 - "predict_custom_race.py"
Cohesion: 0.09
Nodes (16): backtest_records(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data() (+8 more)

### Community 28 - "bench.py"
Cohesion: 0.24
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 32 - "RateLimitExceededError"
Cohesion: 0.25
Nodes (4): ErgastError, RateLimitExceededError, RequestException, _boom()

### Community 33 - "webapp_common.py"
Cohesion: 0.07
Nodes (19): bold_row_style(), bundled_years(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), model_profile_input() (+11 more)

### Community 34 - "export_predictions.py"
Cohesion: 0.05
Nodes (39): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_by_seasons(), add() (+31 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.09
Nodes (12): Tests, Web app verification, fresh_modules(), _stamp(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart() (+4 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 42 - "importance_scores"
Cohesion: 0.18
Nodes (6): importance_report(), importance_scores(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 43 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.29
Nodes (6): _loader_frame(), _penalised(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_skips_rounds_without_classified_results(), _empty()

### Community 46 - "f1_common.py"
Cohesion: 0.08
Nodes (8): circuit_type_id(), _load_cached_model(), _model_cache_key(), normalise_event(), _prune_model_cache(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 47 - "vprint"
Cohesion: 0.11
Nodes (14): What the Graph Captures, blend_scores(), rank_corr(), recency_sample_weights(), round_fit_options(), _store_cached_model(), train_or_load(), vprint() (+6 more)

### Community 49 - "test_practice_mirror.py"
Cohesion: 0.15
Nodes (9): _Response, _serve(), _Session, test_event_names_are_quoted(), test_fallback_equals_the_features_collected_from_fastf1(), test_fastf1_laps_win_and_sessions_are_loaded_once(), test_mirror_only_never_loads_from_fastf1(), test_missing_or_broken_files_mean_no_data() (+1 more)

### Community 50 - "compare.py"
Cohesion: 0.20
Nodes (7): load(), main(), make_train_model(), paired(), patched(), report(), run()

### Community 51 - "argparse"
Cohesion: 0.26
Nodes (9): add_model_cache_args(), add_train_seasons_args(), add_verbosity_args(), apply_model_cache(), apply_verbosity(), setup(), main(), main() (+1 more)

### Community 53 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "test_train_seasons.py"
Cohesion: 0.14
Nodes (9): _open_season(), _season(), test_a_renamed_team_keeps_one_id(), test_export_of_a_season_opener(), test_export_opens_the_season_on_its_first_weekend(), test_pooled_rounds_share_ids_and_never_leak(), test_round_one_needs_the_previous_season(), test_the_opener_is_ready_during_its_weekend() (+1 more)

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "backtest_records"
Cohesion: 0.20
Nodes (7): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), _train_rounds_count()

### Community 60 - "build_features"
Cohesion: 0.17
Nodes (6): build_features(), calculate_driver_fantasy_points(), history_pool(), is_finished_like(), _prequali_note(), resolve_target()

### Community 61 - "get_prices"
Cohesion: 0.18
Nodes (6): get_prices(), load_price_table(), _official_constructor_price(), _official_gamedays(), official_price_snapshot(), _read_json()

### Community 63 - "env"
Cohesion: 0.33
Nodes (6): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, TOKEN, WRANGLER_SEND_METRICS, env

### Community 64 - "deploy"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, deploy

### Community 65 - "custom-worker.js"
Cohesion: 0.83
Nodes (3): download(), prepare(), step()

### Community 66 - "full_season"
Cohesion: 0.19
Nodes (7): full_season(), upcoming(), _full_weekend(), season(), upcoming(), test_the_new_season_replaces_the_old_after_its_first_race(), _weekend()

### Community 67 - "fastf1"
Cohesion: 0.22
Nodes (6): load_upcoming_round_prequali(), merge_practice(), _merge_weekend_features(), practice_entrants(), sprint_quali_features(), sprint_race_features()

### Community 68 - "load_training_seasons"
Cohesion: 0.24
Nodes (6): bundled_season_years(), complete_season_years(), completed_season_rounds(), load_training_seasons(), schedule_loader(), read_season_csv()

### Community 69 - "fetch_pyodide.py"
Cohesion: 0.27
Nodes (3): fetch(), main(), package_files()

### Community 70 - "predict_championship.py"
Cohesion: 0.29
Nodes (6): backtest_report(), _finished_like(), _first_correct(), _rate(), _season_points(), sprint_points_map()

### Community 71 - "build_snapshots"
Cohesion: 0.22
Nodes (5): build_features(), build_snapshots(), _driver_snapshots(), _team_rounds(), _team_snapshots()

### Community 72 - "main"
Cohesion: 0.24
Nodes (5): collect_season(), load_feature_seasons(), main(), resolve_target(), season_is_complete()

### Community 73 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 74 - "conftest.py"
Cohesion: 0.28
Nodes (3): _isolated_model_cache(), _no_history_pool(), _no_remembered_practice()

### Community 75 - "teammate_value"
Cohesion: 0.22
Nodes (4): teammate_value(), trains_on_both(), build_features(), previous_season()

### Community 76 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 77 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 82 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 83 - "_recheck"
Cohesion: 0.40
Nodes (3): _recheck(), test_collect_season_keeps_saved_rows_when_the_recheck_fails(), test_collect_season_rechecks_saved_rounds()

### Community 85 - "Running the project"
Cohesion: 0.50
Nodes (4): CLI pipelines, Predictions site, Running the project, Streamlit app

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `capture_stdout`, `DataFrame`, `pandas`, `backtest_records`, `predict_race.py`, `predict_extras.py`, `predict_custom_race.py`, `AGENTS.md`, `webapp_common.py`, `export_predictions.py`, `_fit_lightness`, `f1_common.py`, `vprint`, `argparse`, `format_params`, `backtest_records`, `build_features`, `fetch_pyodide.py`, `build_snapshots`, `main`, `training_rounds`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0786308973172988 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.11578947368421053 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `vprint` to `predict_fantasy.py`, `Architecture`, `_fit_lightness`, `predict_grid.py`, `Formula 1 Race & Grid Predictor`, `f1_common.py`, `numpy`, `make_classifier`, `backtest_records`, `predict_custom_race.py`, `AGENTS.md`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Should `common.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07796825396825396 - nodes in this community are weakly interconnected._