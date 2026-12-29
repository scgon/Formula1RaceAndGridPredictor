# Graph Report - f1-fantasy-budget-removal-4bd231  (2026-12-28)

## Corpus Check
- 54 files · ~113,490 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 33 file(s) not represented in the graph (top: .csv 22, (none) 4, .ipynb 3)
- WARNING: 33 of 99 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1381 nodes · 3055 edges · 75 communities (53 shown, 22 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 190 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a78dbee5`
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
- DataFrame
- compare.py
- compare.py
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
- session_utc
- test_data_bundle.py
- DataNotLoadedError
- export_predictions.py
- _fit_lightness
- wait-on-limit
- sys
- importance_scores
- _store_cached_model
- with
- _loader_frame
- f1_common.py
- test_custom_race_pipeline.py
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- get_schedule
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- _champion_history_frame
- export
- test_train_seasons.py
- steps
- on
- fastf1
- subprocess
- first_retirements
- predict_grid.py
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- test_exported_custom_race_runs_on_its_own
- _isolated_model_cache
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 82 edges
2. `h()` - 44 edges
3. `td()` - 23 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `driverTag()` - 19 edges
7. `_seasons()` - 19 edges
8. `table()` - 18 edges
9. `th()` - 18 edges
10. `main()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `season_backtest()`  [INFERRED]
  AGENTS.md → scripts/export_predictions.py
- `Architecture` --references--> `openIndex()`  [INFERRED]
  AGENTS.md → site/common.js
- `Architecture` --references--> `tooEarly()`  [INFERRED]
  AGENTS.md → site/common.js
- `Tests` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Tests` --references--> `required_columns()`  [INFERRED]
  AGENTS.md → scripts/refresh_data.py

## Import Cycles
- None detected.

## Communities (75 total, 22 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "Architecture"
Cohesion: 0.07
Nodes (20): Architecture, Tests, add_model_cache_args(), add_verbosity_args(), completed_rounds(), season_team_colors(), degenerate_backtest_note(), driver_md() (+12 more)

### Community 2 - "pytest"
Cohesion: 0.22
Nodes (10): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_first_round_runs_on_the_previous_season() (+2 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.10
Nodes (89): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+81 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.13
Nodes (11): blend_scores(), rank_corr(), training_rounds(), anchor_value(), backtest_records(), blend_frames(), blend_record(), final_predictions() (+3 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.04
Nodes (43): Build / Update, Commands, Corpus Coverage, Environment, Fast Path (Existing Graph), File layout, graphify, graphify — Codebase Knowledge Graph (+35 more)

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
Cohesion: 0.09
Nodes (16): bundled_years(), capture_stdout(), _update_element(), write(), write_raw(), entrants_assumed(), get_schedule(), load_season() (+8 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.10
Nodes (17): backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features(), custom_predictions() (+9 more)

### Community 17 - "DataFrame"
Cohesion: 0.27
Nodes (4): clean_practice_laps(), practice_features(), practice_session_frame(), teammate_value()

### Community 18 - "compare.py"
Cohesion: 0.20
Nodes (8): fastf1 gotchas, collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns(), rounds_without_practice(), warn_missing_practice()

### Community 19 - "compare.py"
Cohesion: 0.20
Nodes (7): load(), main(), make_train_model(), paired(), patched(), report(), run()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.07
Nodes (15): environment(), grid_order(), run_case(), run_tuning_sample(), fetch(), main(), package_files(), _keys() (+7 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.14
Nodes (10): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export(), test_grid_export() (+2 more)

### Community 23 - "vprint"
Cohesion: 0.18
Nodes (6): What the Graph Captures, collect_season(), setup(), tune_classifier(), vprint(), collect_season()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "predict_race.py"
Cohesion: 0.09
Nodes (24): previous_season_data(), add_upcoming_round(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season() (+16 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.15
Nodes (14): add_championship_columns(), backtest_report(), build_features(), champion_history(), collect_season(), final_report(), _hit_rate(), importance_frame() (+6 more)

### Community 27 - "recency_sample_weights"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 28 - "train_or_load"
Cohesion: 0.14
Nodes (8): Determinism, _load_cached_model(), make_classifier(), make_model(), _model_cache_key(), train_or_load(), make_classifier(), Model profiles

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "session_utc"
Cohesion: 0.27
Nodes (7): session_utc(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), season_complete(), _upcoming_quali_mode()

### Community 32 - "test_data_bundle.py"
Cohesion: 0.18
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 33 - "DataNotLoadedError"
Cohesion: 0.22
Nodes (4): DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 34 - "export_predictions.py"
Cohesion: 0.06
Nodes (39): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_by_seasons(), add() (+31 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.12
Nodes (8): Web app verification, fresh_modules(), _stamp(), _contrast(), _fit_lightness(), probability_css(), _relative_luminance(), theme_is_dark()

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "sys"
Cohesion: 0.07
Nodes (13): pace(), bold_row_style(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), model_profile_input(), on_community_cloud() (+5 more)

### Community 42 - "importance_scores"
Cohesion: 0.10
Nodes (11): format_params(), importance_report(), importance_scores(), recency_sample_weights(), round_fit_options(), tune_hyperparameters(), importance_frame(), importance_frame() (+3 more)

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.12
Nodes (8): apply_model_cache(), apply_verbosity(), canonical_team(), circuit_type_id(), normalise_event(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 47 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 49 - "get_schedule"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "test_train_seasons.py"
Cohesion: 0.12
Nodes (10): bundled(), _open_season(), _season(), test_a_renamed_team_keeps_one_id(), test_export_of_a_season_opener(), test_export_opens_the_season_on_its_first_weekend(), test_pooled_rounds_share_ids_and_never_leak(), test_round_one_needs_the_previous_season() (+2 more)

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "fastf1"
Cohesion: 0.18
Nodes (15): best_quali_seconds(), pole_seconds(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features(), sprint_race_features() (+7 more)

### Community 61 - "predict_grid.py"
Cohesion: 0.13
Nodes (16): add_train_seasons_args(), opener_pending(), trains_on_both(), utc_now(), add_upcoming_round(), backtest_report(), build_features(), load_upcoming_round() (+8 more)

### Community 63 - "env"
Cohesion: 0.33
Nodes (6): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, TOKEN, WRANGLER_SEND_METRICS, env

### Community 64 - "deploy"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, deploy

### Community 65 - "custom-worker.js"
Cohesion: 0.83
Nodes (3): download(), prepare(), step()

### Community 66 - "full_season"
Cohesion: 0.21
Nodes (7): full_season(), upcoming(), _full_weekend(), season(), upcoming(), test_the_new_season_replaces_the_old_after_its_first_race(), _weekend()

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `predict_grid.py`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `test_static_site.py`, `vprint`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `recency_sample_weights`, `train_or_load`, `session_utc`, `DataNotLoadedError`, `export_predictions.py`, `_fit_lightness`, `sys`, `importance_scores`, `f1_common.py`, `get_schedule`, `_champion_history_frame`, `fastf1`, `predict_grid.py`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Are the 81 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 81 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.055135135135135134 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.06606606606606606 - nodes in this community are weakly interconnected._
- **Why does `tooEarly()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._