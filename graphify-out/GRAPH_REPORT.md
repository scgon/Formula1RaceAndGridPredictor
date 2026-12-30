# Graph Report - Formula1RaceAndGridPredictor  (2026-12-30)

## Corpus Check
- 72 files · ~137,342 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 38 file(s) not represented in the graph (top: .csv 29, (none) 3, .ipynb 3)
- WARNING: 38 of 124 files seen (31%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1775 nodes · 3964 edges · 101 communities (77 shown, 24 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 251 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `adceb001`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- export_championship
- team_colors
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
- retirements.py
- test_baselines.py
- compare.py
- fastf1
- test_f1_common.py
- test_static_site.py
- test_export_predictions.py
- test_comment_on_deploy.py
- predict_championship.py
- predict_race.py
- predict_extras.py
- predict_custom_race.py
- bench.py
- _synthetic_training_set
- test_grid_pipeline.py
- AGENTS.md
- export_predictions.py
- session_utc
- clean
- _fit_lightness
- wait-on-limit
- webapp_common.py
- importance_scores
- vprint
- with
- _loader_frame
- f1_common.py
- test_retirements.py
- test_milestone_odds.py
- test_practice_mirror.py
- compare.py
- argparse
- test_verbosity_flags_map_to_levels
- milestone_odds.py
- export
- test_train_seasons.py
- steps
- on
- test_data_bundle.py
- fit_weights
- predict_fantasy.py
- backtest_records
- worker.js
- env
- deploy
- custom-worker.js
- full_season
- parametrize
- test_refresh_data.py
- fetch_pyodide.py
- numpy
- milestone_models/compare.py
- PlaceOdds
- comment
- conftest.py
- TitleRace
- test_custom_race_pipeline.py
- test_win_odds.py
- _bundle
- test_failed_run_keeps_the_previous_export
- test_one_failing_pipeline_does_not_stop_the_others
- pathlib
- _stub_sessions
- _recheck
- test_export_of_a_season_opener
- style_driver_team_columns
- _stub_ergast
- win_odds.py
- test_exported_custom_race_runs_on_its_own
- test_blend_scores_is_the_nan_aware_mean
- test_model_cache_flags_map_to_enabled_state
- position
- _retired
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
- `Determinism` --references--> `make_model()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Model profiles` --references--> `train_or_load()`  [INFERRED]
  README.md → pipelines/f1_common.py
- `Architecture` --references--> `sessions()`  [INFERRED]
  AGENTS.md → pipelines/milestone_odds.py
- `Architecture` --references--> `fit_weights()`  [INFERRED]
  AGENTS.md → pipelines/milestone_odds.py
- `Architecture` --references--> `top_three()`  [INFERRED]
  AGENTS.md → pipelines/milestone_odds.py

## Import Cycles
- None detected.

## Communities (101 total, 24 thin omitted)

### Community 0 - "export_championship"
Cohesion: 0.12
Nodes (15): export_by_seasons(), add(), export_championship(), export_extras(), export_fantasy(), export_grid(), export_race(), export_weekends() (+7 more)

### Community 1 - "team_colors"
Cohesion: 0.29
Nodes (3): _bundled_team_colors(), expand_team_aliases(), team_colors()

### Community 2 - "pytest"
Cohesion: 0.19
Nodes (13): _assert_backtest_from_round_one(), _completed_target_label(), _custom_race_rounds(), test_championship_page_constructors_run(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_custom_race_page_uses_each_rounds_own_line_up(), test_extras_champion_page_full_run_on_a_completed_season() (+5 more)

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
Cohesion: 0.11
Nodes (17): add_upcoming_round(), anchor_value(), backtest_records(), backtest_report(), blend_frames(), blend_record(), final_predictions(), importance_frame() (+9 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.09
Nodes (16): _features_frame(), _raw_season(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_handles_mid_season_driver_swaps(), test_build_features_shifts_history_by_one_round(), test_build_features_tracks_experience_and_head_to_head(), test_final_predictions_models_blend_reports_the_blend_alone() (+8 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.11
Nodes (11): _extras_features(), _podium_run(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points(), test_add_championship_columns_pre_round_one_standings(), test_add_championship_columns_standings_and_label(), test_add_championship_columns_unknown_label_while_the_season_runs(), test_podium_backtest_scores_three_picks_on_both_sides() (+3 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.06
Nodes (30): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), CLI pipelines, Codebase knowledge graph (+22 more)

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
Cohesion: 0.11
Nodes (14): capture_stdout(), _update_element(), write(), write_raw(), entrants_assumed(), get_schedule(), load_season(), prepare_features() (+6 more)

### Community 16 - "retirements.py"
Cohesion: 0.13
Nodes (9): add_odds(), expected_finish(), _fit_logistic(), history(), learnable(), _logit(), retired(), _round_odds() (+1 more)

### Community 17 - "test_baselines.py"
Cohesion: 0.09
Nodes (14): grid_records(), order(), podium_points(), points_before(), previous_value(), race_records(), rank_corr(), season_average_before() (+6 more)

### Community 18 - "compare.py"
Cohesion: 0.11
Nodes (14): fastf1 gotchas, Tests, ErgastError, RateLimitExceededError, RequestException, collect_year(), fill_missing_practice(), main() (+6 more)

### Community 19 - "fastf1"
Cohesion: 0.16
Nodes (11): best_quali_seconds(), pole_seconds(), first_retirements(), load_completed_round(), load_upcoming_round(), merge_practice(), _merge_weekend_features(), race_lap_facts() (+3 more)

### Community 20 - "test_f1_common.py"
Cohesion: 0.09
Nodes (3): _quali_results(), test_best_quali_seconds(), test_pole_seconds()

### Community 21 - "test_static_site.py"
Cohesion: 0.15
Nodes (10): _keys(), _script(), test_every_feature_has_a_readable_name(), test_every_milestone_and_championship_has_a_page(), test_pages_offer_the_training_seasons(), test_pages_share_the_navigation(), test_podium_points_match_the_pipeline(), test_race_page_offers_retirement_odds() (+2 more)

### Community 22 - "test_export_predictions.py"
Cohesion: 0.14
Nodes (10): _strict_load(), test_championship_export(), test_custom_export_lists_every_race(), test_every_completed_round_is_exported(), test_exports_latest_and_next(), test_extras_export(), test_fantasy_export(), test_grid_export() (+2 more)

### Community 23 - "test_comment_on_deploy.py"
Cohesion: 0.07
Nodes (24): api(), bot_comments(), failed_body(), fixed_body(), git_ok(), live_body(), main(), merged_pulls() (+16 more)

### Community 24 - "predict_championship.py"
Cohesion: 0.06
Nodes (32): backtest_records(), backtest_report(), baseline_projection(), blend_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season() (+24 more)

### Community 25 - "predict_race.py"
Cohesion: 0.07
Nodes (33): opener_pending(), previous_season_data(), utc_now(), opener_ready(), add_chances(), add_retirement_odds(), add_upcoming_round(), backtest_report() (+25 more)

### Community 26 - "predict_extras.py"
Cohesion: 0.14
Nodes (14): add_championship_columns(), backtest_report(), build_features(), collect_season(), final_report(), _hit_rate(), importance_frame(), importance_report() (+6 more)

### Community 27 - "predict_custom_race.py"
Cohesion: 0.09
Nodes (19): Architecture, add_model_cache_args(), circuit_type_id(), normalise_event(), backtest_report(), blend_frames(), build_features(), bundled_years() (+11 more)

### Community 28 - "bench.py"
Cohesion: 0.22
Nodes (4): environment(), grid_order(), run_case(), run_tuning_sample()

### Community 29 - "_synthetic_training_set"
Cohesion: 0.12
Nodes (12): _synthetic_training_set(), test_train_or_load_cache_keys_separate_lanes_and_data(), test_train_or_load_fits_and_caches_under_fast_profile(), test_train_or_load_ignores_an_unwritable_cache_dir(), test_train_or_load_optimized_profile_skips_the_tuner_on_a_hit(), test_train_or_load_reuses_the_cached_model_without_refitting(), test_train_or_load_sample_weight_changes_key_and_reaches_the_fit(), test_train_or_load_survives_a_corrupt_cache_entry() (+4 more)

### Community 30 - "test_grid_pipeline.py"
Cohesion: 0.18
Nodes (9): _features_frame(), test_backtest_records_carry_blend_fields(), test_blend_averages_both_lanes_projections(), test_build_features_teammate_h2h_and_experience(), test_train_and_predict_anchor_mode(), test_train_and_predict_direct_mode(), test_train_model_requires_training_data(), test_train_model_weights_recent_rounds_higher() (+1 more)

### Community 31 - "AGENTS.md"
Cohesion: 0.12
Nodes (15): Build / Update, Commands, Corpus Coverage, Determinism, Environment, Fast Path (Existing Graph), File layout, graphify (+7 more)

### Community 32 - "export_predictions.py"
Cohesion: 0.18
Nodes (6): baselines_payload(), export_baselines(), export_custom(), export_kind(), main(), write_json()

### Community 33 - "session_utc"
Cohesion: 0.29
Nodes (8): session_utc(), is_sprint_weekend(), practice_done_by(), _prequali_note(), resolve_target(), _upcoming_quali_mode(), practice_done_by(), resolve_target()

### Community 34 - "clean"
Cohesion: 0.11
Nodes (15): backtest_summary(), championship_payload(), clean(), build(), extras_payload(), fantasy_payload(), grid_payload(), grid_summary() (+7 more)

### Community 38 - "_fit_lightness"
Cohesion: 0.07
Nodes (15): Web app verification, fresh_modules(), _stamp(), _contrast(), driver_md(), drivers_md(), _fit_lightness(), _parse_hex() (+7 more)

### Community 39 - "wait-on-limit"
Cohesion: 0.18
Nodes (11): wait-on-limit, years, workflow_dispatch, default, description, required, type, inputs (+3 more)

### Community 40 - "webapp_common.py"
Cohesion: 0.05
Nodes (22): bold_row_style(), bundled_years(), completed_round_numbers(), degenerate_backtest_note(), degenerate_training_note(), early_rounds_note(), first_backtest_auto(), first_backtest_control() (+14 more)

### Community 42 - "importance_scores"
Cohesion: 0.10
Nodes (11): backtest_previous(), blend_scores(), format_params(), importance_report(), importance_scores(), make_model(), recency_sample_weights(), round_fit_options() (+3 more)

### Community 43 - "vprint"
Cohesion: 0.09
Nodes (16): What the Graph Captures, _load_cached_model(), _model_cache_key(), _prune_model_cache(), rank_corr(), setup(), _store_cached_model(), train_or_load() (+8 more)

### Community 44 - "with"
Cohesion: 0.17
Nodes (12): with, cache, fetch-depth, if-no-files-found, key, name, node-version, path (+4 more)

### Community 45 - "_loader_frame"
Cohesion: 0.17
Nodes (10): _loader_frame(), _penalised(), test_collect_season_refetches_an_incomplete_cached_round(), _load(), test_collect_season_retries_transient_load_failures(), _flaky(), test_collect_season_reuses_cached_rounds_and_appends_new_ones(), _load() (+2 more)

### Community 46 - "f1_common.py"
Cohesion: 0.06
Nodes (24): add_train_seasons_args(), add_verbosity_args(), apply_model_cache(), apply_verbosity(), canonical_team(), clean_practice_laps(), collect_season(), completed_rounds() (+16 more)

### Community 47 - "test_retirements.py"
Cohesion: 0.17
Nodes (9): _no_bundled_seasons(), _season(), test_a_race_that_has_not_run_gets_odds_too(), test_before_qualifying_the_direct_model_predicts_alone(), test_odds_are_higher_for_a_team_that_keeps_breaking_down(), test_odds_only_know_the_rounds_before(), test_odds_use_the_seasons_before(), test_predictions_with_and_without_the_odds() (+1 more)

### Community 48 - "test_milestone_odds.py"
Cohesion: 0.12
Nodes (8): _contests(), _pole_chances(), season(), test_a_fast_final_practice_raises_the_pole_chance(), test_chances_add_up_to_the_places_there_are(), test_fit_finds_the_weights_that_made_the_winners(), test_fit_settles_when_a_plain_newton_step_overshoots(), test_the_pole_does_without_final_practice_where_there_was_none()

### Community 49 - "test_practice_mirror.py"
Cohesion: 0.15
Nodes (9): _Response, _serve(), _Session, test_event_names_are_quoted(), test_fallback_equals_the_features_collected_from_fastf1(), test_fastf1_laps_win_and_sessions_are_loaded_once(), test_mirror_only_never_loads_from_fastf1(), test_missing_or_broken_files_mean_no_data() (+1 more)

### Community 50 - "compare.py"
Cohesion: 0.20
Nodes (7): load(), main(), make_train_model(), paired(), patched(), report(), run()

### Community 51 - "argparse"
Cohesion: 0.33
Nodes (6): before_quali(), chance_report(), interval(), main(), order_report(), season()

### Community 53 - "milestone_odds.py"
Cohesion: 0.22
Nodes (7): decayed_mean(), _gap(), _practice(), _session(), sessions(), _start(), timeline()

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

### Community 58 - "test_data_bundle.py"
Cohesion: 0.28
Nodes (9): _bundled(), test_bundled_rounds_name_every_driver(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_milestone_and_qualifying_files_agree_on_final_practice(), test_race_and_qualifying_files_agree_on_every_round(), test_team_colors_bundle_is_wellformed() (+1 more)

### Community 59 - "fit_weights"
Cohesion: 0.10
Nodes (8): FirstOut, fit_weights(), loss(), Fitted, _log_loss(), chances(), softmax(), top_three()

### Community 60 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (32): backtest_records(), backtest_report(), blend_drivers(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+24 more)

### Community 61 - "backtest_records"
Cohesion: 0.16
Nodes (9): actual_drivers(), backtest_records(), baseline_picks(), final_predictions(), pick_count(), predict_round(), predictor(), share_right() (+1 more)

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

### Community 67 - "parametrize"
Cohesion: 0.20
Nodes (7): _bundled_rounds(), test_every_entrant_is_a_candidate_before_qualifying(), test_finished_like(), test_nothing_to_learn_from_is_an_error_not_a_crash(), test_sprint_points_scheme_by_era(), test_the_backtest_learns_only_from_what_came_before(), test_the_derived_milestones_match_the_stored_ones()

### Community 68 - "test_refresh_data.py"
Cohesion: 0.24
Nodes (6): _schedule(), test_bundled_team_colors_are_not_looked_up_again(), test_filling_practice_changes_nothing_else(), test_only_recently_completed_rounds_are_rechecked(), test_practice_gaps_are_reported(), test_refresh_rechecks_recent_rounds_of_a_complete_season()

### Community 69 - "fetch_pyodide.py"
Cohesion: 0.31
Nodes (3): fetch(), main(), package_files()

### Community 70 - "numpy"
Cohesion: 0.20
Nodes (8): interval(), main(), report(), scores(), season(), simulated(), chances(), _race_weights()

### Community 71 - "milestone_models/compare.py"
Cohesion: 0.33
Nodes (3): interval(), main(), season()

### Community 73 - "comment"
Cohesion: 0.25
Nodes (8): continue-on-error, if, needs, permissions, runs-on, timeout-minutes, comment, pull-requests

### Community 74 - "conftest.py"
Cohesion: 0.28
Nodes (3): _isolated_model_cache(), _no_history_pool(), _no_remembered_practice()

### Community 76 - "test_custom_race_pipeline.py"
Cohesion: 0.36
Nodes (4): _season(), test_build_features_teammate_h2h_experience_and_circuit(), test_h2h_stays_within_a_season(), test_train_model_weights_recent_rounds_across_the_pool()

### Community 77 - "test_win_odds.py"
Cohesion: 0.24
Nodes (8): _no_bundled_seasons(), _season(), test_a_race_without_a_grid_goes_by_form(), test_bundled_seasons_are_learned_from(), test_the_odds_add_up_and_favor_the_front(), test_the_odds_only_see_earlier_rounds(), test_the_predicted_order_does_not_depend_on_them(), _without_result()

### Community 78 - "_bundle"
Cohesion: 0.29
Nodes (5): _bundle(), _race_season_raw(), test_champion_backtest_and_final_prediction(), test_past_seasons_derive_the_milestones_the_race_files_do_not_store(), test_past_seasons_pools_the_earlier_seasons()

### Community 82 - "_stub_sessions"
Cohesion: 0.33
Nodes (3): _stub_sessions(), test_load_completed_round_builds_labels_without_lap_data(), test_load_completed_round_waits_for_the_quali_classification()

### Community 83 - "_recheck"
Cohesion: 0.40
Nodes (3): _recheck(), test_collect_season_keeps_saved_rows_when_the_recheck_fails(), test_collect_season_rechecks_saved_rounds()

### Community 85 - "style_driver_team_columns"
Cohesion: 0.40
Nodes (3): style_driver_team_columns(), team_by_driver(), team_css()

### Community 87 - "_stub_ergast"
Cohesion: 0.50
Nodes (3): _stub_ergast(), test_race_lap_facts_reads_laps_and_fastest_lap(), test_race_lap_facts_rejects_an_unpublished_classification()

### Community 88 - "win_odds.py"
Cohesion: 0.27
Nodes (4): add_win_odds(), _fit(), past_races(), _races()

### Community 97 - "position"
Cohesion: 0.22
Nodes (5): championship_backtest(), custom_payload(), driver_rows(), lane_predictions(), position()

### Community 98 - "_retired"
Cohesion: 0.33
Nodes (3): _bundled_milestones(), _finished_like(), _retired()

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `predict_custom_race.py` to `team_colors`, `common.js`, `capture_stdout`, `retirements.py`, `fastf1`, `predict_championship.py`, `predict_race.py`, `predict_extras.py`, `AGENTS.md`, `session_utc`, `clean`, `_fit_lightness`, `webapp_common.py`, `importance_scores`, `vprint`, `f1_common.py`, `milestone_odds.py`, `fit_weights`, `predict_fantasy.py`, `backtest_records`, `fetch_pyodide.py`, `numpy`, `PlaceOdds`, `TitleRace`, `style_driver_team_columns`, `_retired`?**
  _High betweenness centrality (0.190) - this node is a cross-community bridge._
- **Are the 99 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 99 INFERRED edges - model-reasoned connections that need verification._
- **Should `export_championship` be split into smaller, more focused modules?**
  _Cohesion score 0.12 - nodes in this community are weakly interconnected._
- **Why does `jobs` connect `refresh-data.yml` to `export`, `deploy`, `comment`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Should `_schedule_row` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `openIndex()` connect `common.js` to `predict_custom_race.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Should `common.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06721056721056722 - nodes in this community are weakly interconnected._