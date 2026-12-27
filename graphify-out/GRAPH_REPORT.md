# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 38 files · ~87,177 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 68 files seen (41%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1015 nodes · 2016 edges · 52 communities (37 shown, 15 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 150 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9864be6b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- pytest
- _schedule_row
- custom_predictions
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
- DataFrame
- pathlib
- predict_extras.py
- test_f1_common.py
- rank_corr
- _collect_failing
- refresh_data.py
- predict_championship.py
- season_inputs
- driver_md
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- model_profile_input
- importance_scores
- webapp_common.py
- vprint
- Architecture
- ranked_bars_chart
- TargetUnavailable
- AGENTS.md
- train_or_load
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- recency_sample_weights
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- graphify — Codebase Knowledge Graph
- rank_corr
- _store_cached_model

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 73 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `main()` - 18 edges
6. `train_or_load()` - 18 edges
7. `main()` - 17 edges
8. `capture_stdout()` - 16 edges
9. `session_utc()` - 16 edges
10. `main()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Architecture` --references--> `get_schedule()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `fastf1 gotchas` --references--> `get_schedule()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Architecture` --references--> `team_colors()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py

## Import Cycles
- None detected.

## Communities (52 total, 15 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.15
Nodes (13): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season() (+5 more)

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (17): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+9 more)

### Community 4 - "custom_predictions"
Cohesion: 0.25
Nodes (4): custom_features(), custom_predictions(), predict_rows(), round_key()

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "pandas"
Cohesion: 0.06
Nodes (53): best_quali_seconds(), pole_seconds(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features(), sprint_race_features() (+45 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.06
Nodes (28): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), CLI pipelines, Codebase knowledge graph (+20 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.05
Nodes (9): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported() (+1 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.16
Nodes (11): capture_stdout(), _update_element(), write(), write_raw(), load_season(), prepare_features(), resolve_target(), run_championship_pipeline() (+3 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.19
Nodes (8): backtest_report(), build_features(), bundled_years(), load_data(), load_season(), main(), normalise_event(), _season_rounds()

### Community 17 - "DataFrame"
Cohesion: 0.21
Nodes (5): clean_practice_laps(), practice_features(), practice_session_frame(), season_team_colors(), teammate_value()

### Community 18 - "pathlib"
Cohesion: 0.07
Nodes (7): Web app verification, _isolated_model_cache(), _no_history_pool(), test_pipeline_cli_help(), fresh_modules(), _stamp(), pace()

### Community 19 - "predict_extras.py"
Cohesion: 0.06
Nodes (35): collect_season(), completed_rounds(), session_utc(), utc_now(), actual_drivers(), add_championship_columns(), backtest_records(), backtest_report() (+27 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "rank_corr"
Cohesion: 0.50
Nodes (3): rank_corr(), backtest_records(), blend_record()

### Community 22 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 23 - "refresh_data.py"
Cohesion: 0.20
Nodes (8): fastf1 gotchas, is_sprint_weekend(), collect_year(), main(), missing_rounds(), refresh_team_colors(), rounds_without_practice(), warn_missing_practice()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 27 - "f1_common.py"
Cohesion: 0.10
Nodes (8): apply_model_cache(), apply_verbosity(), canonical_team(), circuit_type_id(), normalise_event(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 28 - "team_colors"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 32 - "importance_scores"
Cohesion: 0.18
Nodes (6): importance_report(), importance_scores(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 33 - "webapp_common.py"
Cohesion: 0.13
Nodes (6): bold_row_style(), position_css(), style_driver_team_columns(), team_by_driver(), team_css(), zero_error_css()

### Community 34 - "vprint"
Cohesion: 0.15
Nodes (7): Architecture, add_model_cache_args(), add_verbosity_args(), format_params(), tune_classifier(), tune_hyperparameters(), vprint()

### Community 38 - "Architecture"
Cohesion: 0.13
Nodes (8): _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color(), _relative_luminance(), theme_is_dark()

### Community 42 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 43 - "train_or_load"
Cohesion: 0.14
Nodes (8): Tests, _load_cached_model(), make_classifier(), _model_cache_key(), train_or_load(), make_classifier(), Model profiles, required_columns()

### Community 49 - "recency_sample_weights"
Cohesion: 0.33
Nodes (3): recency_sample_weights(), train_model(), usable_features()

### Community 53 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.17
Nodes (11): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, What the Graph Captures (+3 more)

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `vprint` to `predict_fantasy.py`, `streamlit`, `custom_predictions`, `pandas`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `pathlib`, `predict_extras.py`, `rank_corr`, `refresh_data.py`, `predict_championship.py`, `season_inputs`, `driver_md`, `f1_common.py`, `team_colors`, `model_profile_input`, `webapp_common.py`, `Architecture`, `ranked_bars_chart`, `AGENTS.md`, `train_or_load`, `recency_sample_weights`, `rank_corr`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05331510594668489 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `vprint`, `pandas`, `AGENTS.md`, `recency_sample_weights`, `predict_extras.py`, `graphify — Codebase Knowledge Graph`, `predict_championship.py`, `f1_common.py`, `_store_cached_model`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `train_or_load`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.11688311688311688 - nodes in this community are weakly interconnected._