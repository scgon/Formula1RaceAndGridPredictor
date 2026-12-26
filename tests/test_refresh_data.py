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
