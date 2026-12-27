"""The static race page (site/) and the JSON export must agree: same schema
version, and a readable name for every feature the race model can report."""

import re
from pathlib import Path

import export_predictions
import predict_race

SCRIPT = (Path(__file__).resolve().parents[1] / "site" / "race.js").read_text(encoding="utf-8")


def test_schema_version_matches_the_export():
    assert int(re.search(r"^const SCHEMA = (\d+);", SCRIPT, re.M)[1]) == export_predictions.SCHEMA_VERSION


def test_every_feature_has_a_readable_name():
    block = re.search(r"^const FEATURES = \{(.*?)^\};", SCRIPT, re.M | re.S)[1]
    assert set(re.findall(r"^  (\w+):", block, re.M)) == set(predict_race.FEATURES)
