"""Custom-race cases run identically on the command line and in the browser.

    python experiments/browser_custom_race/bench.py > reference.json
    python experiments/browser_custom_race/bench.py --tuning   # shortened search

worker.js loads this same file inside Pyodide, so a difference between the
two outputs comes from the platform or library versions, never the harness.
"""

import json
import platform
import random
import sys
import time
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipelines"))

start = time.perf_counter()
import f1_common as common  # noqa: E402
import predict_custom_race as custom  # noqa: E402
import sklearn.ensemble  # noqa: E402,F401  (lazy in the pipeline; timed as an import here)
IMPORT_SECONDS = time.perf_counter() - start

common.VERBOSITY = 0
common.set_model_cache(False)  # time real fits, never a cached model

#: (season, round, grid): the real grid, reversed, or a seeded shuffle
CASES = [(2025, 5, "real"), (2025, 5, "reversed"), (2025, 20, "shuffled"),
         (2026, 10, "real"), (2026, 15, "shuffled"), (2021, 12, "real")]


def grid_order(features, season, rnd, kind):
    rows = features[(features["season"] == season) & (features["round"] == rnd)]
    order = list(rows.sort_values(["grid", "driver_number"])["driver"])
    if kind == "reversed":
        order.reverse()
    elif kind == "shuffled":
        random.Random(42).shuffle(order)
    return order


def run_case(season, rnd, kind, profile="fast"):
    """One press of the page's Run button: read CSVs, features, both fits."""
    began = time.perf_counter()
    features = custom.build_features(custom.load_data(season))
    order = grid_order(features, season, rnd, kind)
    prepared = time.perf_counter()
    bundle = custom.custom_predictions(features, season, rnd, order, profile=profile)
    done = time.perf_counter()
    return {
        "case": f"{season} R{rnd} {kind} {profile}",
        "prepare_s": round(prepared - began, 3),
        "predict_s": round(done - prepared, 3),
        "train_rows": len(bundle["train"]),
        "lanes": {lane: [[r.driver, int(r.pred_pos), float(r.pred_finish)]
                         for r in bundle[lane].itertuples()]
                  for lane in ("gain", "direct", "blend")},
        "params": {lane: bundle[f"{lane}_params"] for lane in ("gain", "direct")},
    }


def run_tuning_sample(candidates=2):
    """The optimized profile with a shortened search. The full search tries
    TUNE_N_ITER candidates and takes minutes, so this only sizes one."""
    common.TUNE_N_ITER = candidates
    return run_case(*CASES[0], profile="optimized")


def environment():
    return {"python": platform.python_version(), "platform": sys.platform,
            "import_s": round(IMPORT_SECONDS, 3), "fastf1": common.fastf1 is not None,
            **{p: version(p) for p in ("numpy", "pandas", "scikit-learn")}}


if __name__ == "__main__":
    runs = ([run_tuning_sample()] if "--tuning" in sys.argv
            else [run_case(*case) for case in CASES])
    json.dump({"env": environment(), "runs": runs}, sys.stdout, indent=1, default=float)
