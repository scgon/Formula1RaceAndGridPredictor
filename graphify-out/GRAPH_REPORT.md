# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 53 files · ~105,252 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 34 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 34 of 96 files seen (35%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1275 nodes · 2751 edges · 71 communities (54 shown, 17 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 182 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c9b94647`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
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
- pathlib
- session_utc
- test_f1_common.py
- fantasy_payload
- test_export_predictions.py
- refresh_data.py
- predict_championship.py
- predict_race.py
- backtest_records
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- export_predictions.py
- test_data_bundle.py
- model_profile_input
- teammate_value
- Architecture
- wait-on-limit
- _loader_frame
- AGENTS.md
- train_or_load
- with
- backtest_records
- Architecture
- main
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- load_training_seasons
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- no-op-worker.js
- export
- Exception
- steps
- on
- predict_extras.py
- recency_sample_weights
- middleware-loader.entry.ts
- format_params
- worker.js
- env
- deploy
- collect_season
- circuit_type_id
- _store_cached_model
- load_feature_seasons
- ranked_bars_chart

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 75 edges
2. `h()` - 36 edges
3. `vprint()` - 21 edges
4. `td()` - 21 edges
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

## Communities (71 total, 17 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (33): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+25 more)

### Community 1 - "streamlit"
Cohesion: 0.07
Nodes (15): bold_row_style(), bundled_years(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link() (+7 more)

### Community 2 - "pytest"
Cohesion: 0.25
Nodes (9): _completed_target_label(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round() (+1 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "common.js"
Cohesion: 0.10
Nodes (77): KINDS, MODELS, number(), pointsTable(), record(), standings(), titlePicks(), whole() (+69 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.11
Nodes (21): sprint_quali_features(), sprint_race_features(), anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features() (+13 more)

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
Nodes (11): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), _keys(), _script(), test_cloudflare_headers_repeat_the_page_policy(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_not_found_page_works_at_any_depth() (+3 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.14
Nodes (12): capture_stdout(), _update_element(), write(), write_raw(), load_season(), prepare_features(), resolve_target(), run_championship_pipeline() (+4 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.06
Nodes (28): importance_report(), importance_scores(), rank_corr(), importance_frame(), backtest_records(), backtest_report(), blend_frames(), blend_record() (+20 more)

### Community 17 - "DataFrame"
Cohesion: 0.19
Nodes (10): best_quali_seconds(), clean_practice_laps(), pole_seconds(), practice_features(), practice_session_frame(), first_retirements(), load_completed_round(), load_upcoming_round() (+2 more)

### Community 19 - "session_utc"
Cohesion: 0.23
Nodes (8): session_utc(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), _upcoming_quali_mode(), practice_done_by(), resolve_target()

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "fantasy_payload"
Cohesion: 0.12
Nodes (14): championship_backtest(), championship_payload(), clean(), driver_rows(), extras_payload(), fantasy_payload(), grid_payload(), importances() (+6 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.08
Nodes (16): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+8 more)

### Community 23 - "refresh_data.py"
Cohesion: 0.19
Nodes (8): fastf1 gotchas, main(), collect_year(), main(), missing_rounds(), refresh_team_colors(), rounds_without_practice(), warn_missing_practice()

### Community 24 - "predict_championship.py"
Cohesion: 0.17
Nodes (10): backtest_report(), build_snapshots(), _driver_snapshots(), _finished_like(), _first_correct(), _rate(), _season_points(), sprint_points_map() (+2 more)

### Community 25 - "predict_race.py"
Cohesion: 0.07
Nodes (36): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, What the Graph Captures (+28 more)

### Community 26 - "backtest_records"
Cohesion: 0.14
Nodes (10): vprint(), actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model() (+2 more)

### Community 27 - "f1_common.py"
Cohesion: 0.13
Nodes (6): apply_model_cache(), apply_verbosity(), canonical_team(), set_model_cache(), set_verbosity(), completed_round_numbers()

### Community 28 - "team_colors"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "export_predictions.py"
Cohesion: 0.14
Nodes (14): export_championship(), export_extras(), build(), export_fantasy(), export_grid(), export_race(), export_weekends(), file_name() (+6 more)

### Community 32 - "test_data_bundle.py"
Cohesion: 0.15
Nodes (10): backtest_summary(), grid_summary(), _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data() (+2 more)

### Community 34 - "teammate_value"
Cohesion: 0.14
Nodes (7): teammate_value(), add_championship_columns(), build_features(), champion_history(), _champion_history_frame(), _finished_like(), _sprint_points()

### Community 38 - "Architecture"
Cohesion: 0.08
Nodes (13): Web app verification, fresh_modules(), _stamp(), _contrast(), driver_md(), drivers_md(), _fit_lightness(), _parse_hex() (+5 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 42 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 43 - "train_or_load"
Cohesion: 0.14
Nodes (8): Tests, _load_cached_model(), make_classifier(), _model_cache_key(), train_or_load(), make_classifier(), Model profiles, required_columns()

### Community 44 - "with"
Cohesion: 0.18
Nodes (11): with, cache, if-no-files-found, key, name, node-version, path, python-version (+3 more)

### Community 45 - "backtest_records"
Cohesion: 0.21
Nodes (7): backtest_records(), baseline_projection(), blend_projection(), final_predictions(), final_report(), predict_snapshot(), _rank_frame()

### Community 46 - "Architecture"
Cohesion: 0.19
Nodes (8): Architecture, completed_rounds(), season_team_colors(), utc_now(), season_is_complete(), season_complete(), position_css(), zero_error_css()

### Community 47 - "main"
Cohesion: 0.18
Nodes (5): add_model_cache_args(), add_verbosity_args(), collect_season(), main(), resolve_target()

### Community 49 - "load_training_seasons"
Cohesion: 0.24
Nodes (6): bundled_season_years(), complete_season_years(), completed_season_rounds(), load_training_seasons(), schedule_loader(), read_season_csv()

### Community 53 - "no-op-worker.js"
Cohesion: 0.29
Nodes (7): __facade_invoke__(), __facade_invokeChain__(), __facade_register__(), fetch(), reduceError(), wrapExportedHandler(), wrapWorkerEntrypoint()

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "Exception"
Cohesion: 0.22
Nodes (4): DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 56 - "steps"
Cohesion: 0.43
Nodes (8): steps, steps, steps, id, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "predict_extras.py"
Cohesion: 0.21
Nodes (9): backtest_report(), final_report(), _hit_rate(), importance_frame(), importance_report(), importance_scores(), load_upcoming_round_prequali(), main() (+1 more)

### Community 59 - "recency_sample_weights"
Cohesion: 0.22
Nodes (4): blend_scores(), recency_sample_weights(), train_model(), usable_features()

### Community 60 - "middleware-loader.entry.ts"
Cohesion: 0.25
Nodes (3): __INTERNAL_WRANGLER_MIDDLEWARE__, __Facade_ScheduledController__, wrapWorkerEntrypoint()

### Community 61 - "format_params"
Cohesion: 0.25
Nodes (3): format_params(), tune_classifier(), tune_hyperparameters()

### Community 63 - "env"
Cohesion: 0.33
Nodes (6): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, TOKEN, WRANGLER_SEND_METRICS, env

### Community 64 - "deploy"
Cohesion: 0.40
Nodes (5): if, needs, runs-on, timeout-minutes, deploy

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `session_utc`, `predict_championship.py`, `predict_race.py`, `backtest_records`, `f1_common.py`, `team_colors`, `model_profile_input`, `teammate_value`, `Architecture`, `AGENTS.md`, `train_or_load`, `backtest_records`, `main`, `Exception`, `recency_sample_weights`, `format_params`, `circuit_type_id`, `load_feature_seasons`, `ranked_bars_chart`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05160662122687439 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `_store_cached_model`, `predict_grid.py`, `recency_sample_weights`, `AGENTS.md`, `Architecture`, `predict_custom_race.py`, `predict_race.py`, `backtest_records`, `f1_common.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.06628787878787878 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `train_or_load` to `Formula 1 Race & Grid Predictor`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._