# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 53 files · ~109,558 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 31 of 94 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1305 nodes · 2879 edges · 66 communities (49 shown, 17 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 184 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d7b1225`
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
- predict_custom_race.py
- teammate_value
- f1_common.py
- session_utc
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- vprint
- predict_championship.py
- predict_race.py
- predict_extras.py
- recency_sample_weights
- train_or_load
- _synthetic_training_set
- test_grid_pipeline.py
- export_predictions.py
- test_data_bundle.py
- streamlit
- circuit_type_id
- webapp_common.py
- wait-on-limit
- sys
- importance_scores
- fastf1
- with
- _loader_frame
- theme_is_dark
- test_custom_race_pipeline.py
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- team_colors
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- test_cli_smoke.py
- export
- season_inputs
- steps
- on
- model_profile_input
- add_verbosity_args
- format_params
- worker.js
- env
- deploy
- custom-worker.js

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 80 edges
2. `h()` - 43 edges
3. `td()` - 23 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `driverTag()` - 19 edges
7. `_seasons()` - 19 edges
8. `table()` - 18 edges
9. `th()` - 18 edges
10. `main()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Determinism` --references--> `make_model()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `season_backtest()`  [INFERRED]
  AGENTS.md → scripts/export_predictions.py
- `Architecture` --references--> `settled()`  [INFERRED]
  AGENTS.md → site/championship.js
- `Architecture` --references--> `openIndex()`  [INFERRED]
  AGENTS.md → site/common.js
- `Architecture` --references--> `tooEarly()`  [INFERRED]
  AGENTS.md → site/common.js

## Import Cycles
- None detected.

## Communities (66 total, 17 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (33): canonical_team(), backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team() (+25 more)

### Community 1 - "Architecture"
Cohesion: 0.13
Nodes (9): Architecture, driver_md(), drivers_md(), page_link(), position_css(), probability_chart(), ranked_bars_chart(), snapshot_round_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.25
Nodes (9): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round() (+1 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.09
Nodes (88): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+80 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.13
Nodes (19): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+11 more)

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
Cohesion: 0.09
Nodes (18): backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features(), custom_predictions() (+10 more)

### Community 17 - "teammate_value"
Cohesion: 0.27
Nodes (4): clean_practice_laps(), practice_features(), practice_session_frame(), teammate_value()

### Community 18 - "f1_common.py"
Cohesion: 0.08
Nodes (17): fastf1 gotchas, apply_model_cache(), apply_verbosity(), DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, season_team_colors() (+9 more)

### Community 19 - "session_utc"
Cohesion: 0.19
Nodes (11): completed_rounds(), session_utc(), utc_now(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), season_complete() (+3 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.17
Nodes (7): _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_schema_version_matches_the_export(), test_worker_uses_the_pyodide_that_is_downloaded()

### Community 22 - "test_export_predictions.py"
Cohesion: 0.06
Nodes (23): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+15 more)

### Community 23 - "vprint"
Cohesion: 0.18
Nodes (8): rank_corr(), backtest_records(), blend_frames(), blend_record(), final_predictions(), predict_round(), train_model(), usable_features()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+24 more)

### Community 25 - "predict_race.py"
Cohesion: 0.13
Nodes (21): add_model_cache_args(), best_quali_seconds(), pole_seconds(), add_upcoming_round(), backtest_report(), build_features(), collect_season(), final_report() (+13 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.12
Nodes (17): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), collect_season(), final_report(), _finished_like() (+9 more)

### Community 27 - "recency_sample_weights"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 28 - "train_or_load"
Cohesion: 0.09
Nodes (13): What the Graph Captures, collect_season(), _load_cached_model(), make_classifier(), make_model(), _model_cache_key(), _prune_model_cache(), setup() (+5 more)

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "export_predictions.py"
Cohesion: 0.05
Nodes (39): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_championship(), export_custom() (+31 more)

### Community 32 - "test_data_bundle.py"
Cohesion: 0.21
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 33 - "streamlit"
Cohesion: 0.12
Nodes (7): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), target_selectbox(), tuned_params_expander()

### Community 38 - "webapp_common.py"
Cohesion: 0.09
Nodes (13): Tests, bold_row_style(), completed_round_numbers(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css() (+5 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 42 - "importance_scores"
Cohesion: 0.15
Nodes (7): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), importance_frame(), importance_frame(), importance_frame()

### Community 43 - "fastf1"
Cohesion: 0.24
Nodes (6): load_upcoming_round(), load_upcoming_round_prequali(), _merge_weekend_features(), practice_entrants(), sprint_quali_features(), sprint_race_features()

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "theme_is_dark"
Cohesion: 0.29
Nodes (4): Web app verification, fresh_modules(), _stamp(), theme_is_dark()

### Community 47 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 49 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 61 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

### Community 63 - "env"
Cohesion: 0.33
Nodes (6): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, TOKEN, WRANGLER_SEND_METRICS, env

### Community 64 - "deploy"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, deploy

### Community 65 - "custom-worker.js"
Cohesion: 0.83
Nodes (3): download(), prepare(), step()

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `f1_common.py`, `session_utc`, `vprint`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `recency_sample_weights`, `train_or_load`, `export_predictions.py`, `streamlit`, `circuit_type_id`, `webapp_common.py`, `importance_scores`, `theme_is_dark`, `team_colors`, `season_inputs`, `model_profile_input`, `add_verbosity_args`, `format_params`?**
  _High betweenness centrality (0.205) - this node is a cross-community bridge._
- **Are the 79 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 79 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05297334244702666 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.1323529411764706 - nodes in this community are weakly interconnected._
- **Why does `tooEarly()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._