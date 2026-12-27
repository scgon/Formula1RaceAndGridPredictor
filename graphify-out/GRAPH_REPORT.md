# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 50 files · ~103,333 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 87 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1226 nodes · 2687 edges · 59 communities (45 shown, 14 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5e45a72a`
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
- common.js
- test_f1_common.py
- AGENTS.md
- export_predictions.py
- vprint
- predict_championship.py
- _loader_frame
- add_verbosity_args
- refresh_data.py
- TODO / Ideas
- _synthetic_training_set
- test_grid_pipeline.py
- fastf1
- importance_scores
- predict_race.py
- format_params
- webapp_common.py
- session_utc
- team_colors
- graphify — Codebase Knowledge Graph
- vprint
- fresh_modules
- Pipeline architecture
- predict_extras.py
- train_or_load
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_custom_race_pipeline.py
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- model_profile_input
- season_inputs
- Running the project
- worker.js
- f1_common.py

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 75 edges
2. `h()` - 36 edges
3. `td()` - 21 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `_seasons()` - 19 edges
7. `table()` - 18 edges
8. `th()` - 18 edges
9. `main()` - 18 edges
10. `train_or_load()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Tests` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Tests` --references--> `optimize_team()`  [INFERRED]
  AGENTS.md → pipelines/predict_fantasy.py
- `Tests` --references--> `required_columns()`  [INFERRED]
  AGENTS.md → scripts/refresh_data.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py

## Import Cycles
- None detected.

## Communities (59 total, 14 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (33): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+25 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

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
Cohesion: 0.15
Nodes (13): Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License, Model profiles (+5 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.06
Nodes (9): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), _keys(), _script(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_share_the_navigation(), test_schema_version_matches_the_export() (+1 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.13
Nodes (14): Architecture, capture_stdout(), _update_element(), write(), write_raw(), get_schedule(), load_season(), position_css() (+6 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.11
Nodes (15): backtest_report(), blend_frames(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season() (+7 more)

### Community 17 - "test_data_bundle.py"
Cohesion: 0.18
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 19 - "common.js"
Cohesion: 0.10
Nodes (77): KINDS, MODELS, number(), pointsTable(), record(), standings(), titlePicks(), whole() (+69 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 22 - "export_predictions.py"
Cohesion: 0.07
Nodes (30): backtest_summary(), championship_backtest(), championship_payload(), clean(), driver_rows(), export_championship(), export_extras(), build() (+22 more)

### Community 23 - "vprint"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 27 - "refresh_data.py"
Cohesion: 0.12
Nodes (12): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, collect_year(), main(), missing_rounds() (+4 more)

### Community 28 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "fastf1"
Cohesion: 0.19
Nodes (10): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features() (+2 more)

### Community 32 - "importance_scores"
Cohesion: 0.13
Nodes (8): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 33 - "predict_race.py"
Cohesion: 0.19
Nodes (17): add_upcoming_round(), backtest_report(), build_features(), collect_season(), final_report(), load_completed_round(), load_upcoming_round(), load_upcoming_round_checked() (+9 more)

### Community 34 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

### Community 38 - "webapp_common.py"
Cohesion: 0.07
Nodes (18): Tests, bold_row_style(), _contrast(), driver_md(), drivers_md(), _fit_lightness(), _parse_hex(), predicted_order_chart() (+10 more)

### Community 39 - "session_utc"
Cohesion: 0.11
Nodes (13): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), season_team_colors(), session_utc(), teammate_value() (+5 more)

### Community 40 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 42 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 43 - "vprint"
Cohesion: 0.13
Nodes (12): rank_corr(), vprint(), backtest_records(), blend_record(), backtest_records(), blend_frames(), blend_record(), final_predictions() (+4 more)

### Community 44 - "fresh_modules"
Cohesion: 0.29
Nodes (4): Web app verification, fresh_modules(), _stamp(), theme_is_dark()

### Community 45 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 46 - "predict_extras.py"
Cohesion: 0.10
Nodes (20): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), final_report(), _finished_like(), _hit_rate() (+12 more)

### Community 47 - "train_or_load"
Cohesion: 0.14
Nodes (8): What the Graph Captures, _load_cached_model(), make_classifier(), _model_cache_key(), setup(), train_or_load(), make_classifier(), stale_rounds()

### Community 49 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 55 - "Running the project"
Cohesion: 0.67
Nodes (3): CLI pipelines, Running the project, Streamlit app

### Community 59 - "f1_common.py"
Cohesion: 0.08
Nodes (12): add_model_cache_args(), apply_model_cache(), apply_verbosity(), canonical_team(), circuit_type_id(), normalise_event(), _prune_model_cache(), set_model_cache() (+4 more)

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `webapp_common.py`, `pandas`, `Formula 1 Race & Grid Predictor`, `vprint`, `capture_stdout`, `predict_custom_race.py`, `AGENTS.md`, `vprint`, `predict_championship.py`, `f1_common.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05160662122687439 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `Formula 1 Race & Grid Predictor` to `train_or_load`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `TODO / Ideas`, `Pipeline architecture`, `Running the project`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._