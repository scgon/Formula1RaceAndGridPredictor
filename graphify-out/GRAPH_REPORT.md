# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 55 files · ~114,356 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 32 of 99 files seen (32%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1387 nodes · 3073 edges · 76 communities (55 shown, 21 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 192 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f660f2ad`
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
- AGENTS.md
- predict_championship.py
- predict_race.py
- predict_extras.py
- recency_sample_weights
- vprint
- _synthetic_training_set
- test_grid_pipeline.py
- TODO / Ideas
- test_data_bundle.py
- webapp_common.py
- export_predictions.py
- _fit_lightness
- wait-on-limit
- sys
- importance_scores
- graphify — Codebase Knowledge Graph
- with
- _loader_frame
- f1_common.py
- test_custom_race_pipeline.py
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- get_schedule
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- Pipeline architecture
- export
- test_train_seasons.py
- steps
- on
- fastf1
- subprocess
- test_refresh_data.py
- session_utc
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- Running the project
- test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails
- _isolated_model_cache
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
8. `table()` - 18 edges
9. `th()` - 18 edges
10. `main()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Architecture` --references--> `settled()`  [INFERRED]
  AGENTS.md → site/championship.js
- `Architecture` --references--> `openIndex()`  [INFERRED]
  AGENTS.md → site/common.js
- `Architecture` --references--> `tooEarly()`  [INFERRED]
  AGENTS.md → site/common.js
- `Tests` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (76 total, 21 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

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
Nodes (92): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+84 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.13
Nodes (16): previous_season_data(), rank_corr(), add_upcoming_round(), anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record() (+8 more)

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
Nodes (17): backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), bundled_years(), custom_features(), custom_predictions() (+9 more)

### Community 17 - "DataFrame"
Cohesion: 0.16
Nodes (7): clean_practice_laps(), collect_season(), practice_features(), practice_session_frame(), teammate_value(), collect_season(), collect_season()

### Community 18 - "compare.py"
Cohesion: 0.12
Nodes (12): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, collect_year(), main(), missing_rounds() (+4 more)

### Community 19 - "compare.py"
Cohesion: 0.20
Nodes (7): load(), main(), make_train_model(), paired(), patched(), report(), run()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.10
Nodes (12): fetch(), main(), package_files(), _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page() (+4 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.12
Nodes (11): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exported_custom_race_runs_on_its_own(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export_supports_any_budget() (+3 more)

### Community 23 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+23 more)

### Community 25 - "predict_race.py"
Cohesion: 0.09
Nodes (26): add_upcoming_round(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+18 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.10
Nodes (20): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), final_report(), _finished_like(), _hit_rate() (+12 more)

### Community 27 - "recency_sample_weights"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 28 - "vprint"
Cohesion: 0.09
Nodes (13): What the Graph Captures, format_params(), _load_cached_model(), make_classifier(), _model_cache_key(), _prune_model_cache(), setup(), _store_cached_model() (+5 more)

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 32 - "test_data_bundle.py"
Cohesion: 0.31
Nodes (6): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data()

### Community 33 - "webapp_common.py"
Cohesion: 0.09
Nodes (12): bold_row_style(), first_backtest_control(), log_expander(), model_profile_input(), on_community_cloud(), style_driver_team_columns(), target_selectbox(), team_by_driver() (+4 more)

### Community 34 - "export_predictions.py"
Cohesion: 0.06
Nodes (39): backtest_summary(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_by_seasons(), add() (+31 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.09
Nodes (12): Tests, Web app verification, fresh_modules(), _stamp(), _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart() (+4 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 42 - "importance_scores"
Cohesion: 0.12
Nodes (9): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), round_fit_options(), importance_frame(), importance_frame(), importance_frame() (+1 more)

### Community 43 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.07
Nodes (14): add_model_cache_args(), add_train_seasons_args(), add_verbosity_args(), apply_model_cache(), apply_verbosity(), canonical_team(), circuit_type_id(), normalise_event() (+6 more)

### Community 47 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 49 - "get_schedule"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 53 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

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
Nodes (17): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts(), sprint_quali_features() (+9 more)

### Community 61 - "session_utc"
Cohesion: 0.24
Nodes (8): completed_rounds(), opener_pending(), session_utc(), utc_now(), season_complete(), opener_ready(), practice_done_by(), resolve_target()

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

### Community 67 - "Running the project"
Cohesion: 0.50
Nodes (4): CLI pipelines, Predictions site, Running the project, Streamlit app

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `compare.py`, `test_static_site.py`, `AGENTS.md`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `recency_sample_weights`, `vprint`, `webapp_common.py`, `export_predictions.py`, `_fit_lightness`, `importance_scores`, `f1_common.py`, `get_schedule`, `fastf1`, `session_utc`, `season_inputs`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.055135135135135134 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.08666666666666667 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `vprint` to `predict_fantasy.py`, `Architecture`, `_fit_lightness`, `predict_grid.py`, `Formula 1 Race & Grid Predictor`, `f1_common.py`, `predict_custom_race.py`, `AGENTS.md`, `predict_championship.py`, `predict_race.py`, `recency_sample_weights`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._