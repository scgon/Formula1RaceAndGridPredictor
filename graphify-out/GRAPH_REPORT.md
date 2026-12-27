# Graph Report - Formula1RaceAndGridPredictor  (2026-12-26)

## Corpus Check
- 44 files · ~93,048 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 77 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1112 nodes · 2234 edges · 58 communities (42 shown, 16 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 158 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5826f134`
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
- bench.py
- predict_race.py
- warn_missing_practice
- backtest_records
- load_training_seasons
- fastf1 gotchas
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- fastf1
- predict_championship.py
- style_driver_team_columns
- vprint
- Architecture
- teammate_value
- Architecture
- build_snapshots
- main
- _collect_failing
- driver_md
- predict_extras.py
- circuit_type_id
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- _store_cached_model
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- _merge_weekend_features
- _isolated_model_cache
- worker.js
- train_or_load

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
- `Tests` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Tests` --references--> `required_columns()`  [INFERRED]
  AGENTS.md → scripts/refresh_data.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `What the Graph Captures` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (58 total, 16 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "streamlit"
Cohesion: 0.08
Nodes (14): bold_row_style(), bundled_years(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), model_profile_input() (+6 more)

### Community 2 - "pytest"
Cohesion: 0.15
Nodes (12): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season() (+4 more)

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (17): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+9 more)

### Community 4 - "test_export_predictions.py"
Cohesion: 0.16
Nodes (6): season(), upcoming(), _strict_load(), test_exports_latest_and_next(), test_failed_run_keeps_the_previous_export(), _weekend()

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "pandas"
Cohesion: 0.15
Nodes (17): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+9 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.07
Nodes (24): Build / Update, Commands, Corpus Coverage, Determinism, Environment, Fast Path (Existing Graph), File layout, graphify (+16 more)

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
Cohesion: 0.05
Nodes (27): add_verbosity_args(), blend_scores(), importance_report(), importance_scores(), make_model(), rank_corr(), importance_frame(), backtest_records() (+19 more)

### Community 17 - "test_data_bundle.py"
Cohesion: 0.18
Nodes (9): race_lap_facts(), _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again() (+1 more)

### Community 19 - "race.js"
Cohesion: 0.19
Nodes (30): build(), byPosition(), color(), describe(), driverTag(), EXPLAIN, FEATURES, follow() (+22 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "bench.py"
Cohesion: 0.22
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 22 - "predict_race.py"
Cohesion: 0.05
Nodes (38): What the Graph Captures, setup(), add_upcoming_round(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features() (+30 more)

### Community 24 - "backtest_records"
Cohesion: 0.17
Nodes (8): backtest_records(), baseline_projection(), blend_projection(), final_predictions(), predict_snapshot(), _rank_frame(), train_model(), usable_features()

### Community 25 - "load_training_seasons"
Cohesion: 0.24
Nodes (6): bundled_season_years(), complete_season_years(), completed_season_rounds(), load_training_seasons(), schedule_loader(), read_season_csv()

### Community 26 - "fastf1 gotchas"
Cohesion: 0.27
Nodes (5): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 27 - "f1_common.py"
Cohesion: 0.10
Nodes (11): apply_model_cache(), apply_verbosity(), canonical_team(), set_model_cache(), set_verbosity(), collect_year(), main(), missing_rounds() (+3 more)

### Community 28 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "fastf1"
Cohesion: 0.18
Nodes (11): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), load_upcoming_round_prequali(), _merge_weekend_features(), practice_entrants() (+3 more)

### Community 32 - "predict_championship.py"
Cohesion: 0.29
Nodes (6): backtest_report(), _finished_like(), _first_correct(), _rate(), _season_points(), sprint_points_map()

### Community 33 - "style_driver_team_columns"
Cohesion: 0.40
Nodes (3): style_driver_team_columns(), team_by_driver(), team_css()

### Community 34 - "vprint"
Cohesion: 0.20
Nodes (5): format_params(), tune_classifier(), tune_hyperparameters(), vprint(), final_report()

### Community 38 - "Architecture"
Cohesion: 0.12
Nodes (9): Tests, _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color(), _relative_luminance() (+1 more)

### Community 39 - "teammate_value"
Cohesion: 0.19
Nodes (5): clean_practice_laps(), collect_season(), practice_features(), practice_session_frame(), teammate_value()

### Community 40 - "Architecture"
Cohesion: 0.10
Nodes (17): Architecture, add_model_cache_args(), completed_rounds(), recency_sample_weights(), season_team_colors(), session_utc(), utc_now(), is_sprint_weekend() (+9 more)

### Community 42 - "build_snapshots"
Cohesion: 0.22
Nodes (5): build_features(), build_snapshots(), _driver_snapshots(), _team_rounds(), _team_snapshots()

### Community 43 - "main"
Cohesion: 0.24
Nodes (5): collect_season(), load_feature_seasons(), main(), resolve_target(), season_is_complete()

### Community 44 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 46 - "predict_extras.py"
Cohesion: 0.08
Nodes (23): actual_drivers(), add_championship_columns(), backtest_records(), backtest_report(), baseline_pick(), build_features(), champion_history(), _champion_history_frame() (+15 more)

### Community 53 - "_merge_weekend_features"
Cohesion: 0.50
Nodes (3): _merge_weekend_features(), sprint_quali_features(), sprint_race_features()

### Community 59 - "train_or_load"
Cohesion: 0.06
Nodes (28): _load_cached_model(), make_classifier(), _model_cache_key(), train_or_load(), make_classifier(), 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`) (+20 more)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `test_data_bundle.py`, `predict_race.py`, `backtest_records`, `fastf1 gotchas`, `f1_common.py`, `team_colors`, `fastf1`, `style_driver_team_columns`, `vprint`, `Architecture`, `build_snapshots`, `main`, `driver_md`, `predict_extras.py`, `circuit_type_id`, `train_or_load`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 73 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05331510594668489 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `vprint`, `Architecture`, `pandas`, `Architecture`, `predict_extras.py`, `predict_custom_race.py`, `_store_cached_model`, `predict_race.py`, `backtest_records`, `f1_common.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.07899159663865546 - nodes in this community are weakly interconnected._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.11688311688311688 - nodes in this community are weakly interconnected._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.05128205128205128 - nodes in this community are weakly interconnected._