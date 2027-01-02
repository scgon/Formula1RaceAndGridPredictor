"""The static pages (site/) and the JSON export must agree: same schema
version and a readable name for everything a pipeline can report."""

import hashlib
import io
import itertools
import json
import re
import shutil
import subprocess
from pathlib import Path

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
         "milestones": "milestones", "fantasy": "fantasy", "custom": "custom", "points": "points",
         "leaderboard": "leaderboard"}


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


@pytest.mark.parametrize("page", sorted(set(PAGES.values())))
def test_pages_import_what_they_use_from_common(page):
    """A missing import only fails in the browser, once the page draws that part."""
    exported = set(re.findall(r"^export (?:async )?(?:function|const) (\w+)", _script("common"), re.M))
    script = _script(page)
    imports = re.search(r"^import \{(.*?)\} from \"\./common\.js\";", script, re.M | re.S)
    body = script.replace(imports[0], "")
    called = {name for name in exported if re.search(rf"(?<![\w.]){name}\(", body)}
    own = set(re.findall(r"\b(?:function|const|let) (\w+)", body))
    assert called - own <= {name.strip() for name in imports[1].split(",")}


@pytest.mark.parametrize("page", ["race", "qualifying"])
def test_pages_offer_the_training_seasons(page):
    script = _script(page)
    assert "files.load(files.trained(file))" in script and "files.seasonSwitch(file, " in script


def test_race_page_offers_retirement_odds():
    assert "files.oddsSwitch(file, race)" in _script("race")
    assert set(re.findall(r"of\(d\)\.(\w+)", _script("race"))) == {
        "win_chance", "podium_chance", "projected_finish", "finish_low", "finish_high"}


def test_every_milestone_and_championship_has_a_page():
    assert set(_keys(_script("milestones"), "MILESTONES")) == set(predict_extras.TARGETS)
    # the rule named on the page is the one the podium is scored against
    note = predict_extras.TARGETS["podium"]["baseline_note"]
    assert f'podium: {{ name: "Podium finish", rule: "{note}" }}' in _script("milestones")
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


def test_pages_share_the_loader():
    loaders = {re.search(r'<svg class="lap".*?</svg>', (SITE / f"{page}.html").read_text(encoding="utf-8"), re.S)[0]
               for page in PAGES}
    assert len(loaders) == 1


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
