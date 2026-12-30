// Runs the unmodified custom-race pipeline in a Web Worker through Pyodide.
const CDN = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const ROOT = new URL("../../", self.location).href;
const post = (type, data) => self.postMessage({ type, data });

async function main() {
  const { loadPyodide } = await import(CDN + "pyodide.mjs");
  const timings = {};
  let mark = performance.now();
  const lap = (name) => {
    timings[name] = +((performance.now() - mark) / 1000).toFixed(3);
    post("log", `${name}: ${timings[name]} s`);
    mark = performance.now();
  };
  const py = await loadPyodide({ indexURL: CDN });
  lap("python runtime");
  await py.loadPackage(["pandas", "scikit-learn"], { messageCallback: () => {} });
  lap("packages");

  const years = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026];
  const files = ["pipelines/f1_common.py", "pipelines/retirements.py",
    "pipelines/milestone_odds.py", "pipelines/win_odds.py", "pipelines/predict_race.py",
    "pipelines/predict_custom_race.py", "experiments/browser_custom_race/bench.py",
    ...years.map((y) => `data/season_${y}.csv`)];
  for (const dir of ["pipelines", "data", "experiments/browser_custom_race"])
    py.FS.mkdirTree("/app/" + dir);
  await Promise.all(files.map(async (f) => {
    const res = await fetch(ROOT + f);
    if (!res.ok) throw new Error(`${f}: HTTP ${res.status}`);
    py.FS.writeFile("/app/" + f, new Uint8Array(await res.arrayBuffer()));
  }));
  lap("app files");
  py.runPython(`
import sys, json
sys.path.insert(0, "/app/experiments/browser_custom_race")
import bench`);
  lap("python imports");

  const runs = [];
  const run = (call) => {
    const r = JSON.parse(py.runPython(`json.dumps(bench.${call}, default=float)`));
    runs.push(r);
    post("log", `${r.case}: prepare ${r.prepare_s} s, predict ${r.predict_s} s`);
  };
  if (self.location.search === "?tuning") run("run_tuning_sample()");
  else {
    const n = py.runPython("len(bench.CASES)");
    for (let i = 0; i < n; i++) run(`run_case(*bench.CASES[${i}])`);
  }
  const env = JSON.parse(py.runPython("json.dumps(bench.environment())"));
  const net = performance.getEntriesByType("resource")
    .map((e) => ({ url: e.name, bytes: e.transferSize, size: e.encodedBodySize }));
  post("done", { env, timings, runs, net });
}
main().catch((e) => post("error", String(e.stack || e)));
