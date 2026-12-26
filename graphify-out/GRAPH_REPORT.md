# Graph Report - Formula1RaceAndGridPredictor  (2026-12-25)

## Corpus Check
- 38 files · ~86,939 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 68 files seen (41%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1013 nodes · 2011 edges · 61 communities (49 shown, 12 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 150 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ae3d9c68`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- session_utc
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
- pathlib
- predict_extras.py
- test_f1_common.py
- load_completed_round
- predict_race.py
- refresh_data.py
- backtest_records
- backtest_records
- test_data_bundle.py
- f1_common.py
- team_colors
- _synthetic_training_set
- test_grid_pipeline.py
- main
- importance_scores
- webapp_common.py
- vprint
- Architecture
- load_training_seasons
- _loader_frame
- AGENTS.md
- train_or_load
- build_snapshots
- main
- pandas
- TODO / Ideas
- test_train_or_load_sample_weight_changes_key_and_reaches_the_fit
- recency_sample_weights
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_verbosity_flags_map_to_levels
- graphify — Codebase Knowledge Graph
- rank_corr
- Pipeline architecture
- fresh_modules
- _isolated_model_cache
- collect_season
- make_classifier
- _store_cached_model

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 73 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `_seasons()` - 19 edges
5. `train_or_load()` - 18 edges
6. `main()` - 18 edges
7. `main()` - 17 edges
8. `session_utc()` - 16 edges
9. `main()` - 16 edges
10. `capture_stdout()` - 16 edges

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

## Communities (61 total, 12 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (29): canonical_team(), backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team() (+21 more)

### Community 1 - "streamlit"
Cohesion: 0.10
Nodes (9): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox(), target_selectbox() (+1 more)

### Community 2 - "session_utc"
Cohesion: 0.15
Nodes (12): session_utc(), teammate_value(), utc_now(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), season_complete() (+4 more)

### Community 3 - "_schedule_row"
Cohesion: 0.13
Nodes (10): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), _boom() (+2 more)

### Community 4 - "predict_championship.py"
Cohesion: 0.29
Nodes (6): backtest_report(), _finished_like(), _first_correct(), _rate(), _season_points(), sprint_points_map()

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.14
Nodes (15): anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), final_predictions(), final_report(), load_upcoming_round() (+7 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.13
Nodes (15): CLI pipelines, Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License (+7 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.09
Nodes (23): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes(), test_complete_season_years_applies_the_completeness_rule() (+15 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.05
Nodes (14): test_pipeline_cli_help(), _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season() (+6 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.11
Nodes (13): capture_stdout(), _update_element(), write(), write_raw(), get_schedule(), load_season(), prepare_features(), resolve_target() (+5 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.13
Nodes (12): backtest_records(), backtest_report(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season() (+4 more)

### Community 17 - "DataFrame"
Cohesion: 0.18
Nodes (8): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), season_team_colors(), collect_season(), collect_season()

### Community 19 - "predict_extras.py"
Cohesion: 0.13
Nodes (13): actual_drivers(), backtest_records(), baseline_pick(), final_predictions(), final_report(), importance_frame(), importance_report(), importance_scores() (+5 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.10
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "load_completed_round"
Cohesion: 0.15
Nodes (11): best_quali_seconds(), pole_seconds(), _finished_like(), first_retirements(), load_completed_round(), load_upcoming_round(), _merge_weekend_features(), race_lap_facts() (+3 more)

### Community 22 - "predict_race.py"
Cohesion: 0.22
Nodes (14): backtest_report(), build_features(), load_completed_round(), load_upcoming_round(), load_upcoming_round_checked(), load_upcoming_round_prequali(), main(), _merge_weekend_features() (+6 more)

### Community 23 - "refresh_data.py"
Cohesion: 0.21
Nodes (7): fastf1 gotchas, collect_year(), main(), missing_rounds(), refresh_team_colors(), rounds_without_practice(), warn_missing_practice()

### Community 24 - "backtest_records"
Cohesion: 0.17
Nodes (8): backtest_records(), baseline_projection(), blend_projection(), final_predictions(), predict_snapshot(), _rank_frame(), train_model(), usable_features()

### Community 25 - "backtest_records"
Cohesion: 0.15
Nodes (9): backtest_records(), blend_frames(), blend_record(), final_predictions(), final_report(), podium_points(), predict_round(), train_model() (+1 more)

### Community 26 - "test_data_bundle.py"
Cohesion: 0.17
Nodes (8): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_bundled_team_colors_are_not_looked_up_again(), test_practice_gaps_are_reported()

### Community 27 - "f1_common.py"
Cohesion: 0.13
Nodes (4): apply_verbosity(), circuit_type_id(), normalise_event(), set_verbosity()

### Community 28 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.14
Nodes (13): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_classifier_reuses_the_cached_model(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), _counting_fit() (+5 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "main"
Cohesion: 0.16
Nodes (10): What the Graph Captures, add_model_cache_args(), add_verbosity_args(), apply_model_cache(), set_model_cache(), setup(), load_upcoming_round_checked(), load_upcoming_round_prequali() (+2 more)

### Community 32 - "importance_scores"
Cohesion: 0.18
Nodes (6): importance_report(), importance_scores(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 33 - "webapp_common.py"
Cohesion: 0.09
Nodes (10): bold_row_style(), bundled_years(), completed_round_numbers(), model_profile_input(), on_community_cloud(), _parse_hex(), _relative_luminance(), season_inputs() (+2 more)

### Community 34 - "vprint"
Cohesion: 0.20
Nodes (5): format_params(), tune_classifier(), tune_hyperparameters(), vprint(), final_report()

### Community 38 - "Architecture"
Cohesion: 0.12
Nodes (12): Architecture, _contrast(), driver_md(), drivers_md(), _fit_lightness(), predicted_order_chart(), probability_chart(), probability_css() (+4 more)

### Community 39 - "load_training_seasons"
Cohesion: 0.24
Nodes (6): bundled_season_years(), complete_season_years(), completed_season_rounds(), load_training_seasons(), schedule_loader(), read_season_csv()

### Community 40 - "_loader_frame"
Cohesion: 0.20
Nodes (10): _loader_frame(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), _stale(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 42 - "AGENTS.md"
Cohesion: 0.20
Nodes (8): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, make_model()

### Community 43 - "train_or_load"
Cohesion: 0.20
Nodes (6): Tests, _load_cached_model(), _model_cache_key(), train_or_load(), Model profiles, required_columns()

### Community 44 - "build_snapshots"
Cohesion: 0.22
Nodes (5): build_features(), build_snapshots(), _driver_snapshots(), _team_rounds(), _team_snapshots()

### Community 45 - "main"
Cohesion: 0.24
Nodes (5): collect_season(), load_feature_seasons(), main(), resolve_target(), season_is_complete()

### Community 46 - "pandas"
Cohesion: 0.14
Nodes (12): add_championship_columns(), backtest_report(), build_features(), champion_history(), _champion_history_frame(), _hit_rate(), load_upcoming_round_prequali(), main() (+4 more)

### Community 47 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 49 - "recency_sample_weights"
Cohesion: 0.22
Nodes (4): recency_sample_weights(), round_key(), train_model(), usable_features()

### Community 53 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 54 - "rank_corr"
Cohesion: 0.29
Nodes (4): blend_scores(), rank_corr(), blend_frames(), blend_record()

### Community 55 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 56 - "fresh_modules"
Cohesion: 0.40
Nodes (3): Web app verification, fresh_modules(), _stamp()

### Community 58 - "collect_season"
Cohesion: 0.40
Nodes (3): collect_season(), collect_season(), stale_rounds()

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `session_utc`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `predict_extras.py`, `load_completed_round`, `backtest_records`, `f1_common.py`, `team_colors`, `main`, `webapp_common.py`, `vprint`, `AGENTS.md`, `train_or_load`, `build_snapshots`, `main`, `pandas`, `recency_sample_weights`, `rank_corr`, `fresh_modules`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05438184663536776 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `vprint`, `Architecture`, `predict_grid.py`, `f1_common.py`, `AGENTS.md`, `recency_sample_weights`, `predict_extras.py`, `backtest_records`, `backtest_records`, `make_classifier`, `_store_cached_model`, `main`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `Formula 1 Race & Grid Predictor` connect `Formula 1 Race & Grid Predictor` to `train_or_load`, `Pipeline architecture`, `TODO / Ideas`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `session_utc` be split into smaller, more focused modules?**
  _Cohesion score 0.14619883040935672 - nodes in this community are weakly interconnected._