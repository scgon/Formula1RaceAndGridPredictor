// Runs the project's own custom-race pipeline (pipelines/predict_custom_race.py)
// in the browser with Pyodide. scripts/fetch_pyodide.py puts Pyodide in place
// and scripts/export_predictions.py the pipeline with its data.
const VERSION = "314.0.8";
const PYODIDE = new URL(`pyodide/v${VERSION}/`, self.location).href;
const DATA = new URL("data/custom/", self.location).href;

const PREDICT = `
import json, sys
from functools import lru_cache

sys.path.insert(0, "/app/pipelines")
import f1_common
import predict_custom_race as custom

f1_common.VERBOSITY = 0
f1_common.set_model_cache(False)  # nothing here outlives the page


@lru_cache(maxsize=2)
def season_features(season):
    return custom.build_features(custom.load_data(season))


def predict(season, rnd, order):
    bundle = custom.custom_predictions(season_features(season), season, rnd, json.loads(order))
    lanes = {lane: {row.driver: {"position": int(row.pred_pos), "projected_finish": float(row.pred_finish)}
                    for row in bundle[lane].itertuples()}
             for lane in ("blend", "gain", "direct")}
    return json.dumps({"lanes": lanes, "train_races": int(bundle["train"]["round_key"].nunique()),
                       "train_from": int(bundle["train"]["season"].min())}, allow_nan=False)
`;

const step = (text) => self.postMessage({ type: "step", text });

async function download(path) {
  const response = await fetch(DATA + path);
  if (!response.ok) throw new Error(`${path}: HTTP ${response.status}`);
  return response;
}

async function prepare() {
  step("Downloading Python…");
  const [{ loadPyodide }, index] = await Promise.all([
    import(`${PYODIDE}pyodide.mjs`), download("index.json").then((r) => r.json())]);
  const python = await loadPyodide({ indexURL: PYODIDE });
  step("Downloading the prediction code and past races…");
  await Promise.all([
    python.loadPackage(["pandas", "scikit-learn"], { messageCallback: () => {} }),
    ...index.files.map(async (name) => {
      const content = new Uint8Array(await (await download(`app/${name}`)).arrayBuffer());
      python.FS.mkdirTree(`/app/${name.slice(0, name.lastIndexOf("/"))}`);
      python.FS.writeFile(`/app/${name}`, content);
    })]);
  step("Starting Python…");
  python.runPython(PREDICT);
  return python.globals.get("predict");
}

let ready;
self.onmessage = async ({ data: { season, round, order } }) => {
  try {
    const predict = await (ready ??= prepare());
    step("Training the models on every earlier race…");
    self.postMessage({ type: "done", result: JSON.parse(predict(season, round, JSON.stringify(order))) });
  } catch (error) {
    self.postMessage({ type: "error", text: String(error?.stack ?? error) });
  }
};
