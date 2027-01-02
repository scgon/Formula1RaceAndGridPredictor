"""Streamlit AppTest runs: every page must render without errors, and each
prediction page must complete a full Run (data -> resolve -> features ->
backtest -> final models -> importance -> render) off the bundled CSVs.

The Run tests pin a completed round — the newest one present in the
bundled season CSV — so they are deterministic: a post-mode round resolves
from the tracked CSVs alone and downloads nothing beyond the season
schedule (one tiny call — these tests need network access, which is why
they carry the "slow" marker; run `-m "not slow"` for the offline-only
fast subset).
"""

from pathlib import Path
from datetime import datetime

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import webapp_common as wc

REPO_ROOT = Path(__file__).resolve().parents[1]
PAGES = REPO_ROOT / "webapp"

# target-selectbox key -> the season CSV the page's Run resolves from
SEASON_CSV = {"race_target": "season_{year}.csv",
              "grid_target": "quali_season_{year}.csv",
              "extras_target": "extras_season_{year}.csv",
              "fantasy_target": "season_{year}.csv"}


def _completed_target_label(at, key):
    """Label of the newest round a Run can actually resolve: completed on
    the calendar AND fully present in the bundled season CSV.

    A round counts as completed 3 hours after its race start, but the data
    providers lag behind the session — race results reach the results API
    quickly, the lap data the extras pipeline needs much later — so for
    hours after every race the newest completed round is missing from its
    CSV and cannot be fetched either. A Run pinned to such a round renders
    the designed "retry in a few hours" error instead of a prediction,
    which would fail the suite for no code reason; pinning to the CSV
    keeps the Run resolving from the tracked data alone. Round 1 can never
    be predicted (no training data before it) — the later the round, the
    more fully-trained the backtest it exercises.

    A round can also be present but INCOMPLETE: the provider can publish
    race results before the qualifying classification, leaving the race
    CSV's grid all-NaN for that round (the gain model has nothing to
    anchor to — collect_season re-fetches such rounds on the next run).
    The race page therefore pins to the newest round with a grid."""
    kind = key.removesuffix("_target")
    year = int(at.sidebar.selectbox(key=f"{kind}_season").value)
    path = REPO_ROOT / "data" / SEASON_CSV[key].format(year=year)
    if not path.exists():
        pytest.skip(f"no bundled {kind} season CSV for {year} yet")
    frame = pd.read_csv(path, dtype={"driver_number": str})
    have = set(frame["round"])
    if kind == "race":
        have = set(frame.loc[frame["grid"].notna(), "round"].unique()) & have
    labels = [o for o in at.sidebar.selectbox(key=key).options
              if "(completed)" in o]
    runnable = [o for o in labels if int(o.split()[1]) in have]
    if not runnable:
        pytest.skip(f"no fully-ingested completed round of the {year} {kind} "
                    "season is bundled yet")
    return runnable[-1]


def test_home_page_renders():
    at = AppTest.from_file(str(PAGES / "page_home.py"), default_timeout=300)
    at.run()
    assert not at.exception
    assert at.title[0].value.startswith("Formula 1")


def test_fantasy_page_renders():
    at = AppTest.from_file(str(PAGES / "page_fantasy.py"), default_timeout=300)
    at.run()
    assert not at.exception
    assert at.title[0].value.startswith("F1 Fantasy")


def _assert_backtest_from_round_one(at, kind):
    """On Auto, the backtest's first rounds learn from the previous season
    when it is bundled, so the backtest starts at round 1."""
    result = at.session_state[f"{kind}_result"]
    if result["year"] - 1 not in wc.bundled_years(kind) or result["target"] <= 5:
        return
    assert result["records"][0]["round"] == (2 if kind == "extras" and
                                             result["milestone"].startswith("sprint_") else 1)
    if kind != "extras":  # the milestone models always learn from every earlier season
        assert result["records"][0]["with_previous"]


@pytest.mark.slow
def test_race_page_full_run_on_a_completed_round():
    at = AppTest.from_file(str(PAGES / "page_race.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="race_target").set_value(
        _completed_target_label(at, "race_target"))
    at.sidebar.button(key="race_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    assert at.dataframe  # the prediction table rendered
    _assert_backtest_from_round_one(at, "race")
    # retirement odds are on by default; off, the page predicts without them
    assert any(s.value == "Chances" for s in at.subheader)
    records = at.session_state["race_result"]["records"]
    at.sidebar.toggle(key="race_retirement_odds").set_value(False)
    at.sidebar.button(key="race_run").click()
    at.run()
    assert not at.exception and not at.error
    assert not any(s.value == "Chances" for s in at.subheader)
    assert "win_chance" not in at.session_state["race_result"]["blend"]
    assert at.session_state["race_result"]["records"] != records


@pytest.mark.slow
def test_quali_page_full_run_on_a_completed_round():
    at = AppTest.from_file(str(PAGES / "page_quali.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="grid_target").set_value(
        _completed_target_label(at, "grid_target"))
    at.sidebar.button(key="grid_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    assert at.dataframe  # the prediction table rendered
    _assert_backtest_from_round_one(at, "grid")


@pytest.mark.slow
@pytest.mark.parametrize("page, kind", [("page_race.py", "race"), ("page_quali.py", "grid")])
def test_first_round_runs_on_the_previous_season(page, kind):
    # the newest bundled season: from January until its first race, the page
    # opens on a new season that has no completed round (or no calendar) yet
    at = AppTest.from_file(str(PAGES / page), default_timeout=900)
    at.run()
    at.sidebar.selectbox(key=f"{kind}_season").set_value(max(wc.bundled_years(kind)))
    at.run()  # re-render the target selectbox with the chosen season's rounds
    target = at.sidebar.selectbox(key=f"{kind}_target")
    target.set_value(next(o for o in target.options if o.startswith("Round 1 ")))
    at.sidebar.button(key=f"{kind}_run").click()
    at.run()
    assert not at.exception and not at.error
    year = at.sidebar.selectbox(key=f"{kind}_season").value
    assert any(f"from {year - 1}." in c.value for c in at.caption)
    # one season has nothing before round 1: a clear message, no crash
    at.sidebar.selectbox(key=f"{kind}_train_seasons").set_value("This season only")
    at.sidebar.button(key=f"{kind}_run").click()
    at.run()
    assert not at.exception
    assert any("no earlier round this season" in e.value for e in at.error)


@pytest.mark.slow
def test_championship_page_full_run_on_a_completed_season():
    # a completed season: the forecast resolves to post mode (the final
    # standings are known), so the render is fully scored and deterministic
    # apart from the schedule fetch; the backtest (leave-one-season-out over
    # every complete bundled season) is the multi-minute part of the run
    complete = [y for y in wc.bundled_years("championship") if y < datetime.now().year]
    if not complete:
        pytest.skip("no completed championship season is bundled")
    season = max(complete)
    at = AppTest.from_file(str(PAGES / "page_championship.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="championship_season").set_value(season)
    at.sidebar.selectbox(key="championship_championship").set_value(
        "Drivers' championship")
    at.run()  # re-render the snapshot selectbox with the chosen season's rounds
    at.sidebar.button(key="championship_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    assert at.dataframe  # the projected standings table rendered
    standings = at.dataframe[0].value
    for col in ("Final points — remaining", "Pts/round — remaining",
                "Final points — direct", "Pts/round — direct",
                "Baseline points", "Avg pts/round"):
        assert col in standings.columns
    # the auto snapshot of a complete season is its final round — nothing is
    # left to forecast, so the implied-pace columns come out blank while the
    # season average (the rate the run-rate baseline extrapolates) never is
    assert standings["Pts/round — remaining"].isna().all()
    assert standings["Pts/round — direct"].isna().all()
    assert standings["Avg pts/round"].notna().all()


@pytest.mark.slow
def test_championship_page_first_backtest_season_setting():
    # the *First backtest season* selectbox wired end-to-end: an explicit
    # season scopes the backtest to that season and later, and the scope
    # caption renders. A late *First backtest round* keeps only a couple of
    # forecasts, so this full Run stays fast.
    complete = [y for y in wc.bundled_years("championship") if y < datetime.now().year]
    if not complete:
        pytest.skip("no completed championship season is bundled")
    season = max(complete)
    at = AppTest.from_file(str(PAGES / "page_championship.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="championship_season").set_value(season)
    at.sidebar.selectbox(key="championship_championship").set_value(
        "Drivers' championship")
    at.run()  # re-render the round/season selectboxes with the chosen season
    round_labels = [o for o in at.sidebar.selectbox(key="championship_first_backtest").options
                    if o.startswith("Round ")]
    at.sidebar.selectbox(key="championship_first_backtest").set_value(round_labels[-2])
    at.sidebar.selectbox(key="championship_first_season").set_value(str(season))
    at.sidebar.button(key="championship_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("First backtest season" in c.value for c in at.caption)
    assert any("excluded from the evaluation" in c.value for c in at.caption)


@pytest.mark.slow
def test_championship_page_constructors_run():
    # teams are the entrants here, so the frames have no separate driver
    # column; the late first backtest round keeps this full Run fast
    complete = [y for y in wc.bundled_years("championship") if y < datetime.now().year]
    if not complete:
        pytest.skip("no completed championship season is bundled")
    season = max(complete)
    at = AppTest.from_file(str(PAGES / "page_championship.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="championship_season").set_value(season)
    at.sidebar.selectbox(key="championship_championship").set_value(
        "Constructors' championship")
    at.run()  # re-render the round/season selectboxes with the chosen season
    round_labels = [o for o in at.sidebar.selectbox(key="championship_first_backtest").options
                    if o.startswith("Round ")]
    at.sidebar.selectbox(key="championship_first_backtest").set_value(round_labels[-2])
    at.sidebar.selectbox(key="championship_first_season").set_value(str(season))
    at.sidebar.button(key="championship_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    standings = at.dataframe[0].value
    assert "Team" in standings.columns and "Driver" not in standings.columns
    # the page rendered past the projected points chart, down to the backtest
    assert any("First backtest season" in c.value for c in at.caption)


@pytest.mark.slow
@pytest.mark.parametrize("milestone", ["Pole position", "Race podium"])
def test_extras_page_full_run_on_a_completed_round(milestone):
    # a completed extras season: the milestone models resolve to post mode
    # (the round is completed), so the render is fully scored and deterministic
    # apart from the schedule fetch
    complete = [y for y in wc.bundled_years("extras") if y < datetime.now().year]
    if not complete:
        pytest.skip("no completed extras season is bundled")
    season = max(complete)
    at = AppTest.from_file(str(PAGES / "page_extras.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="extras_season").set_value(season)
    at.sidebar.selectbox(key="extras_milestone").set_value(milestone)
    at.run()  # re-render the target selectbox with the chosen season's rounds
    at.sidebar.selectbox(key="extras_target").set_value(
        _completed_target_label(at, "extras_target"))
    at.sidebar.button(key="extras_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    assert at.dataframe  # the probability table rendered
    _assert_backtest_from_round_one(at, "extras")
    if milestone == "Race podium":  # three picks on both sides, counted as drivers
        table = next(d.value for d in at.dataframe if "Model pick" in d.value.columns)
        assert all(len(picks.split(" / ")) == 3 for col in ("Model pick", "Baseline pick") for picks in table[col])
        assert table["Hit"].str.fullmatch(r"[0-3] of 3").all()
        assert "Model podium drivers right" in [m.label for m in at.metric]


@pytest.mark.slow
def test_extras_champion_page_full_run_on_a_completed_season():
    # a past-calendar extras season: its championship is decided, so the
    # champion model's backtest is scored end to end (a current-year run
    # would render too, but every hit would be an unscored "?")
    complete = [y for y in wc.bundled_years("extras") if y < datetime.now().year]
    if not complete:
        pytest.skip("no completed extras season is bundled")
    season = max(complete)
    at = AppTest.from_file(str(PAGES / "page_extras.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="extras_season").set_value(season)
    at.sidebar.selectbox(key="extras_milestone").set_value("Championship winner")
    at.run()  # re-render the target selectbox with the chosen season's rounds
    at.sidebar.selectbox(key="extras_target").set_value(
        _completed_target_label(at, "extras_target"))
    at.sidebar.button(key="extras_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Review" in s.value for s in at.subheader)
    assert at.dataframe  # the probability table rendered
    assert any("the model's call was a" in i.value for i in at.info)  # scored


@pytest.mark.slow
def test_fantasy_page_full_run_on_a_completed_round():
    at = AppTest.from_file(str(PAGES / "page_fantasy.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="fantasy_target").set_value(
        _completed_target_label(at, "fantasy_target"))
    at.sidebar.button(key="fantasy_run").click()
    at.run()
    assert not at.exception and not at.error
    assert any("Optimal" in s.value for s in at.subheader)
    assert at.dataframe  # optimal roster dataframe rendered




def _custom_race_rounds():
    """Rounds of the newest bundled season for the custom race page: the
    last round, plus the newest earlier round whose line-up differs from it
    (a driver change mid-season). The page must use each round's own
    entrants, not the last round's."""
    seasons = sorted(REPO_ROOT.glob("data/season_*.csv"))
    if not seasons:
        pytest.skip("no bundled season CSV")
    frame = pd.read_csv(seasons[-1], dtype={"driver_number": str})
    frame = frame[frame["grid"].notna()]
    year = int(seasons[-1].stem.split("_")[1])
    rounds = sorted(frame["round"].unique())
    if len(rounds) < 2:
        pytest.skip(f"the {year} season has fewer than two bundled rounds")
    entrants = frame.groupby("round")["driver"].agg(frozenset)
    last = rounds[-1]
    changed = [r for r in rounds[1:-1] if entrants[r] != entrants[last]]
    picked = [last] + changed[-1:]
    events = frame.groupby("round")["event"].first()
    return year, [(int(r), str(events[r])) for r in picked]


@pytest.mark.slow
@pytest.mark.parametrize("autofill", ["custom_autofill_quali", "custom_autofill_champ"])
def test_custom_race_page_uses_each_rounds_own_line_up(autofill):
    year, rounds = _custom_race_rounds()
    frame = pd.read_csv(REPO_ROOT / "data" / f"season_{year}.csv", dtype={"driver_number": str})
    at = AppTest.from_file(str(PAGES / "page_custom_race.py"), default_timeout=900)
    at.run()
    assert not at.exception
    at.sidebar.selectbox(key="custom_year").set_value(year)
    for round_number, event in rounds:
        if event not in at.sidebar.selectbox(key="custom_circuit").options:
            pytest.skip(f"{event} is not in the {year} schedule")
        at.sidebar.selectbox(key="custom_circuit").set_value(event)
        at.run()
        at.button(key=autofill).click().run()
        at.sidebar.button(key="custom_race_run").click().run()
        assert not at.exception and not at.error, event
        predicted = set(at.session_state["custom_race_result"]["prediction"]["driver"])
        assert predicted == set(frame.loc[frame["round"] == round_number, "driver"]), event
