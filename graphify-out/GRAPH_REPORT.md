# Graph Report - Formula1RaceAndGridPredictor  (2026-11-13)

## Corpus Check
- 36 files · ~74,021 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .csv 22, .ipynb 3, (none) 2)
- WARNING: 28 of 66 files seen (42%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 878 nodes · 1780 edges · 42 communities (31 shown, 11 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 128 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `39801f9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- predict_fantasy.py
- streamlit
- pandas
- test_f1_common.py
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
- Architecture
- importance_scores
- argparse
- rank_corr
- _fit_lightness
- test_cli_smoke.py
- train_or_load
- AGENTS.md
- f1_common.py
- get_schedule
- vprint
- conftest.py
- test_webapp_apptest.py
- page_championship.py
- train_model
- season_inputs
- model_profile_input
- setup
- TargetUnavailable
- webapp_common.py

## God Nodes (most connected - your core abstractions)
1. `Architecture` - 67 edges
2. `vprint()` - 21 edges
3. `main()` - 20 edges
4. `main()` - 18 edges
5. `train_or_load()` - 18 edges
6. `main()` - 17 edges
7. `session_utc()` - 16 edges
8. `capture_stdout()` - 16 edges
9. `main()` - 16 edges
10. `main()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Tests` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `Tests` --references--> `required_columns()`  [INFERRED]
  AGENTS.md → scripts/refresh_data.py
- `Tests` --references--> `capture_stdout()`  [INFERRED]
  AGENTS.md → webapp/webapp_common.py
- `What the Graph Captures` --references--> `session_utc()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py
- `What the Graph Captures` --references--> `train_or_load()`  [INFERRED]
  AGENTS.md → pipelines/f1_common.py

## Import Cycles
- None detected.

## Communities (42 total, 11 thin omitted)

### Community 0 - "predict_fantasy.py"
Cohesion: 0.05
Nodes (30): canonical_team(), backtest_records(), backtest_report(), build_features(), calculate_constructor_fantasy_points(), calculate_driver_fantasy_points(), canonical_team(), collect_season() (+22 more)

### Community 1 - "streamlit"
Cohesion: 0.12
Nodes (7): degenerate_backtest_note(), degenerate_training_note(), first_backtest_control(), first_backtest_season_control(), log_expander(), page_link(), snapshot_round_selectbox()

### Community 2 - "pandas"
Cohesion: 0.05
Nodes (55): best_quali_seconds(), pole_seconds(), actual_drivers(), add_championship_columns(), backtest_records(), backtest_report(), baseline_pick(), build_features() (+47 more)

### Community 3 - "test_f1_common.py"
Cohesion: 0.05
Nodes (33): _loader_frame(), _quali_results(), _schedule_row(), _synthetic_training_set(), test_best_quali_seconds(), test_collect_season_keeps_cached_rows_when_the_refetch_fails(), test_collect_season_refetches_an_incomplete_cached_round(), _load() (+25 more)

### Community 4 - "predict_championship.py"
Cohesion: 0.06
Nodes (29): backtest_records(), backtest_report(), baseline_projection(), build_features(), build_snapshots(), bundled_season_years(), collect_season(), complete_season_years() (+21 more)

### Community 5 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, cancel-in-progress, group, wait-on-limit, years, jobs, refresh, name (+30 more)

### Community 6 - "predict_grid.py"
Cohesion: 0.10
Nodes (25): add_model_cache_args(), add_verbosity_args(), anchor_value(), backtest_records(), backtest_report(), build_features(), collect_season(), final_predictions() (+17 more)

### Community 7 - "test_race_pipeline.py"
Cohesion: 0.18
Nodes (10): _features_frame(), _raw_season(), test_build_features_shifts_history_by_one_round(), test_predict_round_prequali_scores_all_entrants(), test_stale_rounds_flags_only_fully_gridless_rounds(), test_train_and_predict_round_direct_mode(), test_train_and_predict_round_gain_mode(), test_train_model_requires_training_data() (+2 more)

### Community 8 - "test_extras_pipeline.py"
Cohesion: 0.10
Nodes (18): _champion_pool(), _extras_features(), _milestone_features(), _race_season_raw(), test_actual_drivers_is_a_set_of_achievers(), test_add_championship_columns_2021_sprint_points(), test_add_championship_columns_pre_round_one_standings(), test_add_championship_columns_standings_and_label() (+10 more)

### Community 9 - "Formula 1 Race & Grid Predictor"
Cohesion: 0.06
Nodes (28): 1) Race pipeline (`pipelines/predict_race.py`), 2) Grid pipeline (`pipelines/predict_grid.py`), 3) Championship pipeline (`pipelines/predict_championship.py`), 4) Milestone pipeline (`pipelines/predict_extras.py`), 5) Fantasy optimizer (`pipelines/predict_fantasy.py`), 6) Custom race pipeline (`pipelines/predict_custom_race.py`), CLI pipelines, Codebase knowledge graph (+20 more)

### Community 10 - "pytest"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, jobs, pytest, python-version, name, on (+17 more)

### Community 11 - "test_championship_pipeline.py"
Cohesion: 0.14
Nodes (18): _raw_season(), _seasons(), test_backtest_first_season_scopes_the_evaluated_seasons(), test_backtest_records_score_against_final_standings(), test_baseline_projection_is_the_run_rate(), test_complete_season_years_applies_the_completeness_rule(), test_constructors_championship_end_to_end(), test_direct_mode_clamps_at_current_points() (+10 more)

### Community 12 - "test_webapp_common.py"
Cohesion: 0.07
Nodes (7): _bundled(), test_bundled_seasons_have_full_grids(), test_every_bundled_season_has_the_required_schema(), test_fantasy_price_bundle_is_wellformed(), test_team_colors_bundle_is_wellformed(), test_the_repo_bundles_season_data(), test_get_schedule_serves_the_last_good_copy_when_the_refresh_fails()

### Community 13 - "opencode"
Cohesion: 0.08
Nodes (23): NVIDIA_API_KEY, types, jobs, opencode, name, on, issue_comment, pull_request_review_comment (+15 more)

### Community 14 - "test_fantasy_pipeline.py"
Cohesion: 0.12
Nodes (12): _sample_race_df(), _synthetic_season(), test_backtest_records_and_final_predictions(), test_build_features_shift_and_leakage(), test_calculate_constructor_fantasy_points(), test_calculate_driver_fantasy_points(), test_canonical_team_merges_mid_season_rename(), test_constructor_bonus_falls_back_to_team_bonus_form() (+4 more)

### Community 15 - "capture_stdout"
Cohesion: 0.16
Nodes (11): capture_stdout(), _update_element(), write(), write_raw(), load_season(), prepare_features(), resolve_target(), run_championship_pipeline() (+3 more)

### Community 16 - "predict_custom_race.py"
Cohesion: 0.13
Nodes (12): backtest_report(), build_features(), bundled_years(), custom_features(), custom_predictions(), load_data(), load_season(), main() (+4 more)

### Community 17 - "DataFrame"
Cohesion: 0.12
Nodes (12): clean_practice_laps(), collect_season(), completed_rounds(), practice_features(), practice_session_frame(), season_team_colors(), session_utc(), utc_now() (+4 more)

### Community 19 - "Architecture"
Cohesion: 0.15
Nodes (10): Architecture, Tests, driver_md(), drivers_md(), position_css(), predicted_order_chart(), probability_chart(), ranked_bars_chart() (+2 more)

### Community 20 - "importance_scores"
Cohesion: 0.18
Nodes (6): importance_report(), importance_scores(), importance_frame(), importance_frame(), importance_frame(), importance_frame()

### Community 21 - "argparse"
Cohesion: 0.24
Nodes (5): collect_year(), main(), missing_rounds(), refresh_team_colors(), required_columns()

### Community 22 - "rank_corr"
Cohesion: 0.20
Nodes (6): rank_corr(), backtest_records(), backtest_records(), podium_points(), train_model(), usable_features()

### Community 23 - "_fit_lightness"
Cohesion: 0.22
Nodes (4): _contrast(), _fit_lightness(), probability_css(), _relative_luminance()

### Community 25 - "train_or_load"
Cohesion: 0.13
Nodes (8): _load_cached_model(), make_classifier(), _model_cache_key(), _prune_model_cache(), _store_cached_model(), train_or_load(), make_classifier(), Model profiles

### Community 26 - "AGENTS.md"
Cohesion: 0.08
Nodes (20): Build / Update, Commands, Corpus Coverage, Determinism, Environment, Fast Path (Existing Graph), fastf1 gotchas, File layout (+12 more)

### Community 27 - "f1_common.py"
Cohesion: 0.11
Nodes (7): apply_model_cache(), apply_verbosity(), set_model_cache(), set_verbosity(), completed_round_numbers(), target_selectbox(), tuned_params_expander()

### Community 28 - "get_schedule"
Cohesion: 0.20
Nodes (4): _bundled_team_colors(), expand_team_aliases(), get_schedule(), team_colors()

### Community 29 - "vprint"
Cohesion: 0.22
Nodes (4): format_params(), tune_classifier(), tune_hyperparameters(), vprint()

### Community 31 - "test_webapp_apptest.py"
Cohesion: 0.25
Nodes (8): _completed_target_label(), test_championship_page_first_backtest_season_setting(), test_championship_page_full_run_on_a_completed_season(), test_extras_champion_page_full_run_on_a_completed_season(), test_extras_page_full_run_on_a_completed_round(), test_fantasy_page_full_run_on_a_completed_round(), test_quali_page_full_run_on_a_completed_round(), test_race_page_full_run_on_a_completed_round()

### Community 36 - "setup"
Cohesion: 0.50
Nodes (3): What the Graph Captures, setup(), stale_rounds()

### Community 38 - "webapp_common.py"
Cohesion: 0.14
Nodes (6): bold_row_style(), _parse_hex(), style_driver_team_columns(), team_by_driver(), team_css(), zero_error_css()

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture` connect `Architecture` to `predict_fantasy.py`, `streamlit`, `pandas`, `model_profile_input`, `predict_championship.py`, `season_inputs`, `predict_grid.py`, `webapp_common.py`, `capture_stdout`, `predict_custom_race.py`, `DataFrame`, `rank_corr`, `_fit_lightness`, `train_or_load`, `AGENTS.md`, `f1_common.py`, `get_schedule`, `vprint`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 66 inferred relationships involving `Architecture` (e.g. with `add_model_cache_args()` and `add_verbosity_args()`) actually correct?**
  _`Architecture` has 66 INFERRED edges - model-reasoned connections that need verification._
- **Should `predict_fantasy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05432595573440644 - nodes in this community are weakly interconnected._
- **Why does `train_or_load()` connect `train_or_load` to `predict_fantasy.py`, `train_model`, `pandas`, `setup`, `predict_championship.py`, `predict_grid.py`, `Architecture`, `rank_corr`, `AGENTS.md`, `f1_common.py`, `vprint`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Should `streamlit` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Model profiles` connect `train_or_load` to `Formula 1 Race & Grid Predictor`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `pandas` be split into smaller, more focused modules?**
  _Cohesion score 0.05307797537619699 - nodes in this community are weakly interconnected._