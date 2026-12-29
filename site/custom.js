// The custom race page: the reader sets the grid of a past race, and the
// project's own pipeline predicts the finish in their browser (custom-worker.js).
import { asphalt, byPosition, compared, driverTag, footer, h, modelState, modelSwitch, nameTag, MOST_PODIUM, openIndex, orderChart, place, plural,
  podiumPoints, POINTS, rulesLink, show, sortableTable, start, td, topThree } from "./common.js";

const MODELS = {
  blend: { name: "Blended", about: "Averages the finishes projected by the other two models." },
  gain: { name: "Gain", about: "Predicts places won or lost from the starting grid." },
  direct: { name: "Direct", about: "Predicts the finishing place outright." },
};
const HINT = matchMedia("(any-hover: hover)").matches
  ? "Drag a driver to a new place. Or select a driver, then the place they should start from."
  : "Tap a driver, then the place they should start from.";

const sameOrder = (a, b) => a.length === b.length && a.every((code, i) => code === b[i]);
const button = (text, onclick) => h("button", { type: "button", class: "plain", onclick }, text);

/** The grid as painted start boxes. Moving a driver shifts the ones between. */
function gridBuilder(changed) {
  const list = h("ol", { class: "boxes" });
  const hint = h("p", { class: "readout", role: "status" });
  let drivers = [];
  let order = [];
  let picked = null;

  const draw = (focus) => {
    list.replaceChildren(...order.map((code, i) => {
      const driver = drivers.find((d) => d.driver === code);
      return h("li", null, h("button", {
        type: "button", "data-at": i, "aria-pressed": String(picked === i),
        "aria-label": `${place(i + 1)}: ${code}, ${driver.team}`,
        onclick: () => select(i), onkeydown: (e) => key(e, i), onpointerdown: (e) => drag(e, i),
      }, h("span", { class: "at" }, i + 1), nameTag(code, driver), h("span", { class: "team" }, driver.team)));
    }));
    if (focus !== undefined) list.querySelector(`[data-at="${focus}"]`).focus();
  };
  const move = (from, to) => {
    const [code] = order.splice(from, 1);
    order.splice(to, 0, code);
    hint.textContent = `${code} now starts ${place(to + 1)}.`;
    changed();
  };
  const select = (i) => {
    if (picked === null) {
      picked = i;
      hint.textContent = `${order[i]} selected. Select the place to start from, or use the arrow keys.`;
    } else {
      if (picked === i) hint.textContent = HINT;
      else move(picked, i);
      picked = null;
    }
    draw(i);
  };
  const key = (event, i) => {
    const by = { ArrowUp: -1, ArrowLeft: -1, ArrowDown: 1, ArrowRight: 1 }[event.key];
    if (event.key === "Escape" && picked !== null) {
      picked = null;
      hint.textContent = HINT;
      draw(i);
    } else if (by && picked === i) {
      event.preventDefault();
      if (!order[i + by]) return;
      move(i, i + by);
      picked = i + by;
      draw(picked);
    }
  };
  // Dragging is for a mouse: on a touch screen it would get in the way of scrolling.
  const drag = (event, i) => {
    if (event.pointerType !== "mouse" || event.button !== 0) return;
    const box = event.currentTarget;
    const stop = new AbortController();
    let target = null;
    let moved = false;
    const over = (e) => document.elementFromPoint(e.clientX, e.clientY)?.closest(".boxes [data-at]");
    const end = () => {
      stop.abort();
      box.classList.remove("held");
      box.style.transform = "";
      target?.classList.remove("target");
    };
    addEventListener("pointermove", (e) => {
      const [dx, dy] = [e.clientX - event.clientX, e.clientY - event.clientY];
      if (!moved && Math.hypot(dx, dy) < 5) return;
      moved = true;
      box.classList.add("held");
      box.style.transform = `translate(${dx}px, ${dy}px)`;
      target?.classList.remove("target");
      target = over(e);
      target?.classList.add("target");
    }, { signal: stop.signal });
    addEventListener("pointerup", () => {
      end();
      if (!moved) return;
      // the click that ends a drag is not a selection
      addEventListener("click", (e) => { e.stopPropagation(); e.preventDefault(); }, { capture: true, once: true });
      setTimeout(() => {
        picked = null;
        if (target && Number(target.dataset.at) !== i) move(i, Number(target.dataset.at));
        draw();
      });
    }, { signal: stop.signal });
    addEventListener("pointercancel", end, { signal: stop.signal });
  };
  return {
    node: h("div", null, hint, list),
    get order() { return [...order]; },
    set(race, next) {
      drivers = race.drivers;
      order = [...next];
      picked = null;
      hint.textContent = HINT;
      draw();
    },
  };
}

/** One worker for the whole visit: only its first prediction has to download. */
function predictor() {
  let worker = null;
  return {
    get ready() { return worker !== null; },
    run: (task, step) => new Promise((resolve, reject) => {
      const fail = (text) => {
        worker.terminate();
        worker = null;
        reject(new Error(text));
      };
      worker ??= new Worker("custom-worker.js", { type: "module" });
      worker.onerror = (event) => fail(event.message || "the worker did not start");
      worker.onmessage = ({ data }) => {
        if (data.type === "step") step(data.text);
        else if (data.type === "done") resolve(data.result);
        else fail(data.text);
      };
      worker.postMessage(task);
    }),
  };
}

const describe = (d, lane) => `${d.driver}, ${d.team}: starts ${place(d.start)}, predicted `
  + `${place(d.predictions[lane].position)} (projected ${d.predictions[lane].projected_finish.toFixed(1)}).`;

/** The real podium, for a prediction made from the real grid: only that one can
    be scored. */
function realPodium(run) {
  if (!sameOrder(run.order, run.race.drivers.map((d) => d.driver))) return null;
  const podium = [1, 2, 3].map((n) => run.drivers.find((d) => d.finish === n)?.driver);
  return podium.every(Boolean) ? podium : null;
}
const firstThree = (run, m) => byPosition(run.drivers, m).slice(0, 3).map((d) => d.driver);

function pointsSection(run, lane, podium) {
  return h("section", null, h("h2", null, "Podium points"),
    h("p", null, `A driver predicted in the right podium place earns ${POINTS.exact} points, one on the podium in another place ${POINTS.misplaced}. `,
      !podium && "A grid of your own has no real result to score against. Set the real grid to see what the models earn. ", rulesLink(), "."),
    podium && h("dl", { class: "bars score" }, run.lanes.flatMap((m) => {
      const points = podiumPoints(firstThree(run, m), podium);
      return [h("dt", null, m === lane ? h("strong", null, MODELS[m].name) : MODELS[m].name),
        h("dd", null, h("i", { style: { width: `${(75 * points) / MOST_PODIUM}%` } }), `${points} of ${MOST_PODIUM}`)];
    })));
}

function resultTable(run, lane) {
  const own = !sameOrder(run.order, run.race.drivers.map((d) => d.driver));
  const columns = [
    ...Object.keys(MODELS).map((m) => ({ name: MODELS[m].name, get: (d) => d.predictions[m].position, show: place })),
    { name: own ? "Your grid" : "Grid", get: (d) => d.start, show: place },
    own && { name: "Real grid", get: (d) => d.grid, show: place },
    { name: "Real result", get: (d) => d.finish, show: place },
  ].filter(Boolean);
  return [sortableTable(["Driver", "Team"], columns, run.drivers,
    (d) => [h("th", { scope: "row" }, driverTag(run, d.driver)), td(d.team)], Object.keys(MODELS).indexOf(lane)),
  own && h("p", { class: "quiet", style: { marginTop: ".5rem" } },
    "The real result came from the real grid, so it doesn't show whether this prediction is right.")];
}

start(async () => {
  const files = await openIndex("custom");
  const { index, query } = files;
  const python = predictor();
  const seasons = new Map(); // year -> its races, once loaded
  let season;
  let race;
  let run = null;
  let busy = false;

  const status = h("p", { class: "readout", role: "status" });
  const lights = h("span", { class: "lights", hidden: true, "aria-hidden": "true" }, Array.from({ length: 5 }, () => h("i")));
  const results = h("div", { class: "bare" });
  const real = () => race.drivers.map((d) => d.driver);
  const keep = () => {
    query.set("race", `${season.season}-${String(race.round).padStart(2, "0")}`);
    if (sameOrder(builder.order, real())) query.delete("grid");
    else query.set("grid", builder.order.join(","));
    history.replaceState(null, "", `?${query}`.replaceAll("%2C", ","));
  };
  const idle = () => {
    go.disabled = busy;
    if (busy) return;
    const stale = run && !(run.race === race && sameOrder(run.order, builder.order));
    status.textContent = stale ? "The prediction below is for the race and grid you had before."
      : run || python.ready ? ""
        : "The first prediction downloads about 35 MB, because it runs in your browser. Later ones take a few seconds.";
  };
  const builder = gridBuilder(() => { keep(); idle(); });
  const go = h("button", { type: "button", class: "go", onclick: () => predict() }, "Predict this race");

  const byPoints = button("Championship order", () => fill([...race.drivers]
    .sort((a, b) => b.points - a.points).map((d) => d.driver)));
  const fill = (order) => { builder.set(race, order); keep(); idle(); };
  const chooseRace = (round, order) => {
    race = season.races.find((r) => r.round === round) ?? season.races.at(-1);
    races.value = race.round;
    byPoints.hidden = race.drivers.every((d) => !d.points); // the season's first race
    const valid = order && sameOrder([...order].sort(), real().sort());
    fill(valid ? order : real());
  };
  const chooseSeason = async (year, round, order) => {
    if (!seasons.has(year)) seasons.set(year, await files.load(`${year}.json`));
    season = seasons.get(year);
    years.value = year;
    races.replaceChildren(...season.races.map((r) => h("option", { value: r.round }, `${r.round}. ${r.event}`)));
    chooseRace(round, order);
  };
  const years = h("select", { id: "season", onchange: async () => {
    try {
      await chooseSeason(Number(years.value));
    } catch (error) {
      console.error(error);
      years.value = season.season;
      status.textContent = "That season couldn't be loaded. Choose it again to retry.";
    }
  } }, [...index.seasons].reverse().map((year) => h("option", { value: year }, year)));
  const races = h("select", { id: "race", onchange: () => chooseRace(Number(races.value)) });

  async function predict() {
    const task = { race, season: season.season, order: builder.order };
    busy = true;
    go.disabled = true;
    lights.hidden = false;
    let failed = false;
    try {
      const result = await python.run({ season: task.season, round: race.round, order: task.order },
        (text) => { status.textContent = text; });
      run = { ...task, ...result, lanes: Object.keys(MODELS), drivers: task.race.drivers.map((d) => ({ ...d,
        start: task.order.indexOf(d.driver) + 1,
        predictions: Object.fromEntries(Object.keys(MODELS).map((m) => [m, result.lanes[m][d.driver]])) })) };
      const state = modelState(query, MODELS, run, () => draw(state));
      draw(state);
    } catch (error) {
      console.error(error);
      failed = true;
    }
    busy = false;
    lights.hidden = true;
    idle();
    if (failed) status.textContent = "The prediction didn't finish. Check your connection and try again.";
    else results.querySelector("h2").scrollIntoView();
  }

  function draw(state) {
    const { lane } = state;
    const podium = realPodium(run);
    const readout = h("p", { class: "readout" }, "Point at or tap a driver to follow them.");
    results.replaceChildren(h("section", { class: "asphalt" },
      h("h2", null, `Predicted finish: ${run.race.event} ${run.season}`),
      modelSwitch(MODELS, run.lanes, state),
      h("div", { class: "lead scored" },
        h("div", null, readout, orderChart({ drivers: run.drivers, lane, compare: compared(MODELS, run.lanes, state), finished: false, from: "start", boxes: true,
          heads: ["Grid", "Predicted"], cuts: [[3, "podium"], [10, "points"]], readout, describe,
          label: "Your starting grid and the predicted order. The table below has the same numbers." })),
        h("aside", null, topThree({ title: "Podium picks", heads: ["1st", "2nd", "3rd"], actual: podium, score: podiumPoints,
          tag: (code) => driverTag(run, code),
          picks: run.lanes.map((m) => ({ name: MODELS[m].name, chosen: m === lane,
            codes: firstThree(run, m) })),
          note: { title: "On the podium, wrong place", key: "✓ right place, ~ on the podium in another place" } })))),
    h("section", null, h("h2", null, "Full prediction"), ...resultTable(run, lane).filter(Boolean),
      h("p", { class: "quiet", style: { marginTop: ".5rem" } },
        `The models learned from the ${plural(run.train_races, "race")} before this one, back to ${run.train_from}. `
        + "They know the grid, recent form, points and past results at the circuit, but not practice pace or the weather. "
        + "The less your grid looks like a real one, the less the prediction means.")),
    pointsSection(run, lane, podium));
  }

  const [, year, round] = /^(\d{4})-(\d{2})$/.exec(query.get("race") ?? "") ?? [];
  const known = index.seasons.includes(Number(year));
  await chooseSeason(known ? Number(year) : index.seasons.at(-1), known ? Number(round) : undefined,
    query.get("grid")?.split(","));
  show("F1 custom race",
    asphalt(h("h1", null, "Custom race"),
    h("p", null, "What if they had lined up differently? Take a real race, set your own grid, "
      + "and see how the models think it would finish."),
    h("div", { class: "setup" }, h("label", { for: "season" }, "Season"), years, h("label", { for: "race" }, "Race"), races),
    h("div", { class: "fill" }, h("span", null, "Set the grid to"),
      button("Real grid", () => fill(real())), byPoints, button("Reversed", () => fill(builder.order.reverse()))),
    builder.node,
    h("div", { class: "run" }, go, lights, status)),
    results,
    footer(index, "Everything on this page is worked out on your own device."));
  idle();
});
