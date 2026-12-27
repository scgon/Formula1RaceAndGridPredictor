# Graph Report - Formula1RaceAndGridPredictor  (2026-12-26)

## Corpus Check
- 40 files · ~87,921 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 71 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1038 nodes · 2051 edges · 62 communities (45 shown, 17 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 151 edges (avg confidence: 0.91)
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
- numpy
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
- DataFrame
- final_predictions
- test_f1_common.py
- bench.py
- predict_race.py
- refresh_data.py
- predict_championship.py
- rank_corr
- fastf1 gotchas
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- Architecture
- importance_scores
- webapp_common.py
- vprint
- Architecture
- _read_json
- _collect_failing
- AGENTS.md
- page_championship.py
- season_inputs
- driver_md
- pandas
- TODO / Ideas
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- recency_sample_weights
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- graphify — Codebase Knowledge Graph
- model_profile_input
- Pipeline architecture
- fresh_modules
- _isolated_model_cache
- worker.js
- make_classifier
- Running the project

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 74 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `train_or_load()` - 18 edges
6. `main()` - 18 edges
7. `session_utc()` - 16 edges
8. `main()` - 16 edges
9. `capture_stdout()` - 16 edges
10. `main()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Architecture` --references--> `DataNotLoadedError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `canonical_team()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `circuit_type_id()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `recency_sample_weights()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (62 total, 17 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.08
Nodes (15): backtest_report(), build_features(), calculate_driver_fantasy_points(), canonical_team(), collect_season(), final_report(), importance_frame(), is_finished_like() (+7 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.15
Nodes (12): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season() (+4 more)

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (17): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+9 more)

### Community 4 - "numpy"
Cohesion: 0.13
Nodes (9): train_model(), usable_features(), backtest_records(), blend_drivers(), final_predictions(), get_prices(), predict_constructors_from_drivers(), predict_drivers() (+1 more)

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.06
Nodes (35): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), season_team_colors(), session_utc(), teammate_value() (+27 more)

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
Nodes (11): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data() (+3 more)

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
Cohesion: 0.11
Nodes (15): backtest_records(), backtest_report(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season() (+7 more)

### Community 17 - "DataFrame"
Cohesion: 0.15
Nodes (7): calculate_constructor_fantasy_points(), history_pool(), load_price_table(), load_upcoming_round(), _round_key(), train_model(), usable_features()

### Community 19 - "final_predictions"
Cohesion: 0.22
Nodes (5): actual_drivers(), baseline_pick(), final_predictions(), predict_round(), target_rows()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "bench.py"
Cohesion: 0.22
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 22 - "predict_race.py"
Cohesion: 0.17
Nodes (14): backtest_report(), build_features(), collect_season(), final_predictions(), final_report(), load_upcoming_round_checked(), load_upcoming_round_prequali(), main() (+6 more)

### Community 23 - "refresh_data.py"
Cohesion: 0.17
Nodes (8): Tests, collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns(), rounds_without_practice(), warn_missing_practice()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+24 more)

### Community 25 - "rank_corr"
Cohesion: 0.17
Nodes (8): blend_scores(), rank_corr(), blend_frames(), blend_record(), backtest_records(), blend_frames(), blend_record(), podium_points()

### Community 26 - "fastf1 gotchas"
Cohesion: 0.27
Nodes (5): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 27 - "f1_common.py"
Cohesion: 0.09
Nodes (10): apply_model_cache(), apply_verbosity(), canonical_team(), circuit_type_id(), _load_cached_model(), _model_cache_key(), normalise_event(), _prune_model_cache() (+2 more)

### Community 28 - "team_colors"
Cohesion: 0.22
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "Architecture"
Cohesion: 0.21
Nodes (10): Architecture, add_model_cache_args(), add_verbosity_args(), best_quali_seconds(), pole_seconds(), load_completed_round(), load_upcoming_round(), _merge_weekend_features() (+2 more)

### Community 32 - "importance_scores"
Cohesion: 0.20
Nodes (6): Determinism, importance_report(), importance_scores(), make_model(), importance_frame(), importance_frame()

### Community 33 - "webapp_common.py"
Cohesion: 0.09
Nodes (10): bold_row_style(), completed_round_numbers(), position_css(), probability_chart(), ranked_bars_chart(), style_driver_team_columns(), TargetUnavailable, team_by_driver() (+2 more)

### Community 34 - "vprint"
Cohesion: 0.15
Nodes (8): What the Graph Captures, format_params(), setup(), _store_cached_model(), train_or_load(), tune_classifier(), tune_hyperparameters(), vprint()

### Community 38 - "Architecture"
Cohesion: 0.13
Nodes (8): _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color(), _relative_luminance(), theme_is_dark()

### Community 39 - "_read_json"
Cohesion: 0.33
Nodes (3): _official_gamedays(), official_price_snapshot(), _read_json()

### Community 40 - "_collect_failing"
Cohesion: 0.40
Nodes (3): _collect_failing(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data()

### Community 42 - "AGENTS.md"
Cohesion: 0.29
Nodes (6): Commands, Environment, File layout, graphify, Notebook verification, Repo

### Community 46 - "pandas"
Cohesion: 0.09
Nodes (27): add_championship_columns(), backtest_records(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), collect_season(), final_report() (+19 more)

### Community 47 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 49 - "recency_sample_weights"
Cohesion: 0.29
Nodes (3): recency_sample_weights(), train_model(), usable_features()

### Community 53 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 55 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 56 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 60 - "Running the project"
Cohesion: 0.67
Nodes (3): CLI pipelines, Running the project, Streamlit app

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `streamlit`, `numpy`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `final_predictions`, `predict_championship.py`, `rank_corr`, `fastf1 gotchas`, `f1_common.py`, `team_colors`, `importance_scores`, `webapp_common.py`, `vprint`, `Architecture`, `AGENTS.md`, `season_inputs`, `driver_md`, `pandas`, `recency_sample_weights`, `model_profile_input`, `fresh_modules`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 73 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0796221322537112 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `vprint` to `importance_scores`, `numpy`, `predict_grid.py`, `f1_common.py`, `Formula 1 Race & Grid Predictor`, `predict_custom_race.py`, `DataFrame`, `recency_sample_weights`, `refresh_data.py`, `predict_championship.py`, `make_classifier`, `Architecture`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `vprint()` (e.g. with `Architecture` and `What the Graph Captures`) actually correct?**
  _`vprint()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `Running the project`, `Pipeline architecture`, `TODO / Ideas`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._