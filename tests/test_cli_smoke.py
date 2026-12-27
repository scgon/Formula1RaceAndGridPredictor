"""The cheap import/argparse smoke test: --help exercises every module's
full import chain (fastf1, sklearn, the shared machinery) without loading
any session data, exactly as documented in AGENTS.md."""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]

PIPELINES = [
    "pipelines/predict_race.py",
    "pipelines/predict_grid.py",
    "pipelines/predict_championship.py",
    "pipelines/predict_extras.py",
    "pipelines/predict_fantasy.py",
    "pipelines/predict_custom_race.py",
]


@pytest.mark.parametrize("script", PIPELINES)
def test_pipeline_cli_help(script):
    result = subprocess.run(
        [sys.executable, "-u", script, "--help"],
        capture_output=True, text=True, cwd=REPO_ROOT, timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


def test_custom_race_runs_without_fastf1():
    """The custom-race pipeline also runs in the browser (Pyodide), where
    fastf1 and requests are not installed; it only reads bundled CSVs."""
    code = (
        "import sys\n"
        "sys.modules['fastf1'] = sys.modules['requests'] = None\n"  # import -> ModuleNotFoundError
        "sys.path.insert(0, 'pipelines')\n"
        "import f1_common, predict_custom_race as custom\n"
        "assert f1_common.fastf1 is None\n"
        "f1_common.setup()\n"
        "f1_common.set_model_cache(False)\n"
        "features = custom.build_features(custom.load_data(2019))\n"
        "rows = features[(features['season'] == 2019) & (features['round'] == 5)]\n"
        "order = list(rows.sort_values('grid')['driver'])\n"
        "bundle = custom.custom_predictions(features, 2019, 5, order)\n"
        "assert sorted(bundle['blend']['driver']) == sorted(order)\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True,
                            text=True, cwd=REPO_ROOT, timeout=120)
    assert result.returncode == 0, result.stderr
