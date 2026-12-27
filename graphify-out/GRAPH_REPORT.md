# Graph Report - Formula1RaceAndGridPredictor  (2026-12-27)

## Corpus Check
- 50 files · ~103,734 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 29 of 87 files seen (33%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1239 nodes · 2705 edges · 64 communities (52 shown, 12 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `60b34ae8`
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
- predict_extras.py
- test_f1_common.py
- export_predictions.py
- test_export_predictions.py
- refresh_data.py
- predict_championship.py
- predict_race.py
- backtest_records
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- backtest_records
- test_data_bundle.py
- webapp_common.py
- pandas
- Architecture
- wait-on-limit
- _loader_frame
- AGENTS.md
- train_or_load
- with
- TODO / Ideas
- session_utc
- get_schedule
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- test_custom_race_pipeline.py
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- graphify — Codebase Knowledge Graph
- export
- Pipeline architecture
- steps
- on
- final_report
- fresh_modules
- page_championship.py
- teammate_value
- worker.js
- Running the project

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 75 edges
2. `h()` - 36 edges
3. `vprint()` - 21 edges
4. `td()` - 21 edges
5. `main()` - 20 edges
6. `_seasons()` - 19 edges
7. `train_or_load()` - 18 edges
8. `table()` - 18 edges
9. `th()` - 18 edges
10. `main()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `DataNotLoadedError`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `canonical_team()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `circuit_type_id()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `recency_sample_weights()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Architecture` --references--> `vprint()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (64 total, 12 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (28): backtest_records(), blend_drivers(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season(), final_predictions(), final_report() (+20 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "pytest"
Cohesion: 0.23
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
Cohesion: 0.12
Nodes (22): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features(), collect_season(), final_predictions() (+14 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.07
Nodes (20): environment(), grid_order(), run_case(), run_tuning_sample(), _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections() (+12 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.17
Nodes (12): Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License, Overview (+4 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.05
Nodes (10): test_custom_race_runs_without_fastf1(), test_pipeline_cli_help(), _keys(), _script(), test_browser_optimizer_matches_the_pipeline(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_share_the_navigation() (+2 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.19
Nodes (9): Tests, capture_stdout(), _update_element(), write(), write_raw(), prepare_features(), resolve_target(), run_extras_pipeline() (+1 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.06
Nodes (25): blend_scores(), importance_report(), importance_scores(), rank_corr(), recency_sample_weights(), importance_frame(), backtest_records(), backtest_report() (+17 more)

### Community 17 - "DataFrame"
Cohesion: 0.26
Nodes (10): best_quali_seconds(), clean_practice_laps(), pole_seconds(), practice_features(), practice_session_frame(), load_completed_round(), load_upcoming_round(), _merge_weekend_features() (+2 more)

### Community 19 - "predict_extras.py"
Cohesion: 0.10
Nodes (17): _champion_history_frame(), collect_season(), _finished_like(), first_retirements(), is_sprint_weekend(), load_completed_round(), load_upcoming_round_prequali(), _merge_weekend_features() (+9 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "export_predictions.py"
Cohesion: 0.07
Nodes (31): backtest_summary(), championship_backtest(), championship_payload(), clean(), driver_rows(), export_championship(), export_extras(), build() (+23 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.08
Nodes (16): _isolated_model_cache(), _no_history_pool(), full_season(), upcoming(), _full_weekend(), season(), upcoming(), _strict_load() (+8 more)

### Community 23 - "refresh_data.py"
Cohesion: 0.11
Nodes (13): fastf1 gotchas, DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException, collect_year(), main(), missing_rounds() (+5 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.05
Nodes (35): format_params(), tune_classifier(), tune_hyperparameters(), vprint(), backtest_records(), backtest_report(), baseline_projection(), blend_projection() (+27 more)

### Community 25 - "predict_race.py"
Cohesion: 0.18
Nodes (13): add_upcoming_round(), backtest_report(), build_features(), collect_season(), final_report(), load_upcoming_round_checked(), load_upcoming_round_prequali(), main() (+5 more)

### Community 26 - "backtest_records"
Cohesion: 0.15
Nodes (9): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), predict_round(), target_rows(), train_model(), _train_rounds_count() (+1 more)

### Community 27 - "f1_common.py"
Cohesion: 0.09
Nodes (10): apply_model_cache(), canonical_team(), circuit_type_id(), collect_season(), normalise_event(), _prune_model_cache(), set_model_cache(), set_verbosity() (+2 more)

### Community 28 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "backtest_records"
Cohesion: 0.16
Nodes (8): backtest_records(), blend_frames(), blend_record(), final_predictions(), podium_points(), predict_round(), train_model(), usable_features()

### Community 32 - "test_data_bundle.py"
Cohesion: 0.18
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 33 - "webapp_common.py"
Cohesion: 0.10
Nodes (9): bold_row_style(), bundled_years(), model_profile_input(), on_community_cloud(), _parse_hex(), _relative_luminance(), season_inputs(), style_driver_team_columns() (+1 more)

### Community 34 - "pandas"
Cohesion: 0.12
Nodes (14): add_model_cache_args(), add_verbosity_args(), apply_verbosity(), add_championship_columns(), backtest_report(), build_features(), champion_history(), _hit_rate() (+6 more)

### Community 38 - "Architecture"
Cohesion: 0.10
Nodes (14): Architecture, _contrast(), driver_md(), drivers_md(), _fit_lightness(), position_css(), predicted_order_chart(), probability_chart() (+6 more)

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
Cohesion: 0.15
Nodes (8): What the Graph Captures, _load_cached_model(), make_classifier(), _model_cache_key(), setup(), train_or_load(), make_classifier(), Model profiles

### Community 44 - "with"
Cohesion: 0.20
Nodes (10): with, cache, if-no-files-found, key, name, path, python-version, ref (+2 more)

### Community 45 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 46 - "session_utc"
Cohesion: 0.28
Nodes (5): completed_rounds(), season_team_colors(), session_utc(), utc_now(), season_complete()

### Community 47 - "get_schedule"
Cohesion: 0.25
Nodes (4): get_schedule(), load_season(), run_championship_pipeline(), run_pipeline()

### Community 49 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 53 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 54 - "export"
Cohesion: 0.29
Nodes (7): OMP_NUM_THREADS, env, if, needs, runs-on, timeout-minutes, export

### Community 55 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 56 - "steps"
Cohesion: 0.47
Nodes (6): steps, steps, if, name, run, uses

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "final_report"
Cohesion: 0.33
Nodes (4): final_report(), importance_frame(), importance_report(), importance_scores()

### Community 59 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 63 - "Running the project"
Cohesion: 0.67
Nodes (3): CLI pipelines, Running the project, Streamlit app

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `predict_extras.py`, `refresh_data.py`, `predict_championship.py`, `predict_race.py`, `backtest_records`, `f1_common.py`, `team_colors`, `webapp_common.py`, `pandas`, `AGENTS.md`, `train_or_load`, `session_utc`, `get_schedule`, `fresh_modules`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052429667519181586 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `Architecture`, `predict_grid.py`, `AGENTS.md`, `capture_stdout`, `predict_custom_race.py`, `predict_championship.py`, `backtest_records`, `f1_common.py`, `backtest_records`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `train_or_load` to `Formula 1 Race & Grid Predictor`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._