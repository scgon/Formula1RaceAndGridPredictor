# Graph Report - Formula1RaceAndGridPredictor  (2026-12-25)

## Corpus Check
- 38 files · ~86,451 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 68 files seen (41%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1009 nodes · 2004 edges · 47 communities (34 shown, 13 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 148 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `599bb8e5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- session_utc
- _schedule_row
- predict_championship.py
- steps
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
- teammate_value
- argparse
- backtest_records
- test_f1_common.py
- Architecture
- pandas
- refresh_data.py
- test_custom_race_pipeline.py
- fastf1 gotchas
- _collect_failing
- f1_common.py
- get_schedule
- _synthetic_training_set
- test_grid_pipeline.py
- test_webapp_apptest.py
- page_championship.py
- model_profile_input
- season_inputs
- webapp_common.py
- circuit_type_id
- predict_extras.py
- main
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 73 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `train_or_load()` - 18 edges
6. `main()` - 18 edges
7. `main()` - 17 edges
8. `session_utc()` - 16 edges
9. `capture_stdout()` - 16 edges
10. `main()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `canonical_team()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `circuit_type_id()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `recency_sample_weights()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `vprint()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `add_verbosity_args()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (47 total, 13 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "session_utc"
Cohesion: 0.15
Nodes (11): collect_season(), completed_rounds(), session_utc(), utc_now(), collect_season(), is_sprint_weekend(), practice_done_by(), _prequali_note() (+3 more)

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (17): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+9 more)

### Community 4 - "predict_championship.py"
Cohesion: 0.06
Nodes (29): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+21 more)

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.05
Nodes (36): What the Graph Captures, format_params(), _load_cached_model(), make_classifier(), _model_cache_key(), _prune_model_cache(), setup(), _store_cached_model() (+28 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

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
Cohesion: 0.10
Nodes (22): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+14 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.13
Nodes (12): capture_stdout(), _update_element(), write(), write_raw(), load_season(), prepare_features(), resolve_target(), run_championship_pipeline() (+4 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.06
Nodes (27): blend_scores(), importance_report(), importance_scores(), rank_corr(), recency_sample_weights(), importance_frame(), backtest_records(), backtest_report() (+19 more)

### Community 17 - "teammate_value"
Cohesion: 0.27
Nodes (4): clean_practice_laps(), practice_features(), practice_session_frame(), teammate_value()

### Community 18 - "argparse"
Cohesion: 0.08
Nodes (6): Web app verification, _isolated_model_cache(), _no_history_pool(), test_pipeline_cli_help(), fresh_modules(), _stamp()

### Community 19 - "backtest_records"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "Architecture"
Cohesion: 0.19
Nodes (10): Architecture, best_quali_seconds(), pole_seconds(), _champion_history_frame(), _finished_like(), first_retirements(), load_completed_round(), load_upcoming_round() (+2 more)

### Community 22 - "pandas"
Cohesion: 0.06
Nodes (35): sprint_quali_features(), sprint_race_features(), sprint_race_features(), backtest_records(), backtest_report(), blend_frames(), build_features(), collect_season() (+27 more)

### Community 23 - "refresh_data.py"
Cohesion: 0.18
Nodes (7): Tests, collect_year(), main(), missing_rounds(), required_columns(), rounds_without_practice(), warn_missing_practice()

### Community 24 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 25 - "fastf1 gotchas"
Cohesion: 0.40
Nodes (3): fastf1 gotchas, season_team_colors(), refresh_team_colors()

### Community 26 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 27 - "f1_common.py"
Cohesion: 0.13
Nodes (6): apply_model_cache(), apply_verbosity(), canonical_team(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 28 - "get_schedule"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "test_webapp_apptest.py"
Cohesion: 0.26
Nodes (8): _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round(), test_race_page_full_run_on_a_completed_round()

### Community 38 - "webapp_common.py"
Cohesion: 0.07
Nodes (16): bold_row_style(), _contrast(), driver_md(), drivers_md(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_chart() (+8 more)

### Community 45 - "predict_extras.py"
Cohesion: 0.17
Nodes (8): backtest_report(), final_report(), _hit_rate(), importance_frame(), importance_report(), importance_scores(), load_upcoming_round_prequali(), practice_entrants()

### Community 46 - "main"
Cohesion: 0.18
Nodes (7): add_model_cache_args(), add_verbosity_args(), add_championship_columns(), build_features(), champion_history(), main(), _sprint_points()

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `session_utc`, `predict_championship.py`, `predict_grid.py`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `argparse`, `backtest_records`, `pandas`, `fastf1 gotchas`, `f1_common.py`, `get_schedule`, `model_profile_input`, `season_inputs`, `webapp_common.py`, `circuit_type_id`, `main`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05092276144907724 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `predict_grid.py` to `predict_fantasy.py`, `predict_championship.py`, `Formula 1 Race & Grid Predictor`, `predict_custom_race.py`, `backtest_records`, `Architecture`, `pandas`, `refresh_data.py`, `f1_common.py`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `predict_grid.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.11688311688311688 - nodes in this community are weakly interconnected._