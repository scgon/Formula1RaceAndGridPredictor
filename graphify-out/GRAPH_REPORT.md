# Graph Report - Formula1RaceAndGridPredictor  (2026-12-30)

## Corpus Check
- 72 files · ~137,663 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .csv 22, (none) 3, .ipynb 3)
- WARNING: 31 of 117 files seen (26%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1781 nodes · 3971 edges · 97 communities (74 shown, 23 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 251 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `141b8f75`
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
- test_baselines.py
- compare.py
- numpy
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- test_milestone_odds.py
- test_retirements.py
- predict_race.py
- predict_extras.py
- backtest_records
- bench.py
- _synthetic_training_set
- test_grid_pipeline.py
- AGENTS.md
- RateLimitExceededError
- webapp_common.py
- export_predictions.py
- readable_color
- wait-on-limit
- sys
- importance_scores
- graphify — Codebase Knowledge Graph
- with
- _loader_frame
- f1_common.py
- vprint
- milestone_odds.py
- test_practice_mirror.py
- compare.py
- test_data_bundle.py
- test_verbosity_flags_map_to_levels
- test_win_odds.py
- export
- test_train_seasons.py
- steps
- on
- backtest_records
- FirstOut
- test_refresh_data.py
- retirement_odds/compare.py
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- pandas
- predict_championship.py
- fetch_pyodide.py
- fit_weights
- win_odds.py
- milestone_models/compare.py
- TODO / Ideas
- PlaceOdds
- comment
- build_features
- Pipeline architecture
- train_model
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others
- comment_on_deploy.py
- team_colors
- _recheck
- TitleRace
- test_export_of_a_season_opener
- test_exported_custom_race_runs_on_its_own
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- test_train_seasons_caption_takes_numpy_targets
- test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails

## God Nodes (most connected - your core abstractions)
1. `h()` - 66 edges
2. `td()` - 29 edges
3. `table()` - 23 edges
4. `th()` - 23 edges
5. `plural()` - 22 edges
6. `vprint()` - 21 edges
7. `total()` - 20 edges
8. `_seasons()` - 19 edges
9. `driverTag()` - 19 edges
10. `percent()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `season_is_complete()`  [INFERRED]
  AGENTS.md → pipelines/predict_championship.py
- `Architecture` --references--> `_add_absentees()`  [INFERRED]
  AGENTS.md → pipelines/predict_championship.py
- `Architecture` --references--> `build_snapshots()`  [INFERRED]
  AGENTS.md → pipelines/predict_championship.py
- `Architecture` --references--> `load_feature_seasons()`  [INFERRED]
  AGENTS.md → pipelines/predict_championship.py
- `Architecture` --references--> `_rank_frame()`  [INFERRED]
  AGENTS.md → pipelines/predict_championship.py

## Import Cycles
- None detected.

## Communities (97 total, 23 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 1 - "Architecture"
Cohesion: 0.08
Nodes (16): Architecture, add_verbosity_args(), completed_rounds(), opener_pending(), season_team_colors(), session_utc(), utc_now(), season_complete() (+8 more)

### Community 2 - "pytest"
Cohesion: 0.09
Nodes (20): _isolated_model_cache(), _no_history_pool(), _no_remembered_practice(), _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool(), _assert_backtest_from_round_one() (+12 more)

### Community 3 - "_schedule_row"
Cohesion: 0.12
Nodes (9): _collect_failing(), _schedule_row(), test_collect_season_caps_the_total_backoff(), test_collect_season_does_not_retry_unavailable_data(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_stops_soft_on_the_rate_limit(), test_collect_season_with_nothing_completed(), test_completed_rounds_respects_the_three_hour_buffer() (+1 more)

### Community 4 - "common.js"
Cohesion: 0.07
Nodes (132): KINDS, MODELS, number(), pointsTable(), record(), settled(), standings(), titlePicks() (+124 more)

### Community 5 - "refresh-data.yml"
Cohesion: 0.18
Nodes (11): concurrency, cancel-in-progress, group, jobs, refresh, name, permissions, contents (+3 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.07
Nodes (31): add_model_cache_args(), add_train_seasons_args(), format_params(), previous_season_data(), rank_corr(), setup(), trains_on_both(), add_upcoming_round() (+23 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.06
Nodes (29): _bundle(), _bundled_rounds(), _extras_features(), _podium_run(), _race_season_raw(), _stub_ergast(), _stub_sessions(), test_actual_drivers_is_a_set_of_achievers() (+21 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.12
Nodes (16): CLI pipelines, Codebase knowledge graph, Data and caching model, Feature sets and project logic, Formula 1 Race & Grid Predictor, Future work / backlog, Important project files, License (+8 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.08
Nodes (25): _raw_season(), _seasons(), test_2020_champion_is_in_the_round_he_missed(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_carry_blend_fields(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_blend_projection_averages_both_lanes() (+17 more)

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.09
Nodes (18): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_backtest_records_carry_blend_pts(), test_blend_drivers_is_the_nan_aware_mean(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shift_and_leakage(), test_build_features_teammate_h2h_experience_and_circuit() (+10 more)

### Community 15 - "capture_stdout"
Cohesion: 0.11
Nodes (14): capture_stdout(), _update_element(), write(), write_raw(), entrants_assumed(), get_schedule(), load_season(), prepare_features() (+6 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.21
Nodes (7): backtest_report(), bundled_years(), importance_frame(), load_data(), load_season(), main(), _season_rounds()

### Community 17 - "test_baselines.py"
Cohesion: 0.09
Nodes (14): grid_records(), order(), podium_points(), points_before(), previous_value(), race_records(), rank_corr(), season_average_before() (+6 more)

### Community 18 - "compare.py"
Cohesion: 0.20
Nodes (9): fastf1 gotchas, collect_year(), fill_missing_practice(), main(), missing_rounds(), recent_rounds(), refresh_team_colors(), rounds_without_practice() (+1 more)

### Community 19 - "numpy"
Cohesion: 0.13
Nodes (11): add_odds(), chances(), expected_finish(), _fit_logistic(), history(), learnable(), _logit(), _race_weights() (+3 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.16
Nodes (10): _keys(), _script(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_offer_the_training_seasons(), test_pages_share_the_navigation(), test_podium_points_match_the_pipeline(), test_race_page_offers_retirement_odds() (+2 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.14
Nodes (10): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export(), test_grid_export() (+2 more)

### Community 23 - "test_milestone_odds.py"
Cohesion: 0.12
Nodes (8): _contests(), _pole_chances(), season(), test_a_fast_final_practice_raises_the_pole_chance(), test_chances_add_up_to_the_places_there_are(), test_fit_finds_the_weights_that_made_the_winners(), test_fit_settles_when_a_plain_newton_step_overshoots(), test_the_pole_does_without_final_practice_where_there_was_none()

### Community 24 - "test_retirements.py"
Cohesion: 0.17
Nodes (9): _no_bundled_seasons(), _season(), test_a_race_that_has_not_run_gets_odds_too(), test_before_qualifying_the_direct_model_predicts_alone(), test_odds_are_higher_for_a_team_that_keeps_breaking_down(), test_odds_only_know_the_rounds_before(), test_odds_use_the_seasons_before(), test_predictions_with_and_without_the_odds() (+1 more)

### Community 25 - "predict_race.py"
Cohesion: 0.08
Nodes (27): add_chances(), add_retirement_odds(), add_upcoming_round(), backtest_records(), backtest_report(), blend_frames(), blend_record(), build_features() (+19 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.08
Nodes (24): add_championship_columns(), backtest_report(), build_features(), _bundled_milestones(), collect_season(), final_report(), _finished_like(), first_retirements() (+16 more)

### Community 27 - "backtest_records"
Cohesion: 0.22
Nodes (5): backtest_records(), blend_frames(), blend_record(), custom_predictions(), predict_rows()

### Community 28 - "bench.py"
Cohesion: 0.23
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.12
Nodes (12): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), test_train_or_load_sample_weight_changes_key_and_reaches_the_fit(), test_train_or_load_survives_a_corrupt_cache_entry() (+4 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "AGENTS.md"
Cohesion: 0.15
Nodes (10): Commands, Determinism, Environment, File layout, graphify, Notebook verification, Repo, Tests (+2 more)

### Community 32 - "RateLimitExceededError"
Cohesion: 0.22
Nodes (4): DataNotLoadedError, ErgastError, RateLimitExceededError, RequestException

### Community 33 - "webapp_common.py"
Cohesion: 0.06
Nodes (21): bold_row_style(), bundled_years(), completed_round_numbers(), degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander() (+13 more)

### Community 34 - "export_predictions.py"
Cohesion: 0.05
Nodes (41): backtest_summary(), baselines_payload(), championship_backtest(), championship_payload(), clean(), custom_payload(), driver_rows(), export_baselines() (+33 more)

### Community 38 - "readable_color"
Cohesion: 0.13
Nodes (8): _contrast(), _fit_lightness(), _parse_hex(), predicted_order_chart(), probability_css(), readable_color(), _relative_luminance(), theme_is_dark()

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "sys"
Cohesion: 0.11
Nodes (4): Web app verification, fresh_modules(), _stamp(), pace()

### Community 42 - "importance_scores"
Cohesion: 0.10
Nodes (11): blend_scores(), importance_report(), importance_scores(), recency_sample_weights(), round_fit_options(), importance_frame(), blend_frames(), importance_frame() (+3 more)

### Community 43 - "graphify — Codebase Knowledge Graph"
Cohesion: 0.25
Nodes (8): Build / Update, Corpus Coverage, Fast Path (Existing Graph), graphify — Codebase Knowledge Graph, Querying, Setup (one-time per machine), Tips, When to use it

### Community 44 - "with"
Cohesion: 0.17
Nodes (12): with, cache, fetch-depth, if-no-files-found, key, name, node-version, path (+4 more)

### Community 45 - "_loader_frame"
Cohesion: 0.17
Nodes (10): _loader_frame(), _penalised(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.07
Nodes (21): apply_model_cache(), apply_verbosity(), backtest_previous(), best_quali_seconds(), canonical_team(), clean_practice_laps(), collect_season(), _keep_cached_columns() (+13 more)

### Community 47 - "vprint"
Cohesion: 0.12
Nodes (10): What the Graph Captures, _load_cached_model(), _model_cache_key(), _prune_model_cache(), _store_cached_model(), train_or_load(), tune_hyperparameters(), vprint() (+2 more)

### Community 48 - "milestone_odds.py"
Cohesion: 0.22
Nodes (7): decayed_mean(), _gap(), _practice(), _session(), sessions(), _start(), timeline()

### Community 49 - "test_practice_mirror.py"
Cohesion: 0.16
Nodes (9): _Response, _serve(), _Session, test_event_names_are_quoted(), test_fallback_equals_the_features_collected_from_fastf1(), test_fastf1_laps_win_and_sessions_are_loaded_once(), test_mirror_only_never_loads_from_fastf1(), test_missing_or_broken_files_mean_no_data() (+1 more)

### Community 50 - "compare.py"
Cohesion: 0.20
Nodes (7): load(), main(), make_train_model(), paired(), patched(), report(), run()

### Community 51 - "test_data_bundle.py"
Cohesion: 0.21
Nodes (9): _bundled(), test_bundled_rounds_name_every_driver(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_milestone_and_qualifying_files_agree_on_final_practice(), test_race_and_qualifying_files_agree_on_every_round(), test_team_colors_bundle_is_wellformed() (+1 more)

### Community 53 - "test_win_odds.py"
Cohesion: 0.24
Nodes (8): _no_bundled_seasons(), _season(), test_a_race_without_a_grid_goes_by_form(), test_bundled_seasons_are_learned_from(), test_the_odds_add_up_and_favor_the_front(), test_the_odds_only_see_earlier_rounds(), test_the_predicted_order_does_not_depend_on_them(), _without_result()

### Community 54 - "export"
Cohesion: 0.22
Nodes (9): OMP_NUM_THREADS, env, if, needs, outputs, runs-on, timeout-minutes, export (+1 more)

### Community 55 - "test_train_seasons.py"
Cohesion: 0.13
Nodes (11): bundled(), _season(), test_a_renamed_team_keeps_one_id(), test_every_exported_backtest_covers_the_first_rounds(), test_export_opens_the_season_on_its_first_weekend(), test_pooled_rounds_share_ids_and_never_leak(), test_round_one_needs_the_previous_season(), test_the_backtest_opens_with_the_previous_season() (+3 more)

### Community 56 - "steps"
Cohesion: 0.44
Nodes (9): steps, steps, steps, steps, id, if, name, run (+1 more)

### Community 57 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, branches, paths, cron

### Community 58 - "backtest_records"
Cohesion: 0.16
Nodes (9): actual_drivers(), backtest_records(), baseline_picks(), final_predictions(), pick_count(), predict_round(), predictor(), share_right() (+1 more)

### Community 59 - "FirstOut"
Cohesion: 0.17
Nodes (3): FirstOut, Fitted, _log_loss()

### Community 60 - "test_refresh_data.py"
Cohesion: 0.24
Nodes (6): _schedule(), test_bundled_team_colors_are_not_looked_up_again(), test_filling_practice_changes_nothing_else(), test_only_recently_completed_rounds_are_rechecked(), test_practice_gaps_are_reported(), test_refresh_rechecks_recent_rounds_of_a_complete_season()

### Community 61 - "retirement_odds/compare.py"
Cohesion: 0.33
Nodes (6): before_quali(), chance_report(), interval(), main(), order_report(), season()

### Community 63 - "env"
Cohesion: 0.18
Nodes (11): ACCOUNT, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, DEPLOY_RESULT, DEPLOYED, EXPORT_RESULT, EXPORTED_COMMIT, GH_TOKEN (+3 more)

### Community 64 - "deploy"
Cohesion: 0.20
Nodes (10): environment, if, needs, outputs, runs-on, timeout-minutes, name, url (+2 more)

### Community 65 - "custom-worker.js"
Cohesion: 0.83
Nodes (3): download(), prepare(), step()

### Community 66 - "full_season"
Cohesion: 0.19
Nodes (7): full_season(), upcoming(), _full_weekend(), season(), upcoming(), test_the_new_season_replaces_the_old_after_its_first_race(), _weekend()

### Community 67 - "pandas"
Cohesion: 0.11
Nodes (10): interval(), main(), report(), scores(), season(), simulated(), merge_practice(), _merge_weekend_features() (+2 more)

### Community 68 - "predict_championship.py"
Cohesion: 0.06
Nodes (31): _add_absentees(), backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years() (+23 more)

### Community 69 - "fetch_pyodide.py"
Cohesion: 0.27
Nodes (3): fetch(), main(), package_files()

### Community 70 - "fit_weights"
Cohesion: 0.22
Nodes (5): fit_weights(), loss(), chances(), softmax(), top_three()

### Community 71 - "win_odds.py"
Cohesion: 0.27
Nodes (4): add_win_odds(), _fit(), past_races(), _races()

### Community 72 - "milestone_models/compare.py"
Cohesion: 0.33
Nodes (3): interval(), main(), season()

### Community 73 - "TODO / Ideas"
Cohesion: 0.22
Nodes (6): Data / features, Engineering, Maybe / exploratory, Modeling, TODO / Ideas, Web app

### Community 75 - "comment"
Cohesion: 0.25
Nodes (8): continue-on-error, if, needs, permissions, runs-on, timeout-minutes, comment, pull-requests

### Community 76 - "build_features"
Cohesion: 0.25
Nodes (4): circuit_type_id(), normalise_event(), build_features(), normalise_event()

### Community 77 - "Pipeline architecture"
Cohesion: 0.29
Nodes (7): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), Pipeline architecture

### Community 78 - "train_model"
Cohesion: 0.25
Nodes (4): custom_features(), round_key(), train_model(), usable_features()

### Community 81 - "comment_on_deploy.py"
Cohesion: 0.07
Nodes (24): api(), bot_comments(), failed_body(), fixed_body(), git_ok(), live_body(), main(), merged_pulls() (+16 more)

### Community 82 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 83 - "_recheck"
Cohesion: 0.40
Nodes (3): _recheck(), test_collect_season_keeps_saved_rows_when_the_recheck_fails(), test_collect_season_rechecks_saved_rounds()

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `common.js`, `predict_grid.py`, `capture_stdout`, `predict_custom_race.py`, `numpy`, `predict_race.py`, `predict_extras.py`, `backtest_records`, `AGENTS.md`, `RateLimitExceededError`, `webapp_common.py`, `export_predictions.py`, `readable_color`, `sys`, `importance_scores`, `f1_common.py`, `vprint`, `milestone_odds.py`, `backtest_records`, `FirstOut`, `predict_championship.py`, `fetch_pyodide.py`, `fit_weights`, `PlaceOdds`, `build_features`, `train_model`, `team_colors`, `TitleRace`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Are the 100 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 100 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0547945205479452 - nodes in this community are weakly interconnected._
- **Why does `jobs` connect `refresh-data.yml` to `export`, `deploy`, `comment`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Should `Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.08172043010752689 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `Architecture`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.09024390243902439 - nodes in this community are weakly interconnected._