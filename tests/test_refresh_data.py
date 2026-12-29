"""Offline tests for scripts/refresh_data.py: the practice-gap warning and
the already-bundled team-color short cut."""

import pandas as pd
import pytest

import f1_common
import refresh_data


@pytest.mark.parametrize("on_actions,prefix", [("true", "::warning::"), ("", "WARNING: ")])
def test_practice_gaps_are_reported(monkeypatch, tmp_path, capsys, on_actions, prefix):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    monkeypatch.setenv("GITHUB_ACTIONS", on_actions)
    pd.DataFrame({"round": [1, 1, 2, 2, 3, 3],
                  "fp_best_delta": [0.0, None, None, None, None, None]}
                 ).to_csv(tmp_path / "season_2020.csv", index=False)
    refresh_data.warn_missing_practice("race", 2020)
    out = capsys.readouterr().out
    assert out.startswith(prefix)
    assert out.strip().endswith("round(s) 2, 3")
    refresh_data.warn_missing_practice("race", 2019)  # nothing collected
    assert capsys.readouterr().out == ""


def test_bundled_team_colors_are_not_looked_up_again(monkeypatch, tmp_path):
    path = tmp_path / "team_colors.csv"
    pd.DataFrame({"year": [2020], "team": ["X"], "color": ["#112233"]}).to_csv(path, index=False)
    monkeypatch.setattr(f1_common, "TEAM_COLORS_CSV", path)
    looked_up = []

    def _lookup(year, _schedule):
        looked_up.append(year)
        return {"Y": "#445566"}

    monkeypatch.setattr(f1_common, "season_team_colors", _lookup)
    refresh_data.refresh_team_colors(2020, None)
    refresh_data.refresh_team_colors(2021, None)
    assert looked_up == [2021]
    assert pd.read_csv(path)["year"].tolist() == [2020, 2021]


def _schedule(days_ago):
    return pd.DataFrame([
        {"RoundNumber": rn, "EventName": f"R{rn}", "Session5": "Race",
         "Session5DateUtc": f1_common.utc_now() - pd.Timedelta(days=days)}
        for rn, days in enumerate(days_ago, start=1)])


def test_only_recently_completed_rounds_are_rechecked():
    # long over, just inside the window, still running, not started
    assert refresh_data.recent_rounds(_schedule([15, 13, 0.05, -7])) == [2]


def test_refresh_rechecks_recent_rounds_of_a_complete_season(monkeypatch):
    monkeypatch.setattr(refresh_data.fastf1, "get_event_schedule",
                        lambda *_a, **_k: _schedule([20, 5]))
    monkeypatch.setattr(refresh_data, "missing_rounds", lambda *_a: [])
    for name in ("fill_missing_practice", "warn_missing_practice", "refresh_team_colors"):
        monkeypatch.setattr(refresh_data, name, lambda *_a: None)
    checked = []
    for kind, module in refresh_data.MODULES.items():
        monkeypatch.setattr(module, "collect_season",
                            lambda *_a, kind=kind, recheck_rounds, **_k:
                            checked.append((kind, recheck_rounds)))
    assert refresh_data.collect_year(2020, None, True)
    assert checked == [("race", [2]), ("grid", [2]), ("extras", [2])]


@pytest.mark.parametrize("kind", ["race", "grid", "extras"])
def test_filling_practice_changes_nothing_else(monkeypatch, tmp_path, kind):
    monkeypatch.setattr(f1_common, "DATA_DIR", tmp_path)
    module = refresh_data.MODULES[kind]
    path = tmp_path / refresh_data.CSV_NAMES[kind].format(year=2020)
    frame = pd.DataFrame({"round": [1, 2, 3], "driver_number": ["4", "4", "4"]})
    frame = frame.reindex(columns=module.RAW_COLUMNS)
    frame["quali_delta"] = 0.2139999999999986  # changes when parsed carelessly
    frame.loc[0, "fp_best_delta"] = 0.5
    frame.to_csv(path, index=False)
    before = pd.read_csv(path, dtype=str)
    asked = []

    def _features(_year, rn, _sessions, mirror_only=False):
        asked.append(rn)
        assert mirror_only
        if rn == 3:
            return pd.DataFrame()
        return pd.DataFrame({"fp_race_pace_delta": [0.25], "fp_best_delta": [0.75],
                             "fp_laps": [30]}, index=["4"])

    monkeypatch.setattr(f1_common, "practice_features", _features)
    refresh_data.fill_missing_practice(kind, 2020)
    after = pd.read_csv(path, dtype=str)
    assert set(asked) == {2, 3}  # round 1 already has practice pace
    assert after.loc[1, "fp_best_delta"] == "0.75"
    practice = [c for c in after.columns if c.startswith("fp")]
    pd.testing.assert_frame_equal(after.drop(columns=practice), before.drop(columns=practice))
    pd.testing.assert_frame_equal(after.loc[[0, 2]], before.loc[[0, 2]])
