"""Schema and sanity checks for the bundled data/ CSVs — what a fresh
container (and every CI run) resolves from. A schema drift here is what
makes collect_season discard a season CSV and re-download it, and a broken
bundle breaks every cold app start, so the tests reuse the exact same
required-column definition as scripts/refresh_data.py."""

import re

import pandas as pd

import f1_common
import refresh_data  # scripts/refresh_data.py, on sys.path via conftest

BUNDLED_KINDS = {"season_": "race", "quali_season_": "grid",
                 "extras_season_": "extras"}


def _bundled(prefix):
    return sorted(f1_common.DATA_DIR.glob(f"{prefix}*.csv"))


def test_the_repo_bundles_season_data():
    assert _bundled("season_")
    assert _bundled("quali_season_")
    assert _bundled("extras_season_")


def test_every_bundled_season_has_the_required_schema():
    for prefix, kind in BUNDLED_KINDS.items():
        for path in _bundled(prefix):
            frame = pd.read_csv(path, dtype={"driver_number": str})
            missing = refresh_data.required_columns(kind) - set(frame.columns)
            assert not missing, f"{path.name}: missing {sorted(missing)}"


def test_bundled_seasons_have_full_grids():
    for prefix in BUNDLED_KINDS:
        for path in _bundled(prefix):
            frame = pd.read_csv(path)
            counts = frame.groupby("round").size()
            assert len(counts) > 0, path.name
            smallest = counts.idxmin()
            assert counts.min() >= 10, \
                f"{path.name}: round {smallest} looks truncated ({counts.min()} rows)"


def test_bundled_rounds_name_every_driver():
    """A round saved while the provider lagged can miss a new driver's code;
    form is keyed on that code, so the row would lose its history."""
    for prefix in BUNDLED_KINDS:
        for path in _bundled(prefix):
            frame = pd.read_csv(path, dtype={"driver_number": str})
            blank = frame.loc[frame["driver"].isna(), ["round", "driver_number"]]
            assert blank.empty, f"{path.name}: no driver code for {blank.values.tolist()}"


def test_race_and_qualifying_files_agree_on_every_round():
    """The two files are fetched separately, so one can keep a result the
    provider has corrected since (or lack times the other one has)."""
    for path in _bundled("quali_season_"):
        year = path.stem.split("_")[-1]
        race_path = f1_common.DATA_DIR / f"season_{year}.csv"
        quali, race = (pd.read_csv(p, dtype={"driver_number": str}) for p in (path, race_path))
        both = race.merge(quali, on=["round", "driver_number"], suffixes=("_race", "_quali"))
        for col in ("driver", "points", "quali_time"):
            a, b = both[f"{col}_race"], both[f"{col}_quali"]
            differ = both.loc[(a != b) & ~(a.isna() & b.isna()), ["round", "driver_number"]]
            assert differ.empty, f"{year}: {col} differs for {differ.values.tolist()}"


def test_milestone_and_qualifying_files_agree_on_final_practice():
    for path in _bundled("extras_season_"):
        quali_path = f1_common.DATA_DIR / path.name.replace("extras", "quali")
        extras, quali = (pd.read_csv(p, dtype={"driver_number": str}) for p in (path, quali_path))
        both = extras.merge(quali, on=["round", "driver_number"], suffixes=("_extras", "_quali"))
        assert len(both) == len(extras)
        known = both.dropna(subset=["fp3_best_delta_extras", "fp3_best_delta_quali"])
        assert not known.empty and (known["fp3_best_delta_extras"] == known["fp3_best_delta_quali"]).all()


def test_team_colors_bundle_is_wellformed():
    frame = pd.read_csv(f1_common.TEAM_COLORS_CSV)
    assert list(frame.columns) == ["year", "team", "color"]
    assert frame["color"].str.fullmatch(r"#[0-9a-fA-F]{6}").all()
    per_year = frame.groupby("year").size()
    assert per_year.min() >= 8  # an F1 grid has ten teams
    # every bundled season must be covered: a cold container renders colors
    # for any selectable year with zero fastf1 API calls
    for path in _bundled("season_"):
        year = int(path.stem.split("_")[1])
        assert year in set(per_year.index), f"{path.name} has no bundled colors"


def test_fantasy_price_bundle_is_wellformed():
    path = f1_common.DATA_DIR / "fantasy_prices.csv"
    frame = pd.read_csv(path)
    assert list(frame.columns) == ["year", "type", "name", "price"]
    assert set(frame["type"]) == {"driver", "constructor"}
    assert frame["name"].notna().all()
    assert (frame["price"] > 0).all()
    assert frame.groupby(["year", "type", "name"]).size().max() == 1
