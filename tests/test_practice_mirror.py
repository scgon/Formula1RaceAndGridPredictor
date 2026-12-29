"""Offline tests for the TracingInsights fallback of practice_features.

fixtures/tracinginsights_2026_chinese_gp_practice_1.json is the real file of
that session, cut down to the keys the pipelines read. Source:
github.com/TracingInsights/2026, Apache License 2.0."""

import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from requests.exceptions import ConnectionError as RequestConnectionError

import f1_common
import predict_race

FIXTURE = (Path(__file__).parent / "fixtures"
           / "tracinginsights_2026_chinese_gp_practice_1.json")


class _Response:
    def __init__(self, payload=None, status_code=200):
        self.payload, self.status_code = payload, status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise f1_common.requests.HTTPError(str(self.status_code))

    def json(self):
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


class _Session:
    """A practice session as fastf1 returns it; no laps = login required."""
    name = "Practice 1"

    def __init__(self, event="Chinese Grand Prix", laps=None):
        self.event, self._laps, self.loads = {"EventName": event}, laps, 0

    def load(self, **_kwargs):
        self.loads += 1

    @property
    def laps(self):
        if self._laps is None:
            raise f1_common.DataNotLoadedError("login required")
        return self._laps


def _serve(monkeypatch, response, session=None):
    """Answer every download with `response`; returns the requested URLs."""
    urls = []

    def _get(url, **_kwargs):
        urls.append(url)
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(f1_common, "requests",
                        SimpleNamespace(get=_get, HTTPError=f1_common.requests.HTTPError))
    session = session or _Session()

    def _get_session(_year, _rn, identifier):
        if identifier != "FP1":
            raise ValueError("no such session on a sprint weekend")
        return session

    monkeypatch.setattr(f1_common.fastf1, "get_session", _get_session)
    return urls


def test_fallback_equals_the_features_collected_from_fastf1(monkeypatch):
    # China 2026 was a sprint weekend with one practice session, and its
    # bundled values were collected from fastf1 before the login requirement
    urls = _serve(monkeypatch, _Response(json.loads(FIXTURE.read_text())))
    ours = f1_common.practice_features(2026, 2, predict_race.PRACTICE_SESSIONS)
    data = pd.read_csv(f1_common.DATA_DIR / "season_2026.csv", dtype={"driver_number": str})
    bundled = data[data["round"] == 2].set_index("driver_number")[predict_race.PRACTICE_COLS]
    assert urls == ["https://raw.githubusercontent.com/TracingInsights/2026/main/"
                    "Chinese%20Grand%20Prix/Practice%201/session_laptimes.json"]
    assert len(ours) > 15
    pd.testing.assert_frame_equal(ours.reindex(bundled.index)[predict_race.PRACTICE_COLS],
                                  bundled, check_dtype=False, check_names=False)


def test_only_clean_laps_count(monkeypatch):
    laps = [  # time, pin, pout, iacc, status
        (90.0, "None", "None", True, "1"),
        ("None", "None", "None", True, "1"),
        (80.0, 100.0, "None", True, "1"),
        (80.0, "None", 100.0, True, "1"),
        (80.0, "None", "None", False, "1"),
        (80.0, "None", "None", "None", "1"),
        (80.0, "None", "None", True, "12"),
        (80.0, "None", "None", True, "None"),
    ]
    time, pin, pout, iacc, status = map(list, zip(*laps))
    _serve(monkeypatch, _Response({
        "time": time, "pin": pin, "pout": pout, "iacc": iacc, "status": status,
        "lap": list(range(1, 9)), "stint": ["None"] + [1] * 7, "dNum": ["4"] * 8}))
    clean = f1_common.clean_practice_laps(
        f1_common.mirror_practice_laps(2026, "X Grand Prix", "Practice 1"))
    assert clean["seconds"].tolist() == [90.0]
    assert clean["DriverNumber"].tolist() == ["4"]


@pytest.mark.parametrize("response,reported", [
    (_Response(status_code=404), False),  # no such file: simply no data
    (_Response(status_code=500), True),
    (_Response(), True),
    (_Response({"time": [1.0]}), True),
    (RequestConnectionError("down"), True),
])
def test_missing_or_broken_files_mean_no_data(monkeypatch, capsys, response, reported):
    _serve(monkeypatch, response)
    assert f1_common.practice_features(2026, 2, ("FP1", "FP2")).empty
    assert ("unreadable" in capsys.readouterr().out) == reported
    assert f1_common._PRACTICE_FRAMES == {}  # asked again next time


def test_event_names_are_quoted(monkeypatch):
    urls = _serve(monkeypatch, _Response(status_code=404), _Session("São Paulo Grand Prix"))
    f1_common.practice_features(2026, 20, ("FP1",))
    assert "/S%C3%A3o%20Paulo%20Grand%20Prix/Practice%201/" in urls[0]


def test_fastf1_laps_win_and_sessions_are_loaded_once(monkeypatch):
    urls = _serve(monkeypatch, _Response(json.loads(FIXTURE.read_text())))
    laps = f1_common.mirror_practice_laps(2026, "Chinese Grand Prix", "Practice 1")
    urls.clear()
    session = _Session(laps=laps)
    urls = _serve(monkeypatch, _Response(status_code=404), session)
    first = f1_common.practice_features(2026, 2, ("FP1",))
    second = f1_common.practice_features(2026, 2, ("FP1",))
    assert not first.empty and first.equals(second)
    assert (session.loads, urls) == (1, [])


def test_mirror_only_never_loads_from_fastf1(monkeypatch):
    session = _Session()
    _serve(monkeypatch, _Response(json.loads(FIXTURE.read_text())), session)
    assert not f1_common.practice_features(2026, 2, ("FP1",), mirror_only=True).empty
    assert session.loads == 0
