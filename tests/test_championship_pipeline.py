"""Offline unit tests for pipelines/predict_championship.py: the
race+sprint points derivation, the snapshot feature build (inclusive of the
round itself), the final-points targets of complete seasons, the
leave-one-season-out training rule, and an end-to-end train/predict cycle
on synthetic data."""

import numpy as np
import pandas as pd
import pytest

import predict_championship as pc


def _raw_season(rounds=3, drivers=("A", "B", "C", "D"), sprint_rounds=()):
    """Race-CSV-shaped rows: one season, two teams, with sprint results on
    the given rounds (sprint points follow the 2022+ 8-...-1 scheme)."""
    rows = []
    for rnd in range(1, rounds + 1):
        for i, driver in enumerate(drivers):
            finish = float((rnd + i) % len(drivers) + 1)
            rows.append({
                "round": rnd,
                "event": f"Round {rnd}",
                "driver_number": str(i + 1),
                "driver": driver,
                "team": ["Team A", "Team B"][i % 2],
                "grid": float(i + 1),
                "finish": finish,
                "points": float(max(0, 13 - 3 * i)) if i < 4 else 0.0,
                "quali_delta": 0.1 * i,
                "status": "Finished",
                "sprint_finish": float(i + 1) if rnd in sprint_rounds else np.nan,
            })
    return pd.DataFrame(rows)


def _seasons(*specs):
    """[{"year", "data", "rounds_total", "complete"}] helper."""
    return [{"year": year, "data": _raw_season(rounds=rounds, sprint_rounds=sprints),
             "rounds_total": rounds, "complete": complete}
            for year, rounds, sprints, complete in specs]


def test_sprint_points_map_per_era():
    assert pc.sprint_points_map(2021) == {1: 3.0, 2: 2.0, 3: 1.0}
    scheme = pc.sprint_points_map(2024)
    assert scheme[1] == 8.0 and scheme[8] == 1.0 and 9 not in scheme
    assert pc.sprint_points_map(2018) == pc.sprint_points_map(2026)  # same scheme


def test_round_points_include_derived_sprint_points():
    data = _raw_season(rounds=1, sprint_rounds=(1,))
    snap = pc.build_snapshots(data, 2024, 1, "drivers")
    by_driver = snap.set_index("driver")
    # round-1: race points 13/10/7/4 + sprint points 8/7/6/5
    assert by_driver.loc["A", "points_so_far"] == pytest.approx(21.0)
    assert by_driver.loc["B", "points_so_far"] == pytest.approx(17.0)
    assert by_driver.loc["D", "points_so_far"] == pytest.approx(9.0)


def test_snapshots_are_inclusive_of_their_round():
    features = pc.build_features(_seasons((2024, 3, (), True)), "drivers")
    first = features[features["round"] == 1].set_index("driver")
    second = features[features["round"] == 2].set_index("driver")
    # a snapshot at round r already includes that round's points (unlike the
    # round pipelines' shift(1) "before this round" features)
    assert first.loc["A", "points_so_far"] == pytest.approx(first.loc["A", "round_points"])
    assert second.loc["A", "points_so_far"] == pytest.approx(
        first.loc["A", "points_so_far"] + second.loc["A", "round_points"])
    assert second.loc["A", "points_per_round"] == pytest.approx(
        second.loc["A", "points_so_far"] / 2)
    assert (features["rounds_remaining"] == features["year"].map(
        {2024: 3}) - features["round"]).all()


def test_final_points_only_for_complete_seasons():
    features = pc.build_features(
        _seasons((2023, 2, (), True), (2024, 2, (), False)), "drivers")
    assert features.loc[features["year"] == 2023, "final"].notna().all()
    assert features.loc[features["year"] == 2024, "final"].isna().all()
    # the 2023 finals are the last snapshot's points-so-far, broadcast to all rows
    finals = features[features["year"] == 2023].groupby("driver")["final"].first()
    last = features[(features["year"] == 2023) & (features["round"] == 2)].set_index("driver")
    for driver, final in finals.items():
        assert final == last.loc[driver, "points_so_far"]


def test_standings_and_gap_features():
    features = pc.build_features(_seasons((2024, 2, (), True)), "drivers")
    snap = features[features["round"] == 2]
    top = snap.loc[snap["points_so_far"].idxmax()]
    assert top["standings_pos"] == 1
    assert top["gap_to_leader"] == pytest.approx(0.0)
    assert top["leader_points"] == pytest.approx(top["points_so_far"])
    others = snap[snap["driver"] != top["driver"]]
    assert (others["gap_to_leader"] > 0).all()
    assert (others["standings_pos"] > 1).all()


def test_usable_features_drops_all_nan_columns():
    features = pc.build_features(_seasons((2024, 3, (), True)), "drivers")
    features["points_last3_rate"] = np.nan  # simulate an entirely empty column
    used = pc.usable_features(features, pc.CHAMPIONSHIPS["drivers"]["features"])
    assert "points_last3_rate" not in used
    assert "points_so_far" in used


def test_train_uses_only_earlier_seasons_up_to_the_snapshot_round():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    model, train, used, tuned = pc.train_model(features, 2024, 2, "remaining")
    assert tuned is None  # fast profile: fixed hyperparameters
    assert sorted(train["year"].unique()) == [2022, 2023]
    assert train["round"].max() == 2  # no snapshot later than the forecast round
    assert train["year"].max() < 2024  # the forecast season never trains its own model


def test_train_and_predict_cycle_remaining_mode():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    model, _, used, _ = pc.train_model(features, 2024, 2, "remaining")
    predicted = pc.predict_snapshot(model, features, 2024, 2, "remaining", used)
    assert len(predicted) == 4
    assert sorted(predicted["pred_pos"]) == [1, 2, 3, 4]
    # remaining mode anchors the projection at the current points and can
    # never project a total below what is already scored
    assert np.allclose(predicted["pred_final"],
                       predicted["points_so_far"] + np.clip(model.predict(
                           predicted[used].to_numpy(dtype=float)), 0.0, None))
    assert (predicted["pred_final"] >= predicted["points_so_far"]).all()


def test_direct_mode_clamps_at_current_points():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    model, _, used, _ = pc.train_model(features, 2024, 2, "direct")
    predicted = pc.predict_snapshot(model, features, 2024, 2, "direct", used)
    assert (predicted["pred_final"] >= predicted["points_so_far"]).all()


def test_baseline_projection_is_the_run_rate():
    features = pc.build_features(_seasons((2024, 3, (), True)), "drivers")
    base = pc.baseline_projection(features, 2024, 2, "drivers")
    expected = base["points_so_far"] + base["points_per_round"] * base["rounds_remaining"]
    assert np.allclose(base["pred_final"], expected)
    assert sorted(base["pred_pos"]) == [1, 2, 3, 4]


def test_blend_projection_averages_both_lanes():
    """The blended projection is the element-wise mean of the remaining and
    direct lanes' projected finals, re-ranked with the standings' tie-breaks
    (and it can never project below the points already scored)."""
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    remaining_model, _, remaining_used, _ = pc.train_model(features, 2024, 2, "remaining")
    direct_model, _, direct_used, _ = pc.train_model(features, 2024, 2, "direct")
    remaining = pc.predict_snapshot(remaining_model, features, 2024, 2,
                                    "remaining", remaining_used)
    direct = pc.predict_snapshot(direct_model, features, 2024, 2,
                                 "direct", direct_used)
    blend = pc.blend_projection(remaining, direct)
    assert len(blend) == 4
    expected = (remaining.set_index("driver")["pred_final"]
                + direct.set_index("driver")["pred_final"]) / 2
    assert np.allclose(blend.set_index("driver")["pred_final"].sort_index(),
                       expected.sort_index())
    assert (blend["pred_final"] >= blend["points_so_far"]).all()
    assert sorted(blend["pred_pos"]) == [1, 2, 3, 4]


def test_backtest_records_carry_blend_fields():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    records = pc.backtest_records(features, min_train_rounds=1, models="both")
    assert records
    for rec in records:
        for field in ("blend_mae", "blend_champion", "blend_podium",
                      "blend_points", "blend_corr", "blend_top1"):
            assert field in rec
        assert rec["blend_champion"] in (0, 1)
        assert rec["blend_top1"] in set(features["driver"])

    remaining_only = pc.backtest_records(features, 1, models="remaining")
    assert all("blend_mae" not in rec for rec in remaining_only)

    blend_only = pc.backtest_records(features, 1, models="blend")
    assert blend_only
    for rec in blend_only:
        assert "blend_mae" in rec
        assert "remaining_mae" not in rec and "direct_mae" not in rec
        assert rec["baseline_mae"] >= 0  # the shared baseline stays


def test_backtest_records_score_against_final_standings():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    records = pc.backtest_records(features, min_train_rounds=1, models="both")
    # min_train_rounds=1 -> first forecast snapshot is round 2; the season's
    # final round (3) is skipped
    assert {rec["round"] for rec in records} == {2}
    assert {rec["season"] for rec in records} == {2023, 2024}
    rec = records[-1]
    assert rec["train_seasons"] == 2  # 2024 forecast trains on 2022+2023
    for field in ("remaining", "direct", "baseline"):
        assert rec[f"{field}_mae"] >= 0
        assert rec[f"{field}_champion"] in (0, 1)
        assert 0 <= rec[f"{field}_podium"] <= 3
        # 5 for each of the top three found, 10 more for each in its own place
        extra = rec[f"{field}_points"] - 5 * rec[f"{field}_podium"]
        assert extra in range(0, 10 * rec[f"{field}_podium"] + 1, 10)
        assert rec[f"{field}_top1"] in set(features["driver"])
    assert rec["actual_top1"] == features.loc[
        (features["year"] == 2024) & (features["round"] == 3) &
        (features["final"] == features.loc[(features["year"] == 2024) &
                                           (features["round"] == 3), "final"].max()),
        "driver"].iloc[0]
    # the earliest season cannot be backtested (nothing earlier to train on)
    assert all(rec["season"] != 2022 for rec in records)


def test_backtest_first_season_scopes_the_evaluated_seasons():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    auto = pc.backtest_records(features, min_train_rounds=1, models="both")
    # auto forecasts every complete season with an earlier one to train on
    assert {rec["season"] for rec in auto} == {2023, 2024}
    # an explicit first season scopes the evaluation to that season onwards,
    # keeping the auto records of the kept seasons identical
    scoped = pc.backtest_records(features, min_train_rounds=1, models="both",
                                 first_season=2024)
    assert scoped == [rec for rec in auto if rec["season"] >= 2024]
    # a first season at/below the earliest complete season behaves like auto:
    # the earliest bundled season is never forecast (nothing to train on)
    assert pc.backtest_records(features, min_train_rounds=1, models="both",
                               first_season=2022) == auto


def test_finished_seasons_need_no_schedule(monkeypatch):
    monkeypatch.setattr(pc, "FINISHED_SEASON_ROUNDS", {2023: 3})

    def _no_fetch(year):
        raise AssertionError(f"schedule {year} fetched")

    assert pc.completed_season_rounds(2023, _raw_season(rounds=3), _no_fetch) == 3
    # a truncated CSV is still not a complete season
    assert pc.completed_season_rounds(2023, _raw_season(rounds=2), _no_fetch) is None
    # a season the table does not know still asks the live schedule
    with pytest.raises(AssertionError, match="schedule 2024 fetched"):
        pc.completed_season_rounds(2024, _raw_season(rounds=3), _no_fetch)


def test_finished_season_rounds_match_the_bundled_data():
    for year, rounds_total in pc.FINISHED_SEASON_ROUNDS.items():
        assert pc.read_season_csv(year)["round"].max() == rounds_total, year


def test_complete_season_years_applies_the_completeness_rule(monkeypatch, tmp_path):
    monkeypatch.setattr(pc, "FINISHED_SEASON_ROUNDS", {})  # synthetic calendars
    monkeypatch.setattr(pc.common, "DATA_DIR", tmp_path)
    for year, rounds in ((2023, 3), (2024, 2)):
        _raw_season(rounds=rounds).to_csv(tmp_path / f"season_{year}.csv", index=False)
    schedules = {2023: pd.DataFrame({"RoundNumber": [1, 2, 3]}),
                 2024: pd.DataFrame({"RoundNumber": [1, 2, 3]})}
    monkeypatch.setattr(pc.common, "completed_rounds",
                        lambda sched: [(rn, "r") for rn in sched["RoundNumber"]])
    # 2023's CSV covers its whole (completed) calendar; 2024's does not
    assert pc.complete_season_years(lambda y: schedules[y]) == [2023]


def test_final_predictions_bundle_and_error():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    pred = pc.final_predictions(features, 2024, 2)
    assert "remaining" in pred and "direct" in pred and "baseline" in pred
    assert "blend" in pred
    assert pred["train_seasons"] == 2
    assert "direct_pos" in pred["remaining"].columns
    assert "direct_final" in pred["remaining"].columns
    assert "blend_pos" in pred["remaining"].columns
    assert "blend_final" in pred["remaining"].columns
    assert pc.importance_frame(pred, "remaining").columns.tolist() == [
        "feature", "importance", "std"]
    # forecasting the earliest bundled season has no training data
    oldest = pc.final_predictions(features, 2022, 2)
    assert "error" in oldest
    assert pc.importance_frame(oldest).empty


def test_constructors_championship_end_to_end():
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "constructors")
    assert set(pc.CHAMPIONSHIPS["constructors"]["features"]) <= set(features.columns)
    # two teams -> four driver rows collapse to two team snapshots per round
    assert len(features) == 3 * 3 * 2
    pred = pc.final_predictions(features, 2024, 2, championship="constructors")
    assert "remaining" in pred
    assert len(pred["remaining"]) == 2
    # the entrant column is the team itself
    assert set(pred["remaining"]["team"]) == {"Team A", "Team B"}


def test_driver_snapshots_carry_h2h_circuit_and_mid_season_swap_handling():
    """Snapshot h2h is inclusive of the round itself (like every snapshot
    feature) and keyed on the driver code, so a mid-season substitution
    starts its own history instead of inheriting the seat's."""
    features = pc.build_features(_seasons((2024, 3, (), True)), "drivers")
    by_rd = features.set_index(["round", "driver"])
    # round 1: A finished P2, his Team A teammate C P4 -> the round-1
    # snapshot's own h2h already carries the +2 margin (inclusive of the
    # round itself, unlike the round pipelines' shift(1) features)
    assert by_rd.loc[(1, "A"), "h2h_race_season"] == pytest.approx(2.0)
    assert by_rd.loc[(1, "C"), "h2h_race_season"] == pytest.approx(-2.0)
    # quali h2h: B's quali delta (0.1) beats his teammate D's (0.3)
    assert by_rd.loc[(2, "B"), "h2h_quali_season"] > 0
    # the circuit type rides on every snapshot from the event name
    assert (features["circuit_type_id"] ==
            pc.common.CIRCUIT_TYPE_IDS["balanced"]).all()

    # a substitution: car #3 is D in round 1 and E from round 2 on — E's
    # first snapshot has its own (empty) history, not D's
    raw = _raw_season(rounds=2)
    swap = raw[raw["driver_number"] == "3"].copy()
    swap.loc[swap["round"] == 2, "driver"] = "E"
    raw = pd.concat([raw[raw["driver_number"] != "3"], swap], ignore_index=True)
    swapped = pc.build_snapshots(raw, 2024, 2, "drivers")
    e_r2 = swapped[(swapped["round"] == 2) & (swapped["driver"] == "E")].iloc[0]
    assert e_r2["rounds_done"] == 1  # one round of its own, not D's two


def test_driver_who_misses_a_round_keeps_their_place():
    """Points stay in the standings when a driver sits a round out, so the
    champion can still be called; nobody appears before their first round."""
    raw = _raw_season(rounds=4)
    raw = raw[~((raw["driver"] == "A") & (raw["round"] == 3))]
    raw = raw[~((raw["driver"] == "D") & (raw["round"] == 1))]
    snap = pc.build_snapshots(raw, 2024, 4).set_index(["round", "driver"])
    before, missed, back = (snap.loc[(rnd, "A")] for rnd in (2, 3, 4))
    assert missed["points_so_far"] == before["points_so_far"] == 26
    # B, the only one ahead, has 3 rounds of 10 points
    assert missed["standings_pos"] == 2 and missed["round_points"] == 0
    assert missed["event"] == "Round 3" and missed["rounds_remaining"] == 1
    assert missed["rounds_done"] == 2 and back["rounds_done"] == 3
    assert back["points_so_far"] == 39
    assert (snap.loc[3, "gap_to_leader"] >= 0).all()
    assert (1, "D") not in snap.index
    assert snap["wins"].dtype.kind == "i"  # counts stay whole numbers
    assert not snap.index.duplicated().any()


def test_2020_champion_is_in_the_round_he_missed():
    """Hamilton won the 2020 title and sat out round 16 (Sakhir)."""
    data = pc.read_season_csv(2020)
    features = pc.build_features([{"year": 2020, "data": data, "rounds_total": 17,
                                   "complete": True}])
    sakhir = features[features["round"] == 16].set_index("driver")
    assert sakhir["final"].idxmax() == "HAM"
    assert sakhir.loc["HAM", "standings_pos"] == 1


def test_train_model_weights_recent_seasons_higher(monkeypatch, tmp_path):
    """Championship fits recency-weight their cross-season training pool:
    the newest complete season weighs 1.0 and earlier seasons decay."""
    monkeypatch.setattr(pc.common, "MODEL_CACHE_DIR", tmp_path / "models")
    features = pc.build_features(
        _seasons((2022, 3, (), True), (2023, 3, (), True), (2024, 3, (), True)),
        "drivers")
    captured = {}
    real = pc.common.train_or_load

    def _spy(tag, X, target, rounds, **kwargs):
        captured["weights"] = kwargs.get("sample_weight")
        return real(tag, X, target, rounds, **kwargs)

    monkeypatch.setattr(pc.common, "train_or_load", _spy)
    pc.train_model(features, 2024, 2, "remaining")
    weights = captured["weights"]
    train_years = features.loc[(features["year"] < 2024)
                               & (features["round"] <= 2), "year"]
    assert weights is not None and len(weights) == len(train_years)
    # every row of the newest training season outweighs every row of the oldest
    newest = weights[(train_years == 2023).to_numpy()]
    oldest = weights[(train_years == 2022).to_numpy()]
    assert newest.min() > oldest.max()
    assert newest.max() == pytest.approx(1.0)


def test_resolve_target_gate_and_modes(monkeypatch):
    data6 = _raw_season(rounds=6)
    data8 = _raw_season(rounds=8)
    schedule = pd.DataFrame({"RoundNumber": range(1, 9)})

    class FakeCompleted:
        def __init__(self, rounds):
            self.rounds = rounds

        def __call__(self, sched):
            return [(rn, f"Round {rn}") for rn in self.rounds]

    # 6 of the calendar's 8 rounds completed -> live mode, auto snapshot = last
    monkeypatch.setattr(pc.common, "completed_rounds", FakeCompleted(range(1, 7)))
    args = type("Args", (), {})()
    snapshot, mode, event = pc.resolve_target(args, 2026, schedule, data6)
    assert (snapshot, mode, event) == (6, "live", "Round 6")

    # auto snapshot needs min_train completed rounds before it
    args.min_train_rounds = 6
    with pytest.raises(SystemExit):
        pc.resolve_target(args, 2026, schedule, data6)
    args.min_train_rounds = 5
    snapshot, mode, _ = pc.resolve_target(args, 2026, schedule, data6)
    assert snapshot == 6

    # an explicit round missing from the data (not completed) is refused
    args.predict_round = 7
    with pytest.raises(SystemExit):
        pc.resolve_target(args, 2026, schedule, data6)

    # a season whose whole calendar ran is post mode
    monkeypatch.setattr(pc.common, "completed_rounds", FakeCompleted(range(1, 9)))
    args.predict_round = None
    _, mode, _ = pc.resolve_target(args, 2026, schedule, data8)
    assert mode == "post"


def test_season_is_complete_requires_final_round_in_data(monkeypatch):
    schedule = pd.DataFrame({"RoundNumber": [1, 2, 3]})
    monkeypatch.setattr(pc.common, "completed_rounds",
                        lambda sched: [(1, "a"), (2, "b"), (3, "c")])
    assert pc.season_is_complete(2024, schedule, _raw_season(rounds=3))
    # final round completed but not yet in the CSV: not complete
    assert not pc.season_is_complete(2024, schedule, _raw_season(rounds=2))
    # round 3 not completed yet: not complete
    monkeypatch.setattr(pc.common, "completed_rounds",
                        lambda sched: [(1, "a"), (2, "b")])
    assert not pc.season_is_complete(2024, schedule, _raw_season(rounds=3))
