# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 44 files · ~95,536 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 77 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1162 nodes · 2366 edges · 59 communities (45 shown, 14 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 168 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c71844e6`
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
- export_predictions.py
- vprint
- predict_championship.py
- Any
- main
- f1_common.py
- Architecture
- _synthetic_training_set
- test_grid_pipeline.py
- fastf1
- importance_scores
- predict_race.py
- vprint
- webapp_common.py
- teammate_value
- session_utc
- get_prices
- backtest_records
- _collect_failing
- load_upcoming_round_prequali
- predict_extras.py
- recency_sample_weights
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_custom_race_pipeline.py
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- test_cli_smoke.py
- datetime
- apply_verbosity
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
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `What the Graph Captures` --references--> `setup()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `What the Graph Captures` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (59 total, 14 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.10
Nodes (13): backtest_records(), blend_drivers(), calculate_constructor_fantasy_points(), final_predictions(), history_pool(), load_upcoming_round(), optimize_team(), predict_constructors_from_drivers() (+5 more)

### Community 1 - "streamlit"
Cohesion: 0.08
Nodes (11): bundled_years(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), model_profile_input(), on_community_cloud() (+3 more)

### Community 2 - "pytest"
Cohesion: 0.26
Nodes (8): _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round(), test_race_page_full_run_on_a_completed_round()

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (17): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+9 more)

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
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.08
Nodes (21): Build / Update, Commands, Corpus Coverage, Determinism, Environment, Fast Path (Existing Graph), File layout, graphify (+13 more)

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
Cohesion: 0.09
Nodes (18): rank_corr(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features() (+10 more)

### Community 17 - "test_data_bundle.py"
Cohesion: 0.14
Nodes (10): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported() (+2 more)

### Community 18 - "pathlib"
Cohesion: 0.09
Nodes (4): Web app verification, fresh_modules(), _stamp(), pace()

### Community 19 - "race.js"
Cohesion: 0.19
Nodes (30): build(), byPosition(), color(), describe(), driverTag(), EXPLAIN, FEATURES, follow() (+22 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "bench.py"
Cohesion: 0.24
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 22 - "export_predictions.py"
Cohesion: 0.07
Nodes (31): backtest_summary(), championship_backtest(), championship_payload(), clean(), driver_rows(), export_championship(), export_extras(), build() (+23 more)

### Community 23 - "vprint"
Cohesion: 0.14
Nodes (10): vprint(), actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model() (+2 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "Any"
Cohesion: 0.15
Nodes (7): backtest_report(), build_features(), calculate_driver_fantasy_points(), canonical_team(), final_report(), importance_frame(), is_finished_like()

### Community 26 - "main"
Cohesion: 0.13
Nodes (9): add_model_cache_args(), add_verbosity_args(), apply_model_cache(), set_model_cache(), setup(), collect_season(), load_upcoming_round_checked(), load_upcoming_round_prequali() (+1 more)

### Community 27 - "f1_common.py"
Cohesion: 0.08
Nodes (15): fastf1 gotchas, circuit_type_id(), completed_rounds(), DataNotLoadedError, ErgastError, normalise_event(), RateLimitExceededError, RequestException (+7 more)

### Community 28 - "Architecture"
Cohesion: 0.09
Nodes (12): Architecture, canonical_team(), is_sprint_weekend(), _bundled_team_colors(), driver_md(), drivers_md(), expand_team_aliases(), page_link() (+4 more)

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "fastf1"
Cohesion: 0.22
Nodes (10): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), sprint_quali_features(), sprint_race_features() (+2 more)

### Community 32 - "importance_scores"
Cohesion: 0.15
Nodes (7): importance_report(), importance_scores(), make_model(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 33 - "predict_race.py"
Cohesion: 0.27
Nodes (9): What the Graph Captures, backtest_report(), build_features(), collect_season(), main(), practice_done_by(), _prequali_note(), resolve_target() (+1 more)

### Community 34 - "vprint"
Cohesion: 0.22
Nodes (4): format_params(), tune_classifier(), tune_hyperparameters(), final_report()

### Community 38 - "webapp_common.py"
Cohesion: 0.07
Nodes (18): Tests, required_columns(), bold_row_style(), completed_round_numbers(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart() (+10 more)

### Community 39 - "teammate_value"
Cohesion: 0.18
Nodes (6): clean_practice_laps(), collect_season(), practice_features(), practice_session_frame(), teammate_value(), collect_season()

### Community 40 - "session_utc"
Cohesion: 0.27
Nodes (9): session_utc(), utc_now(), practice_done_by(), _prequali_note(), resolve_target(), season_complete(), _upcoming_quali_mode(), practice_done_by() (+1 more)

### Community 42 - "get_prices"
Cohesion: 0.18
Nodes (6): get_prices(), load_price_table(), _official_constructor_price(), _official_gamedays(), official_price_snapshot(), _read_json()

### Community 43 - "backtest_records"
Cohesion: 0.22
Nodes (6): backtest_records(), blend_frames(), blend_record(), final_predictions(), podium_points(), predict_round()

### Community 44 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 45 - "load_upcoming_round_prequali"
Cohesion: 0.24
Nodes (7): add_upcoming_round(), load_upcoming_round(), load_upcoming_round_checked(), load_upcoming_round_prequali(), _merge_weekend_features(), practice_entrants(), sprint_features()

### Community 46 - "predict_extras.py"
Cohesion: 0.13
Nodes (17): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), final_report(), _finished_like(), _hit_rate() (+9 more)

### Community 47 - "recency_sample_weights"
Cohesion: 0.22
Nodes (4): blend_scores(), recency_sample_weights(), train_model(), usable_features()

### Community 49 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 59 - "train_or_load"
Cohesion: 0.05
Nodes (30): _load_cached_model(), make_classifier(), _model_cache_key(), _prune_model_cache(), _store_cached_model(), train_or_load(), make_classifier(), 1) Race pipeline (`pipelines/predict_race.py`) (+22 more)

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `pathlib`, `vprint`, `predict_championship.py`, `main`, `f1_common.py`, `fastf1`, `importance_scores`, `vprint`, `webapp_common.py`, `session_utc`, `load_upcoming_round_prequali`, `predict_extras.py`, `recency_sample_weights`, `apply_verbosity`, `train_or_load`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 73 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10158730158730159 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `importance_scores`, `predict_race.py`, `predict_fantasy.py`, `webapp_common.py`, `pandas`, `recency_sample_weights`, `predict_custom_race.py`, `vprint`, `predict_championship.py`, `f1_common.py`, `Architecture`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.08333333333333333 - nodes in this community are weakly interconnected._
- **Why does `graphify — Codebase Knowledge Graph` connect `Formula 1 Race & Grid Predictor` to `predict_race.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.11688311688311688 - nodes in this community are weakly interconnected._