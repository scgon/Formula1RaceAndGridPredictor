"""The static pages (site/) and the JSON export must agree: same schema
version, a readable name for everything a pipeline can report, and the same
fantasy teams as the pipeline's optimizer."""

import hashlib
import io
import itertools
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import export_predictions
import f1_common
import fetch_pyodide
import predict_championship
import predict_extras
import predict_fantasy
import predict_grid
import predict_race

SITE = Path(__file__).resolve().parents[1] / "site"
PAGES = {"index": "race", "qualifying": "qualifying", "championship": "championship",
         "milestones": "milestones", "fantasy": "fantasy", "custom": "custom", "points": "points"}


def _script(name):
    return (SITE / f"{name}.js").read_text(encoding="utf-8")


def _keys(script, constant):
    block = re.search(rf"^const {constant} = \{{(.*?)^\}};", script, re.M | re.S)[1]
    return re.findall(r"^  (\w+):", block, re.M)


def test_schema_version_matches_the_export():
    assert int(re.search(r"^const SCHEMA = (\d+);", _script("common"), re.M)[1]) == export_predictions.SCHEMA_VERSION


def test_every_feature_has_a_readable_name():
    features = set(predict_race.FEATURES) | set(predict_grid.FEATURES) | set(predict_fantasy.FEATURES)
    for spec in (*predict_championship.CHAMPIONSHIPS.values(), *predict_extras.TARGETS.values()):
        features |= set(spec["features"])
    names = _keys(_script("common"), "FEATURES")
    assert len(names) == len(set(names))
    assert set(names) == features


@pytest.mark.parametrize("page", ["race", "qualifying"])
def test_pages_offer_the_training_seasons(page):
    script = _script(page)
    assert "files.load(files.trained(file))" in script and "files.seasonSwitch(file, " in script


def test_every_milestone_and_championship_has_a_page():
    assert set(_keys(_script("milestones"), "MILESTONES")) == set(predict_extras.TARGETS)
    kinds = re.search(r"^const KINDS = \{(.*?)\};", _script("championship"), re.M)[1]
    assert set(re.findall(r"(\w+):", kinds)) == set(predict_championship.CHAMPIONSHIPS)


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_podium_points_match_the_pipeline():
    actual = ["VER", "PIA", "ANT"]
    cases = [list(p) for p in itertools.permutations([*actual, "NOR", "RUS"], 3)]
    # a real import: common.js touches the page only inside its functions
    code = f"""import {{ podiumBars, podiumPoints, POINTS }} from {json.dumps((SITE / "common.js").as_uri())};
const cases = {json.dumps(cases)}, actual = {json.dumps(actual)};
const [[exact, misplaced]] = podiumBars("m", null);
console.log(JSON.stringify({{ POINTS, scores: cases.map((c) => podiumPoints(c, actual)), split: cases.map((c) => {{
  const r = {{ m_points: podiumPoints(c, actual), m_podium: c.filter((d) => actual.includes(d)).length }};
  return [exact.get(r), misplaced.get(r)]; }}) }}));"""
    run = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert result["POINTS"] == {"exact": 15, "misplaced": 5, "call": f1_common.CALL_POINTS} and f1_common.CALL_POINTS == 10
    assert result["scores"] == [predict_race.podium_points(c, actual) for c in cases]
    for case, split in zip(cases, result["split"]):
        right = sum(a == b for a, b in zip(case, actual))
        assert split == [15 * right, 5 * (len(set(case) & set(actual)) - right)]


@pytest.mark.parametrize("page", PAGES)
def test_pages_share_the_navigation(page):
    html = (SITE / f"{page}.html").read_text(encoding="utf-8")
    assert f'src="{PAGES[page]}.js"' in html
    assert "default-src 'self'" in html
    links = re.findall(r'<a href="([^"]+)"( aria-current="page")?>', html)
    assert [href for href, _ in links] == ["./", *(f"{name}.html" for name in list(PAGES)[1:])]
    assert [bool(here) for _, here in links] == [name == page for name in PAGES]


def test_cloudflare_headers_repeat_the_page_policy():
    page = re.search(r'Content-Security-Policy" content="([^"]+)"', (SITE / "index.html").read_text(encoding="utf-8"))[1]
    header = re.search(r"^  Content-Security-Policy: (.+)$", (SITE / "_headers").read_text(encoding="utf-8"), re.M)[1]
    assert header == f"{page}; frame-ancestors 'none'"


def test_only_the_custom_race_worker_may_compile_webassembly():
    rules = re.sub(r"^#.*\n", "", (SITE / "_headers").read_text(encoding="utf-8"), flags=re.M)
    wider = [block for block in rules.split("\n\n") if "unsafe" in block]
    assert len(wider) == 1 and wider[0].lstrip().startswith("/custom-worker.js\n  ! Content-Security-Policy\n")
    assert re.findall(r"'(\S*unsafe\S*)'", wider[0]) == ["wasm-unsafe-eval"]


def test_worker_uses_the_pyodide_that_is_downloaded():
    assert f'const VERSION = "{fetch_pyodide.VERSION}";' in _script("custom-worker")


def test_pyodide_packages_include_their_dependencies():
    lock = {"packages": {name: {"file_name": f"{name}.whl", "sha256": name * 2, "depends": needs}
                         for name, needs in {"a": ["B"], "b": ["c", "a"], "c": [], "other": []}.items()}}
    assert fetch_pyodide.package_files(lock, ["a"]) == {"a.whl": "aa", "b.whl": "bb", "c.whl": "cc"}


def test_pyodide_download_is_verified(monkeypatch, tmp_path):
    monkeypatch.setattr(fetch_pyodide, "TARGET", tmp_path)
    monkeypatch.setattr(fetch_pyodide.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"file"))
    with pytest.raises(ValueError, match="SHA-256"):
        fetch_pyodide.fetch("x", "0" * 64)
    assert not list(tmp_path.iterdir())
    good = hashlib.sha256(b"file").hexdigest()
    assert fetch_pyodide.fetch("x", good) == 4
    assert fetch_pyodide.fetch("x", good) == 0  # already there


def test_not_found_page_works_at_any_depth():
    html = (SITE / "404.html").read_text(encoding="utf-8")
    links = [link for link in re.findall(r'href="([^"]+)"', html) if not link.startswith("data:")]
    assert links == ["/favicon.ico", "/favicon.svg", "/apple-touch-icon.png", "/style.css", "/", *(f"/{name}.html" for name in list(PAGES)[1:])]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_browser_optimizer_matches_the_pipeline():
    rng = np.random.default_rng(7)
    drivers = pd.DataFrame({"driver": [f"D{i:02d}" for i in range(16)], "team": [f"T{i // 2}" for i in range(16)],
                            "pred_points": rng.uniform(-12, 40, 16).round(2)})
    teams = pd.DataFrame({"team": [f"T{i}" for i in range(8)], "pred_points": rng.uniform(-5, 80, 8).round(2)})
    d_prices = dict(zip(drivers["driver"], rng.uniform(3, 30, 16).round(1).tolist()))
    c_prices = dict(zip(teams["team"], rng.uniform(3, 35, 8).round(1).tolist()))
    cheapest = round(sum(sorted(d_prices.values())[:5]) + sum(sorted(c_prices.values())[:2]), 1)
    budgets = [cheapest, 60, 75.5, 100, 200]
    assets = [[{"name": name, "price": prices[name], "points": points}
               for name, points in zip(frame[key], frame["pred_points"])]
              for frame, key, prices in ((drivers, "driver", d_prices), (teams, "team", c_prices))]
    code = f"""import {{ bestTeams, cheapestTeam }} from {json.dumps((SITE / "optimizer.js").as_uri())};
const [drivers, constructors] = {json.dumps(assets)};
const names = (list) => list.map((a) => a.name).sort();
console.log(JSON.stringify({{ cheapest: cheapestTeam(drivers, constructors), none: bestTeams(drivers, constructors, 1),
  teams: {json.dumps(budgets)}.map((budget) => bestTeams(drivers, constructors, budget).map((t) =>
    [names(t.drivers), names(t.constructors), t.drs.name, t.cost, t.points])) }}));"""
    run = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert result["cheapest"] == pytest.approx(cheapest) and result["none"] == []
    for budget, found in zip(budgets, result["teams"]):
        # a hair of slack: the pipeline adds prices as floats, the page in cents
        expected = predict_fantasy.optimize_team(drivers, teams, d_prices, c_prices, budget=budget + 1e-6)
        assert found == [[sorted(d["name"] for d in t["drivers"]), sorted(c["name"] for c in t["constructors"]),
                          t["drs"], pytest.approx(t["cost"]), pytest.approx(t["points"])]
                         for t in (expected["optimal"], *expected["alternatives"])]
