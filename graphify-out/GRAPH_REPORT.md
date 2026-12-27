# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 44 files · ~95,774 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 77 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1164 nodes · 2371 edges · 60 communities (41 shown, 19 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 168 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7d15d1ba`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- pytest
- _schedule_row
- test_export_predictions.py
- steps
- pandas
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
- test_data_bundle.py
- pathlib
- race.js
- test_f1_common.py
- fastf1 gotchas
- export_predictions.py
- vprint
- predict_championship.py
- _loader_frame
- add_verbosity_args
- refresh_data.py
- Architecture
- _synthetic_training_set
- test_grid_pipeline.py
- fastf1
- importance_scores
- predict_race.py
- vprint
- webapp_common.py
- session_utc
- team_colors
- test_refresh_data.py
- backtest_records
- fresh_modules
- circuit_type_id
- predict_extras.py
- make_classifier
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_custom_race_pipeline.py
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- model_profile_input
- add_model_cache_args
- canonical_team
- main
- worker.js
- f1_common.py

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 74 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `main()` - 18 edges
6. `train_or_load()` - 18 edges
7. `capture_stdout()` - 16 edges
8. `main()` - 16 edges
9. `main()` - 16 edges
10. `main()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Determinism` --references--> `make_model()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Architecture` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Architecture` --references--> `get_schedule()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py

## Import Cycles
- None detected.

## Communities (60 total, 19 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "streamlit"
Cohesion: 0.11
Nodes (8): bundled_years(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), log_expander(), season_inputs(), target_selectbox(), tuned_params_expander()

### Community 2 - "pytest"
Cohesion: 0.25
Nodes (9): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round() (+1 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "test_export_predictions.py"
Cohesion: 0.08
Nodes (16): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+8 more)

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "pandas"
Cohesion: 0.13
Nodes (18): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+10 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.07
Nodes (20): environment(), grid_order(), run_case(), run_tuning_sample(), _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections() (+12 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.04
Nodes (44): Build / Update, Commands, Corpus Coverage, Determinism, Environment, Fast Path (Existing Graph), File layout, graphify (+36 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.06
Nodes (5): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), test_every_feature_has_a_readable_name(), test_schema_version_matches_the_export(), test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails()

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.13
Nodes (13): capture_stdout(), _update_element(), write(), write_raw(), get_schedule(), load_season(), prepare_features(), resolve_target() (+5 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.10
Nodes (17): backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features(), custom_predictions() (+9 more)

### Community 17 - "test_data_bundle.py"
Cohesion: 0.36
Nodes (6): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data()

### Community 19 - "race.js"
Cohesion: 0.19
Nodes (30): build(), byPosition(), color(), describe(), driverTag(), EXPLAIN, FEATURES, follow() (+22 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "fastf1 gotchas"
Cohesion: 0.21
Nodes (6): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, season_team_colors()

### Community 22 - "export_predictions.py"
Cohesion: 0.07
Nodes (30): backtest_summary(), championship_backtest(), championship_payload(), clean(), driver_rows(), export_championship(), export_extras(), build() (+22 more)

### Community 23 - "vprint"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+24 more)

### Community 25 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 27 - "refresh_data.py"
Cohesion: 0.20
Nodes (7): collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns(), rounds_without_practice(), warn_missing_practice()

### Community 28 - "Architecture"
Cohesion: 0.12
Nodes (10): Architecture, driver_md(), drivers_md(), first_backtest_season_control(), page_link(), position_css(), probability_chart(), ranked_bars_chart() (+2 more)

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "fastf1"
Cohesion: 0.21
Nodes (14): best_quali_seconds(), pole_seconds(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features(), sprint_race_features() (+6 more)

### Community 32 - "importance_scores"
Cohesion: 0.15
Nodes (7): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), importance_frame(), importance_frame(), importance_frame()

### Community 33 - "predict_race.py"
Cohesion: 0.14
Nodes (16): add_upcoming_round(), backtest_report(), blend_frames(), build_features(), collect_season(), final_predictions(), final_report(), load_upcoming_round_checked() (+8 more)

### Community 34 - "vprint"
Cohesion: 0.13
Nodes (9): What the Graph Captures, format_params(), make_model(), setup(), _store_cached_model(), train_or_load(), tune_classifier(), tune_hyperparameters() (+1 more)

### Community 38 - "webapp_common.py"
Cohesion: 0.10
Nodes (13): Tests, bold_row_style(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color() (+5 more)

### Community 39 - "session_utc"
Cohesion: 0.10
Nodes (17): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), session_utc(), teammate_value(), utc_now() (+9 more)

### Community 40 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 43 - "backtest_records"
Cohesion: 0.22
Nodes (6): rank_corr(), backtest_records(), blend_record(), podium_points(), train_model(), usable_features()

### Community 44 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 46 - "predict_extras.py"
Cohesion: 0.11
Nodes (16): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), final_report(), _finished_like(), first_retirements() (+8 more)

### Community 49 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 59 - "f1_common.py"
Cohesion: 0.10
Nodes (8): apply_model_cache(), apply_verbosity(), _load_cached_model(), _model_cache_key(), _prune_model_cache(), set_model_cache(), set_verbosity(), completed_round_numbers()

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `fastf1 gotchas`, `vprint`, `predict_championship.py`, `add_verbosity_args`, `fastf1`, `importance_scores`, `predict_race.py`, `vprint`, `webapp_common.py`, `session_utc`, `team_colors`, `backtest_records`, `fresh_modules`, `circuit_type_id`, `predict_extras.py`, `model_profile_input`, `add_model_cache_args`, `canonical_team`, `f1_common.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 73 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05331510594668489 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `vprint` to `predict_fantasy.py`, `webapp_common.py`, `pandas`, `Formula 1 Race & Grid Predictor`, `backtest_records`, `make_classifier`, `predict_custom_race.py`, `vprint`, `predict_championship.py`, `f1_common.py`, `Architecture`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `Formula 1 Race & Grid Predictor` to `vprint`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._