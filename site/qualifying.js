// The qualifying page: the predicted order against the last qualifying and the result.
import { asphalt, byPosition, callPointsChart, compared, driverTag, earlyRounds, firstChart, footer, h, build, importance, lineChart, lineKey,
  modelState, modelSwitch, openerNotice, openIndex, orderChart, percent, place, plural, POINTS, rulesLink, scoreTable, SHADES, show,
  sortableTable, start, table, td, th, tooEarly, topThree, total, trainedOn, withPrevious } from "./common.js";

const MODELS = {
  blend: { name: "Blended", about: "Averages the positions projected by the other two models." },
  anchor: { name: "Change", about: "Predicts places won or lost since the last qualifying." },
  direct: { name: "Direct", about: "Predicts the qualifying position outright." },
  persistence: { name: "Last qualifying", about: "Assumes everyone repeats their last qualifying." },
};

const EXPLAIN = {
  post: "This qualifying has been run. The models learned only from the rounds before it, so this is a fair test.",
  pre: "Qualifying hasn't happened yet. The models use season form and any practice data available.",
};

const polePoints = (right) => (right ? POINTS.call : 0);

function describe(d, lane) {
  const p = d.predictions[lane];
  return `${d.driver}, ${d.team}: ${d.last_quali === null ? "" : `last qualified ${place(d.last_quali)}, `}`
    + `predicted ${place(p.position)} (projected ${p.projected_position.toFixed(1)})`
    + `${d.quali === null ? "" : `, qualified ${place(d.quali)}`}.`;
}

function chart(data, lane, compare, readout) {
  const finished = data.mode === "post";
  const field = data.drivers.length;
  return orderChart({ drivers: data.drivers, lane, compare, finished, from: "last_quali", to: "quali", readout, describe,
    heads: ["Last time", "Predicted", "Result"],
    // the cars outside the top ten are knocked out in two equal groups
    cuts: [[10, "Q3"], [10 + Math.ceil((field - 10) / 2), "Q2"]],
    label: `Last qualifying and predicted order${finished ? " against the result" : ""}. The table below has the same numbers.` });
}

function polePicks(data, lane) {
  const result = data.mode === "post" && [1, 2, 3].map((n) => data.drivers.find((d) => d.quali === n)?.driver);
  return topThree({
    title: "Front of the grid", heads: ["Pole", "2nd", "3rd"],
    actual: result && result.every(Boolean) ? result : null,
    tag: (code) => driverTag(data, code),
    score: (codes, [pole]) => polePoints(codes[0] === pole),
    picks: data.lanes.map((m) => ({ name: MODELS[m].name, chosen: m === lane,
      codes: byPosition(data.drivers, m).slice(0, 3).map((d) => d.driver) })),
    note: { title: "In the top three, wrong place", key: "✓ right place, ~ in the top three in another place. Only the pole earns points." },
  });
}

function qualiTable(data, lane) {
  const post = data.mode === "post";
  const at = (d, m) => d.predictions[m]?.position ?? null;
  const columns = [
    ...data.lanes.map((m) => ({ name: MODELS[m].name, get: (d) => at(d, m), show: place })),
    { name: "Last qualifying", get: (d) => d.last_quali, show: place },
    post && { name: "Result", get: (d) => d.quali, show: place },
    post && { name: `${MODELS[lane].name} off by`,
      get: (d) => (d.quali === null || at(d, lane) === null ? null : Math.abs(at(d, lane) - d.quali)),
      show: (v) => (v === null ? "–" : v === 0 ? h("span", { class: "right" }, "exact") : String(v)) },
  ].filter(Boolean);
  return sortableTable(["Driver", "Team"], columns, data.drivers,
    (d) => [h("th", { scope: "row" }, driverTag(data, d.driver)), td(d.team)],
    post ? columns.length - 2 : data.lanes.indexOf(lane));
}

function record(data, lane, compare) {
  const { summary, rounds } = data.backtest;
  const section = h("section", null, h("h2", null, `Track record in ${data.season}`));
  if (!summary) {
    section.append(h("p", null, "There aren't enough completed rounds yet to score the models."));
    return section;
  }
  const name = MODELS[lane].name;
  const shown = compare ?? [{ key: lane, name }];
  const series = [...shown.map((m, i) => ({ name: `${m.name} model`, get: (r) => r[`${m.key}_mae`], cls: SHADES[i] })),
    { name: "Last qualifying", get: (r) => r.persistence_mae, cls: "base" }];
  const readout = h("p", { class: "readout" }, "Point at or tap a round to read its numbers.");
  const calls = h("p", { class: "readout" }, "Point at or tap a round to read who was picked.");
  const poles = Object.fromEntries(data.lanes.map((m) => [m, total(rounds, (r) => polePoints(r[`${m}_pole`]))]));
  const scores = Object.fromEntries(Object.entries(summary).map(([m, values]) => [m, { ...values, points: poles[m] ?? null }]));
  const early = rounds.filter((r) => Math.min(r.anchor_train_rounds, r.direct_train_rounds) < 2);
  return build(section, null, [
    h("p", null, `Scored over ${plural(rounds.length, "qualifying session")}, each predicted using only the rounds before it${withPrevious(data) ? `, those of ${data.season - 1} included` : ""}.${earlyRounds(data, rounds, "rounds")} `
      + "Repeating the last qualifying order is the bar to beat."),
    scoreTable(scores, MODELS, lane, [
      ["Average miss", (m) => m.mae, (v) => `${v.toFixed(2)} places`, Math.min],
      ["Pole right", (m) => m.pole_hit_rate ?? null, percent, Math.max],
      ["Top three drivers right", (m) => m.podium_hit_rate ?? null, percent, Math.max],
      ["Pole points", (m) => m.points, String, Math.max],
      ["Order match", (m) => m.rank_correlation ?? null, (v) => v.toFixed(2), Math.max],
    ]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      "Pole points are explained below. "
      + "Order match: 1 means the whole order was right, 0 means no better than chance."),
    early.length > 0 && h("p", { class: "quiet" },
      `Round ${early.map((r) => r.round).join(", ")} had too little to learn from, so the models could do little more than repeat the last qualifying.`),
    h("h3", { style: { marginTop: "2rem" } }, "Predicted and actual pole, round by round"),
    h("p", { class: "quiet" }, "A green outline marks a right call."),
    calls,
    firstChart({ rounds, models: shown, actual: "Pole", readout: calls,
      entry: (code) => data.drivers.find((d) => d.driver === code),
      label: `Actual pole of each round against the pick of ${compare ? "every model" : `the ${name} model`}. The round by round table has the same names.`,
      describe: (r) => `Round ${r.round}, ${r.event}: ${r.actual_top1} took pole. ${shown.map((m) => `${m.name} model picked ${r[`${m.key}_top1`]}`).join(", ")}.` }),
    h("h3", { style: { marginTop: "2rem" } }, "Average miss by round, in places"),
    lineKey(series), readout,
    lineChart({ rounds, series, readout,
      label: `Average miss by round: ${compare ? "every" : name} model against the last qualifying order. The round by round table has the same numbers.`,
      describe: (r) => `Round ${r.round}, ${r.event}: ${shown.map((m) => `${m.name.toLowerCase()} model off by ${r[`${m.key}_mae`].toFixed(2)}`).join(", ")}, last qualifying by ${r.persistence_mae.toFixed(2)}.` }),
    h("details", null, h("summary", null, `${name} model, round by round`),
      table([th("Round", true), th("Race"), th("Average miss", true), th("Last qualifying miss", true),
        th("Predicted pole"), th("Actual pole"), th("Pole points", true), th("Top three drivers right", true)],
      rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
        td(r[`${lane}_mae`].toFixed(2), true), td(r.persistence_mae.toFixed(2), true),
        td([driverTag(data, r[`${lane}_top1`]), r[`${lane}_top1`] === r.actual_top1 && h("span", { class: "right" }, " ✓")]),
        td(driverTag(data, r.actual_top1)), td(polePoints(r[`${lane}_pole`]), true),
        td(`${r[`${lane}_podium`]} of 3`, true)))))]);
}

/** The pole points of every qualifying the track record covers, added up. */
function poleSection(data, lane, compare) {
  const { rounds } = data.backtest;
  if (!rounds.length) return null;
  const name = MODELS[lane].name;
  const shown = compare ?? [{ key: lane, name }];
  const scored = total(rounds, (r) => polePoints(r[`${lane}_pole`]));
  return h("section", null, h("h2", null, "Pole points"),
    h("p", null, `Predicting the driver on pole earns ${POINTS.call} points. `
      + `The ${name.toLowerCase()} model scored ${scored} of a possible ${POINTS.call * rounds.length} over ${plural(rounds.length, "qualifying session")}. `,
    rulesLink(), "."),
    h("h3", { style: { marginTop: "1.5rem" } }, "Pole points added up over the season"),
    callPointsChart({ rounds, readout: h("p", { class: "readout" }, "Point at or tap a round to read the totals."),
      series: shown.map((m, i) => ({ name: `${m.name} model`, cls: SHADES[i], hit: (r) => r[`${m.key}_pole`] === 1 })),
      label: `Running pole points: ${compare ? "every" : name} model. The round by round table above has the points of each round.` }));
}

start(async () => {
  const files = await openIndex("grid");
  const file = files.choose();
  if (!file) return tooEarly(files, "Qualifying");
  const data = await files.load(files.trained(file));
  files.picker(undefined, file);
  const render = () => {
    const { lane } = state;
    const readout = h("p", { class: "readout" }, "Point at or tap a driver to follow them.");
    show(`${data.event} ${data.season}: F1 qualifying prediction`,
      asphalt(h("h1", null, data.event),
      h("p", null, `Qualifying, ${data.season} season, round ${data.round}. `, EXPLAIN[data.mode]),
      files.isLast(undefined, file) && h("p", { class: "notice" },
        "There's no upcoming qualifying to predict right now, so this is the latest one."),
      openerNotice(data),
      modelSwitch(MODELS, data.lanes, state),
      files.seasonSwitch(file, data),
      h("div", { class: "lead scored" }, h("div", null, readout, chart(data, lane, compared(MODELS, data.lanes, state), readout)),
        h("aside", null, polePicks(data, lane)))),
      h("section", null, h("h2", null, data.mode === "post" ? "Predictions against the result" : "Full prediction"),
        qualiTable(data, lane)),
      record(data, lane, compared(MODELS, data.lanes, state)),
      poleSection(data, lane, compared(MODELS, data.lanes, state)),
      importance(Object.fromEntries(Object.entries(data.importance).map(([m, list]) => [`${MODELS[m].name} model`, list])),
        "How many places worse the predictions get when one piece of information is scrambled. "
        + "The blended model uses both lists."),
      footer(files.index, trainedOn(data.training, "round")));
  };
  const state = modelState(files.query, MODELS, data, render);
  render();
});
