# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 50 files · ~103,734 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 87 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1239 nodes · 2705 edges · 65 communities (51 shown, 14 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `59690637`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- pytest
- _schedule_row
- test_export_predictions.py
- refresh-data.yml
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
- main
- refresh_data.py
- session_utc
- _synthetic_training_set
- test_grid_pipeline.py
- pandas
- importance_scores
- predict_race.py
- format_params
- webapp_common.py
- session_utc
- webapp_common.py
- graphify — Codebase Knowledge Graph
- vprint
- fresh_modules
- Exception
- predict_extras.py
- train_or_load
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_custom_race_pipeline.py
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- wait-on-limit
- with
- numpy
- export
- steps
- worker.js
- f1_common.py
- on
- circuit_type_id
- make_classifier
- _store_cached_model

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 75 edges
2. `h()` - 36 edges
3. `td()` - 21 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `_seasons()` - 19 edges
7. `main()` - 18 edges
8. `table()` - 18 edges
9. `th()` - 18 edges
10. `train_or_load()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Tests` --references--> `optimize_team()`  [INFERRED]
  AGENTS.md → pipelines/predict_fantasy.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `Tests` --references--> `readable_color()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `What the Graph Captures` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `What the Graph Captures` --references--> `vprint()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (65 total, 14 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (28): backtest_records(), blend_drivers(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season(), final_predictions(), final_report() (+20 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.21
Nodes (9): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round() (+1 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "test_export_predictions.py"
Cohesion: 0.08
Nodes (16): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+8 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "pandas"
Cohesion: 0.12
Nodes (22): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+14 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.07
Nodes (20): environment(), grid_order(), run_case(), run_tuning_sample(), _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections() (+12 more)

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
Cohesion: 0.06
Nodes (10): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_share_the_navigation() (+2 more)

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
Nodes (14): backtest_report(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season(), main() (+6 more)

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
Cohesion: 0.20
Nodes (7): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), _train_rounds_count()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (30): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+22 more)

### Community 25 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 26 - "main"
Cohesion: 0.17
Nodes (6): add_model_cache_args(), add_verbosity_args(), backtest_report(), build_features(), history_pool(), main()

### Community 27 - "refresh_data.py"
Cohesion: 0.24
Nodes (7): fastf1 gotchas, collect_year(), main(), missing_rounds(), refresh_team_colors(), rounds_without_practice(), warn_missing_practice()

### Community 28 - "session_utc"
Cohesion: 0.17
Nodes (10): completed_rounds(), season_team_colors(), session_utc(), utc_now(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target() (+2 more)

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "pandas"
Cohesion: 0.15
Nodes (11): add_championship_columns(), backtest_report(), build_features(), champion_history(), _hit_rate(), load_upcoming_round(), main(), _sprint_points() (+3 more)

### Community 32 - "importance_scores"
Cohesion: 0.12
Nodes (9): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), blend_frames(), importance_frame(), importance_frame(), train_model() (+1 more)

### Community 33 - "predict_race.py"
Cohesion: 0.15
Nodes (20): best_quali_seconds(), pole_seconds(), add_upcoming_round(), backtest_report(), build_features(), collect_season(), final_report(), load_completed_round() (+12 more)

### Community 34 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

### Community 38 - "webapp_common.py"
Cohesion: 0.12
Nodes (12): Architecture, _contrast(), driver_md(), drivers_md(), _fit_lightness(), predicted_order_chart(), probability_chart(), probability_css() (+4 more)

### Community 39 - "session_utc"
Cohesion: 0.19
Nodes (5): clean_practice_laps(), collect_season(), practice_features(), practice_session_frame(), teammate_value()

### Community 40 - "webapp_common.py"
Cohesion: 0.08
Nodes (13): bold_row_style(), _bundled_team_colors(), bundled_years(), expand_team_aliases(), get_schedule(), model_profile_input(), on_community_cloud(), _parse_hex() (+5 more)

### Community 42 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.20
Nodes (10): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, What the Graph Captures (+2 more)

### Community 43 - "vprint"
Cohesion: 0.16
Nodes (10): rank_corr(), vprint(), backtest_records(), blend_record(), backtest_records(), blend_frames(), blend_record(), final_predictions() (+2 more)

### Community 44 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 45 - "Exception"
Cohesion: 0.18
Nodes (5): DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, TargetUnavailable

### Community 46 - "predict_extras.py"
Cohesion: 0.11
Nodes (15): _champion_history_frame(), collect_season(), final_report(), _finished_like(), first_retirements(), importance_frame(), importance_report(), importance_scores() (+7 more)

### Community 47 - "train_or_load"
Cohesion: 0.20
Nodes (6): Tests, _load_cached_model(), _model_cache_key(), train_or_load(), Model profiles, required_columns()

### Community 49 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 53 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 54 - "with"
Cohesion: 0.20
Nodes (10): with, cache, if-no-files-found, key, name, path, python-version, ref (+2 more)

### Community 55 - "numpy"
Cohesion: 0.28
Nodes (4): predict_snapshot(), _rank_frame(), train_model(), usable_features()

### Community 56 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 57 - "steps"
Cohesion: 0.47
Nodes (6): steps, steps, if, name, run, uses

### Community 59 - "f1_common.py"
Cohesion: 0.14
Nodes (6): apply_model_cache(), apply_verbosity(), canonical_team(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 60 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `webapp_common.py` to `predict_fantasy.py`, `streamlit`, `capture_stdout`, `predict_custom_race.py`, `AGENTS.md`, `vprint`, `predict_championship.py`, `main`, `session_utc`, `pandas`, `importance_scores`, `predict_race.py`, `format_params`, `webapp_common.py`, `vprint`, `fresh_modules`, `Exception`, `predict_extras.py`, `train_or_load`, `numpy`, `f1_common.py`, `circuit_type_id`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.051759834368530024 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `_store_cached_model`, `predict_fantasy.py`, `importance_scores`, `webapp_common.py`, `pandas`, `graphify — Codebase Knowledge Graph`, `vprint`, `predict_custom_race.py`, `AGENTS.md`, `numpy`, `predict_championship.py`, `f1_common.py`, `make_classifier`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `train_or_load`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._