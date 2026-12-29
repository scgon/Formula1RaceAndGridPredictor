# Graph Report - Formula1RaceAndGridPredictor  (2026-12-29)

## Corpus Check
- 56 files · ~119,902 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 31 of 100 files seen (31%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1409 nodes · 3200 edges · 74 communities (56 shown, 18 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 196 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `59869e75`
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
- session_utc
- compare.py
- fastf1
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- train_or_load
- predict_championship.py
- predict_race.py
- predict_extras.py
- backtest_records
- bench.py
- _synthetic_training_set
- test_grid_pipeline.py
- AGENTS.md
- DataNotLoadedError
- streamlit
- export_predictions.py
- _fit_lightness
- wait-on-limit
- sys
- importance_scores
- graphify — Codebase Knowledge Graph
- with
- _loader_frame
- f1_common.py
- blend_scores
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- get_schedule
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- format_params
- export
- test_train_seasons.py
- steps
- on
- build_features
- theme_is_dark
- circuit_type_id
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- _store_cached_model
- model_profile_input
- season_team_colors
- season_inputs
- bundled
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others

## God Nodes (most connected - your core abstractions)
1. `h()` - 56 edges
2. `td()` - 25 edges
3. `driverTag()` - 21 edges
4. `vprint()` - 21 edges
5. `table()` - 20 edges
6. `th()` - 20 edges
7. `main()` - 20 edges
8. `_seasons()` - 19 edges
9. `plural()` - 18 edges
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

## Communities (74 total, 18 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "Architecture"
Cohesion: 0.12
Nodes (10): Architecture, degenerate_training_note(), driver_md(), drivers_md(), page_link(), position_css(), probability_chart(), ranked_bars_chart() (+2 more)

### Community 2 - "pytest"
Cohesion: 0.10
Nodes (16): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported(), _completed_target_label(), test_championship_page_constructors_run() (+8 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.08
Nodes (115): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+107 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.09
Nodes (21): add_model_cache_args(), add_train_seasons_args(), add_verbosity_args(), collect_season(), rank_corr(), vprint(), add_upcoming_round(), anchor_value() (+13 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.06
Nodes (29): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), CLI pipelines, Codebase knowledge graph (+21 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.06
Nodes (7): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails()

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.10
Nodes (14): capture_stdout(), _update_element(), write(), write_raw(), entrants_assumed(), get_schedule(), load_season(), prepare_features() (+6 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.26
Nodes (6): backtest_report(), bundled_years(), load_data(), load_season(), main(), _season_rounds()

### Community 17 - "session_utc"
Cohesion: 0.14
Nodes (11): clean_practice_laps(), completed_rounds(), opener_pending(), practice_session_frame(), session_utc(), teammate_value(), training_rounds(), utc_now() (+3 more)

### Community 18 - "compare.py"
Cohesion: 0.21
Nodes (8): fastf1 gotchas, collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns(), rounds_without_practice(), warn_missing_practice()

### Community 19 - "fastf1"
Cohesion: 0.12
Nodes (23): best_quali_seconds(), pole_seconds(), practice_features(), first_retirements(), load_completed_round(), load_upcoming_round(), load_upcoming_round_prequali(), _merge_weekend_features() (+15 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.06
Nodes (21): load(), main(), make_train_model(), paired(), patched(), report(), run(), fetch() (+13 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.12
Nodes (11): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exported_custom_race_runs_on_its_own(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export() (+3 more)

### Community 23 - "train_or_load"
Cohesion: 0.18
Nodes (6): _load_cached_model(), make_classifier(), _model_cache_key(), train_or_load(), make_classifier(), Model profiles

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "predict_race.py"
Cohesion: 0.09
Nodes (24): previous_season_data(), add_upcoming_round(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season() (+16 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.07
Nodes (29): actual_drivers(), add_championship_columns(), backtest_records(), backtest_report(), baseline_pick(), build_features(), champion_history(), _champion_history_frame() (+21 more)

### Community 27 - "backtest_records"
Cohesion: 0.16
Nodes (7): backtest_records(), blend_frames(), blend_record(), custom_predictions(), predict_rows(), train_model(), usable_features()

### Community 28 - "bench.py"
Cohesion: 0.23
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 32 - "DataNotLoadedError"
Cohesion: 0.22
Nodes (4): DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 33 - "streamlit"
Cohesion: 0.11
Nodes (8): degenerate_backtest_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), target_selectbox(), train_seasons_caption(), train_seasons_input(), tuned_params_expander()

### Community 34 - "export_predictions.py"
Cohesion: 0.05
Nodes (39): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_by_seasons(), add() (+31 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.11
Nodes (12): Tests, bold_row_style(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color() (+4 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "sys"
Cohesion: 0.10
Nodes (3): _isolated_model_cache(), _no_history_pool(), pace()

### Community 42 - "importance_scores"
Cohesion: 0.18
Nodes (6): importance_report(), importance_scores(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 43 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.20
Nodes (10): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, What the Graph Captures (+2 more)

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.13
Nodes (7): apply_model_cache(), apply_verbosity(), canonical_team(), set_model_cache(), set_verbosity(), trains_on_both(), completed_round_numbers()

### Community 47 - "blend_scores"
Cohesion: 0.32
Nodes (3): blend_scores(), recency_sample_weights(), round_fit_options()

### Community 49 - "get_schedule"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 53 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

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

### Community 58 - "build_features"
Cohesion: 0.25
Nodes (4): build_features(), custom_features(), normalise_event(), round_key()

### Community 60 - "theme_is_dark"
Cohesion: 0.29
Nodes (4): Web app verification, fresh_modules(), _stamp(), theme_is_dark()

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
Cohesion: 0.19
Nodes (7): full_season(), upcoming(), _full_weekend(), season(), upcoming(), test_the_new_season_replaces_the_old_after_its_first_race(), _weekend()

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `session_utc`, `fastf1`, `test_static_site.py`, `train_or_load`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `backtest_records`, `AGENTS.md`, `DataNotLoadedError`, `streamlit`, `export_predictions.py`, `_fit_lightness`, `f1_common.py`, `blend_scores`, `get_schedule`, `format_params`, `build_features`, `theme_is_dark`, `circuit_type_id`, `model_profile_input`, `season_team_colors`, `season_inputs`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05261261261261261 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.11695906432748537 - nodes in this community are weakly interconnected._
- **Why does `tooEarly()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.10416666666666667 - nodes in this community are weakly interconnected._