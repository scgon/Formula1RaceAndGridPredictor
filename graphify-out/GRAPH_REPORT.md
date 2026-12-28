# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 55 files · ~113,855 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 32 of 99 files seen (32%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1386 nodes · 3067 edges · 82 communities (63 shown, 19 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 192 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `622c83d7`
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
- numpy
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- vprint
- blend_scores
- predict_race.py
- predict_extras.py
- recency_sample_weights
- vprint
- _synthetic_training_set
- test_grid_pipeline.py
- export_predictions.py
- test_data_bundle.py
- webapp_common.py
- export_extras
- _fit_lightness
- wait-on-limit
- sys
- importance_scores
- DataFrame
- with
- _loader_frame
- f1_common.py
- test_custom_race_pipeline.py
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- get_schedule
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- fantasy_payload
- export
- test_train_seasons.py
- steps
- on
- fastf1
- main
- get_prices
- session_utc
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- Any
- fetch_pyodide.py
- load_training_seasons
- predict_championship.py
- build_snapshots
- position
- _isolated_model_cache
- completed_rounds
- train_model
- season_inputs
- bundled
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 83 edges
2. `h()` - 44 edges
3. `td()` - 23 edges
4. `vprint()` - 21 edges
5. `main()` - 20 edges
6. `driverTag()` - 19 edges
7. `_seasons()` - 19 edges
8. `train_or_load()` - 18 edges
9. `main()` - 18 edges
10. `table()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `DataNotLoadedError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `canonical_team()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `circuit_type_id()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `recency_sample_weights()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `training_rounds()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (82 total, 19 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.11
Nodes (9): backtest_report(), collect_season(), final_report(), load_upcoming_round_checked(), load_upcoming_round_prequali(), main(), optimize_team(), _prequali_note() (+1 more)

### Community 1 - "Architecture"
Cohesion: 0.09
Nodes (13): Architecture, degenerate_backtest_note(), degenerate_training_note(), driver_md(), drivers_md(), entrants_assumed(), first_backtest_season_control(), page_link() (+5 more)

### Community 2 - "pytest"
Cohesion: 0.22
Nodes (10): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_first_round_runs_on_the_previous_season() (+2 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.09
Nodes (91): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+83 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.10
Nodes (20): add_train_seasons_args(), trains_on_both(), add_upcoming_round(), anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record() (+12 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.07
Nodes (20): environment(), grid_order(), run_case(), run_tuning_sample(), _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections() (+12 more)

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

### Community 12 - "test_webapp_common.py"
Cohesion: 0.06
Nodes (3): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails()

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
Cohesion: 0.10
Nodes (16): backtest_records(), backtest_report(), blend_frames(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data() (+8 more)

### Community 17 - "DataFrame"
Cohesion: 0.18
Nodes (6): canonical_team(), clean_practice_laps(), practice_features(), practice_session_frame(), teammate_value(), training_rounds()

### Community 18 - "compare.py"
Cohesion: 0.08
Nodes (19): fastf1 gotchas, load(), main(), make_train_model(), paired(), patched(), report(), run() (+11 more)

### Community 19 - "numpy"
Cohesion: 0.19
Nodes (7): importance_scores(), backtest_records(), blend_drivers(), final_predictions(), predict_constructors_from_drivers(), predict_drivers(), _train_rounds_count()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.16
Nodes (9): _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_offer_the_training_seasons(), test_pages_share_the_navigation(), test_schema_version_matches_the_export() (+1 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.12
Nodes (11): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exported_custom_race_runs_on_its_own(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export_supports_any_budget() (+3 more)

### Community 23 - "vprint"
Cohesion: 0.14
Nodes (10): rank_corr(), blend_record(), backtest_records(), blend_frames(), blend_record(), final_predictions(), podium_points(), predict_round() (+2 more)

### Community 24 - "blend_scores"
Cohesion: 0.17
Nodes (8): blend_scores(), backtest_records(), baseline_projection(), blend_projection(), final_predictions(), final_report(), predict_snapshot(), _rank_frame()

### Community 25 - "predict_race.py"
Cohesion: 0.13
Nodes (20): previous_season_data(), add_upcoming_round(), backtest_report(), build_features(), collect_season(), load_completed_round(), load_upcoming_round(), load_upcoming_round_checked() (+12 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.13
Nodes (15): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), collect_season(), final_report(), _finished_like() (+7 more)

### Community 27 - "recency_sample_weights"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 28 - "vprint"
Cohesion: 0.13
Nodes (8): What the Graph Captures, collect_season(), format_params(), setup(), tune_classifier(), tune_hyperparameters(), vprint(), final_report()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "export_predictions.py"
Cohesion: 0.11
Nodes (9): backtest_summary(), custom_payload(), export_custom(), export_kind(), grid_summary(), lineup(), main(), next_sprint() (+1 more)

### Community 32 - "test_data_bundle.py"
Cohesion: 0.19
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 33 - "webapp_common.py"
Cohesion: 0.09
Nodes (12): bold_row_style(), first_backtest_control(), log_expander(), model_profile_input(), on_community_cloud(), style_driver_team_columns(), target_selectbox(), team_by_driver() (+4 more)

### Community 34 - "export_extras"
Cohesion: 0.14
Nodes (15): export_by_seasons(), add(), export_championship(), export_extras(), build(), export_fantasy(), export_grid(), export_race() (+7 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.09
Nodes (12): Tests, Web app verification, fresh_modules(), _stamp(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart() (+4 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 42 - "importance_scores"
Cohesion: 0.15
Nodes (7): importance_report(), importance_scores(), recency_sample_weights(), round_fit_options(), importance_frame(), importance_frame(), importance_frame()

### Community 43 - "DataFrame"
Cohesion: 0.18
Nodes (6): calculate_constructor_fantasy_points(), history_pool(), load_upcoming_round(), _round_key(), train_model(), usable_features()

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.07
Nodes (17): Determinism, apply_model_cache(), apply_verbosity(), circuit_type_id(), _load_cached_model(), make_classifier(), make_model(), _model_cache_key() (+9 more)

### Community 47 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 49 - "get_schedule"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 53 - "fantasy_payload"
Cohesion: 0.17
Nodes (11): championship_payload(), clean(), extras_payload(), fantasy_payload(), grid_payload(), importances(), race_payload(), resolve() (+3 more)

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "test_train_seasons.py"
Cohesion: 0.14
Nodes (9): _open_season(), _season(), test_a_renamed_team_keeps_one_id(), test_export_of_a_season_opener(), test_export_opens_the_season_on_its_first_weekend(), test_pooled_rounds_share_ids_and_never_leak(), test_round_one_needs_the_previous_season(), test_the_opener_is_ready_during_its_weekend() (+1 more)

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "fastf1"
Cohesion: 0.15
Nodes (13): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features() (+5 more)

### Community 59 - "main"
Cohesion: 0.16
Nodes (7): add_model_cache_args(), add_verbosity_args(), collect_season(), load_feature_seasons(), main(), resolve_target(), season_is_complete()

### Community 60 - "get_prices"
Cohesion: 0.18
Nodes (6): get_prices(), load_price_table(), _official_constructor_price(), _official_gamedays(), official_price_snapshot(), _read_json()

### Community 61 - "session_utc"
Cohesion: 0.18
Nodes (12): opener_pending(), session_utc(), utc_now(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), season_complete() (+4 more)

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

### Community 67 - "Any"
Cohesion: 0.22
Nodes (5): build_features(), calculate_driver_fantasy_points(), canonical_team(), importance_frame(), is_finished_like()

### Community 69 - "fetch_pyodide.py"
Cohesion: 0.25
Nodes (3): fetch(), main(), package_files()

### Community 70 - "load_training_seasons"
Cohesion: 0.24
Nodes (6): bundled_season_years(), complete_season_years(), completed_season_rounds(), load_training_seasons(), schedule_loader(), read_season_csv()

### Community 71 - "predict_championship.py"
Cohesion: 0.29
Nodes (6): backtest_report(), _finished_like(), _first_correct(), _rate(), _season_points(), sprint_points_map()

### Community 72 - "build_snapshots"
Cohesion: 0.22
Nodes (5): build_features(), build_snapshots(), _driver_snapshots(), _team_rounds(), _team_snapshots()

### Community 73 - "position"
Cohesion: 0.29
Nodes (4): championship_backtest(), driver_rows(), lane_predictions(), position()

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `Formula 1 Race & Grid Predictor`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `compare.py`, `numpy`, `vprint`, `blend_scores`, `predict_race.py`, `predict_extras.py`, `recency_sample_weights`, `vprint`, `webapp_common.py`, `_fit_lightness`, `importance_scores`, `DataFrame`, `f1_common.py`, `get_schedule`, `fantasy_payload`, `fastf1`, `main`, `session_utc`, `fetch_pyodide.py`, `build_snapshots`, `completed_rounds`, `season_inputs`?**
  _High betweenness centrality (0.178) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11333333333333333 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.08666666666666667 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `f1_common.py` to `Architecture`, `_fit_lightness`, `predict_grid.py`, `DataFrame`, `train_model`, `predict_custom_race.py`, `vprint`, `recency_sample_weights`, `vprint`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._