# Graph Report - Formula1RaceAndGridPredictor  (2026-11-29)

## Corpus Check
- 37 files · ~85,183 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 67 files seen (42%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 977 nodes · 1949 edges · 57 communities (41 shown, 16 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 142 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `90ab0c09`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- predict_extras.py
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
- DataFrame
- argparse
- Architecture
- test_f1_common.py
- pandas
- predict_race.py
- numpy
- DataFrame
- train_or_load
- graphify — Codebase Knowledge Graph
- f1_common.py
- get_schedule
- _synthetic_training_set
- test_grid_pipeline.py
- test_webapp_apptest.py
- build_snapshots
- main
- season_inputs
- TODO / Ideas
- Any
- AGENTS.md
- webapp_common.py
- Pipeline architecture
- fresh_modules
- teammate_value
- circuit_type_id
- make_classifier
- _store_cached_model
- importance_frame
- add_verbosity_args
- Running the project
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- canonical_team
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 72 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `train_or_load()` - 18 edges
6. `main()` - 18 edges
7. `main()` - 17 edges
8. `session_utc()` - 16 edges
9. `main()` - 16 edges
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
- `What the Graph Captures` --references--> `vprint()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (57 total, 16 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.12
Nodes (7): get_prices(), load_price_table(), _official_constructor_price(), _official_gamedays(), official_price_snapshot(), optimize_team(), _read_json()

### Community 1 - "streamlit"
Cohesion: 0.09
Nodes (10): degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), model_profile_input(), on_community_cloud(), page_link(), snapshot_round_selectbox() (+2 more)

### Community 2 - "predict_extras.py"
Cohesion: 0.06
Nodes (36): fastf1 gotchas, collect_season(), completed_rounds(), session_utc(), utc_now(), actual_drivers(), add_championship_columns(), backtest_records() (+28 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (16): _loader_frame(), _schedule_row(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky() (+8 more)

### Community 4 - "predict_championship.py"
Cohesion: 0.08
Nodes (22): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), bundled_season_years(), collect_season(), complete_season_years() (+14 more)

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.09
Nodes (23): importance_report(), importance_scores(), rank_corr(), recency_sample_weights(), anchor_value(), backtest_records(), backtest_report(), blend_frames() (+15 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.07
Nodes (23): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points(), test_add_championship_columns_pre_round_one_standings(), test_add_championship_columns_standings_and_label() (+15 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.17
Nodes (12): Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License, Overview (+4 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.10
Nodes (22): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+14 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.07
Nodes (7): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails()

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
Cohesion: 0.07
Nodes (22): format_params(), tune_classifier(), tune_hyperparameters(), vprint(), backtest_records(), backtest_report(), blend_frames(), blend_record() (+14 more)

### Community 17 - "DataFrame"
Cohesion: 0.36
Nodes (4): clean_practice_laps(), practice_features(), practice_session_frame(), season_team_colors()

### Community 18 - "argparse"
Cohesion: 0.07
Nodes (9): collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns(), _isolated_model_cache(), _no_history_pool(), test_pipeline_cli_help() (+1 more)

### Community 19 - "Architecture"
Cohesion: 0.14
Nodes (8): Architecture, add_model_cache_args(), blend_scores(), degenerate_backtest_note(), driver_md(), drivers_md(), position_css(), zero_error_css()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "pandas"
Cohesion: 0.22
Nodes (15): best_quali_seconds(), pole_seconds(), backtest_report(), _hit_rate(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), sprint_quali_features() (+7 more)

### Community 22 - "predict_race.py"
Cohesion: 0.10
Nodes (23): What the Graph Captures, setup(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season() (+15 more)

### Community 23 - "numpy"
Cohesion: 0.17
Nodes (7): _rate(), backtest_records(), blend_drivers(), final_predictions(), predict_constructors_from_drivers(), predict_drivers(), _train_rounds_count()

### Community 24 - "DataFrame"
Cohesion: 0.15
Nodes (7): calculate_constructor_fantasy_points(), history_pool(), importance_frame(), load_upcoming_round(), _round_key(), train_model(), usable_features()

### Community 25 - "train_or_load"
Cohesion: 0.20
Nodes (6): Determinism, _load_cached_model(), make_model(), _model_cache_key(), train_or_load(), Model profiles

### Community 26 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 27 - "f1_common.py"
Cohesion: 0.13
Nodes (5): apply_model_cache(), apply_verbosity(), set_model_cache(), set_verbosity(), completed_round_numbers()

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
Cohesion: 0.15
Nodes (12): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season() (+4 more)

### Community 32 - "build_snapshots"
Cohesion: 0.17
Nodes (7): build_snapshots(), _driver_snapshots(), _finished_like(), _season_points(), sprint_points_map(), _team_rounds(), _team_snapshots()

### Community 33 - "main"
Cohesion: 0.18
Nodes (6): backtest_report(), collect_season(), final_report(), load_upcoming_round_checked(), load_upcoming_round_prequali(), main()

### Community 35 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 36 - "Any"
Cohesion: 0.28
Nodes (4): build_features(), calculate_driver_fantasy_points(), canonical_team(), is_finished_like()

### Community 37 - "AGENTS.md"
Cohesion: 0.29
Nodes (6): Commands, Environment, File layout, graphify, Notebook verification, Repo

### Community 38 - "webapp_common.py"
Cohesion: 0.08
Nodes (15): Tests, bold_row_style(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_chart(), probability_css() (+7 more)

### Community 39 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 40 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 47 - "Running the project"
Cohesion: 0.67
Nodes (3): CLI pipelines, Running the project, Streamlit app

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `streamlit`, `predict_extras.py`, `predict_championship.py`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `pandas`, `numpy`, `DataFrame`, `train_or_load`, `f1_common.py`, `get_schedule`, `build_snapshots`, `season_inputs`, `AGENTS.md`, `webapp_common.py`, `fresh_modules`, `circuit_type_id`, `add_verbosity_args`, `canonical_team`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 71 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 71 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1225296442687747 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_extras.py`, `predict_championship.py`, `webapp_common.py`, `predict_grid.py`, `make_classifier`, `_store_cached_model`, `predict_custom_race.py`, `Architecture`, `predict_race.py`, `DataFrame`, `f1_common.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `train_or_load` to `Formula 1 Race & Grid Predictor`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `predict_extras.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05505952380952381 - nodes in this community are weakly interconnected._