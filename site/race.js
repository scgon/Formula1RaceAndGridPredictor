// The race page: the predicted finishing order against the grid and the result.
import { asphalt, byPosition, compared, driverTag, earlyRounds, firstChart, footer, h, build, importance, lineChart, lineKey, modelState, modelSwitch,
  MOST_PODIUM, openerNotice, openIndex, orderChart, percent, place, plural, podiumBars, podiumPoints, POINTS, pointsChart,
  projectionChart, rulesLink, scoreTable, SHADES, show, sortableTable, start, table, td, th, tooEarly, topThree, total, trainedOn,
  withPrevious } from "./common.js";

const MODELS = {
  blend: { name: "Blended", about: "Averages the finishes projected by the other two models." },
  gain: { name: "Gain", about: "Predicts places won or lost from the starting grid." },
  direct: { name: "Direct", about: "Predicts the finishing place outright." },
  grid: { name: "Grid order", about: "Assumes everyone finishes where they start." },
};

const EXPLAIN = {
  post: "This race has been run. The models learned only from the races before it, so this is a fair test.",
  pre: "Qualifying is done. The grid shown is the qualifying order, so any grid penalties are not included.",
  prequali: "Qualifying hasn't happened yet, so there is no grid. The direct model predicts alone, from season form and any practice data available.",
  pending: "Qualifying is done but its results aren't published yet. Until they are, the direct model predicts alone, without a grid.",
};

/** A chance as a whole percentage, without calling a small one impossible. */
const chance = (value) => (value < 0.005 ? "<1%" : percent(value));

const retired = (d) => d.status !== null && !/^(finished|lapped|\+)/i.test(d.status);

function describe(d, lane) {
  const p = d.predictions[lane];
  const parts = [`${d.driver}, ${d.team}:`];
  if (d.grid !== null) parts.push(`starts ${place(d.grid)},`);
  parts.push(`predicted ${place(p.position)} (projected ${p.projected_finish.toFixed(1)})`);
  if (d.finish !== null) parts.push(`${retired(d) ? "retired, classified" : "finished"} ${place(d.finish)}`);
  else if (d.status) parts.push(d.status.toLowerCase());
  return parts.join(" ").replace(/\) (.+)$/, "), $1") + ".";
}

function chart(race, lane, compare, readout) {
  if (race.mode === "prequali")
    return projectionChart({ drivers: race.drivers, lane, readout, describe,
      value: (d) => d.predictions[lane].projected_finish,
      label: "Projected finish of every driver. The table below has the same numbers." });
  const finished = race.mode === "post";
  return orderChart({ drivers: race.drivers, lane, compare, finished, from: "grid", to: "finish", boxes: true, readout, describe,
    heads: ["Grid", "Predicted", "Result"], cuts: [[3, "podium"], [10, "points"]],
    note: (d) => retired(d) && "retired",
    label: `Starting grid and predicted order${finished ? " against the result" : ""}. The table below has the same numbers.` });
}

const podiumPicks = (race, lane) => topThree({
  title: "Podium picks", heads: ["1st", "2nd", "3rd"], actual: race.actual_podium,
  tag: (code) => driverTag(race, code), score: podiumPoints,
  picks: race.lanes.map((m) => ({ name: MODELS[m].name, chosen: m === lane && race.lanes.length > 1,
    codes: byPosition(race.drivers, m).slice(0, 3).map((d) => d.driver) })),
  note: { title: "On the podium, wrong place", key: "✓ right place, ~ on the podium in another place" },
});

function raceTable(race, lane) {
  const post = race.mode === "post";
  const miss = (d) => (d.finish === null ? null : Math.abs(d.predictions[lane].position - d.finish));
  const columns = [
    ...race.lanes.map((m) => ({ name: MODELS[m].name, get: (d) => d.predictions[m].position, show: place })),
    race.lanes.length === 1 && { name: "Projected finish", get: (d) => d.predictions[lane].projected_finish, show: (v) => v.toFixed(1) },
    race.mode !== "prequali" && { name: "Grid", get: (d) => d.grid, show: place },
    post && { name: "Result", get: (d) => d.finish, show: (v, d) =>
      (v === null ? d.status ?? "–" : retired(d) ? `${place(v)} (${d.status.toLowerCase()})` : place(v)) },
    post && { name: `${MODELS[lane].name} off by`, get: miss, show: (v) =>
      (v === null ? "–" : v === 0 ? h("span", { class: "right" }, "exact") : String(v)) },
  ].filter(Boolean);
  return sortableTable(["Driver", "Team"], columns, race.drivers,
    (d) => [h("th", { scope: "row" }, driverTag(race, d.driver)), td(d.team)],
    post ? columns.length - 2 : race.lanes.indexOf(lane));
}

/** What the simulated races say about each driver. */
function chancesSection(race, lane) {
  if (!race.retirement_odds) return null;
  const of = (d) => d.predictions[lane];
  return h("section", null, h("h2", null, "Chances"),
    h("p", null, `From many simulated races by the ${MODELS[lane].name.toLowerCase()} model, in each of which any car can retire. `
      + "The likely finish covers the middle 80% of them."),
    sortableTable(["Driver", "Team"], [
      { name: "Win", get: (d) => of(d).win_chance, show: chance, high: true },
      { name: "Podium", get: (d) => of(d).podium_chance, show: chance, high: true },
      { name: "Average finish", get: (d) => of(d).projected_finish, show: (v) => v.toFixed(1) },
      { name: "Likely finish", get: (d) => of(d).finish_low, key: (d) => of(d).finish_low + of(d).finish_high / 100,
        show: (low, d) => `${place(low)} to ${place(of(d).finish_high)}` },
      { name: "Retires", get: (d) => d.retire_odds, show: chance, high: true },
    ], race.drivers, (d) => [h("th", { scope: "row" }, driverTag(race, d.driver)), td(d.team)], 2),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      "The odds of retiring come from how often cars, and those of each team, have retired lately, and from the starting place. "
      + `Win chances come from who won earlier races from ${race.mode === "prequali" ? "similar form" : "a similar grid, qualifying gap and form"}, so the likeliest winner isn't always the driver predicted first.`));
}

function record(race, lane, compare) {
  const { summary, rounds } = race.backtest;
  const section = h("section", null, h("h2", null, `Track record in ${race.season}`));
  if (!summary) {
    section.append(h("p", null, "There aren't enough completed races yet to score the models."));
    return section;
  }
  const calls = h("p", { class: "readout" }, "Point at or tap a round to read who was picked.");
  const early = rounds.filter((r) => Math.min(r.gain_train_rounds, r.direct_train_rounds) < 2);
  const name = MODELS[lane].name;
  const shown = compare ?? [{ key: lane, name }];
  const series = [...shown.map((m, i) => ({ name: `${m.name} model`, get: (r) => r[`${m.key}_mae`], cls: SHADES[i] })),
    { name: "Grid order", get: (r) => r.grid_mae, cls: "base" }];
  const readout = h("p", { class: "readout" }, "Point at or tap a race to read its numbers.");
  return build(section, null, [
    h("p", null, `Scored over ${plural(rounds.length, "race")}, each predicted using only the races before it${withPrevious(race) ? `, those of ${race.season - 1} included` : ""}.`
      + `${earlyRounds(race, rounds, "races")} Grid order is the bar to beat.`),
    scoreTable(summary, MODELS, lane, [
      ["Average miss", (m) => m.mae, (v) => `${v.toFixed(2)} places`, Math.min],
      ["Winner right", (m) => m.winner_hit_rate, percent, Math.max],
      ["Podium drivers right", (m) => m.podium_hit_rate, percent, Math.max],
      ["Podium points", (m) => m.podium_points ?? null, String, Math.max],
      ["Order match", (m) => m.rank_correlation ?? null, (v) => v.toFixed(2), Math.max],
    ]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      "Podium points are explained below. "
      + "Order match: 1 means the whole order was right, 0 means no better than chance."),
    early.length > 0 && h("p", { class: "quiet" },
      `Round ${early.map((r) => r.round).join(", ")} had only one race to learn from, so the models could do no more than repeat the grid.`),
    h("h3", { style: { marginTop: "2rem" } }, "Predicted and actual winner, race by race"),
    h("p", { class: "quiet" }, "A green outline marks a right call."),
    calls,
    firstChart({ rounds, models: shown, actual: "Winner", readout: calls,
      entry: (code) => race.drivers.find((d) => d.driver === code),
      label: `Actual winner of each race against the pick of ${compare ? "every model" : `the ${name} model`}. The race by race table has the same names.`,
      describe: (r) => `Round ${r.round}, ${r.event}: ${r.actual_top1} won. ${shown.map((m) => `${m.name} model picked ${r[`${m.key}_top1`]}`).join(", ")}.` }),
    h("h3", { style: { marginTop: "2rem" } }, "Average miss by race, in places"),
    lineKey(series), readout,
    lineChart({ rounds, series, readout,
      label: `Average miss by race: ${compare ? "every" : name} model against grid order. The race by race table has the same numbers.`,
      describe: (r) => `Round ${r.round}, ${r.event}: ${shown.map((m) => `${m.name.toLowerCase()} model off by ${r[`${m.key}_mae`].toFixed(2)}`).join(", ")}, grid order by ${r.grid_mae.toFixed(2)}.` }),
    h("details", null, h("summary", null, `${name} model, race by race`),
      table([th("Round", true), th("Race"), th("Average miss", true), th("Grid order miss", true),
        th("Predicted winner"), th("Actual winner"), th("Podium drivers right", true), th("Podium points", true)],
      rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
        td(r[`${lane}_mae`].toFixed(2), true), td(r.grid_mae.toFixed(2), true),
        td([driverTag(race, r[`${lane}_top1`]), r[`${lane}_top1`] === r.actual_top1 && h("span", { class: "right" }, " ✓")]),
        td(driverTag(race, r.actual_top1)),
        td(`${r[`${lane}_podium`]} of 3`, true), td(r[`${lane}_points`], true)))))]);
}

/** The podium points of every race the track record covers. */
function podiumSection(race, lane, compare) {
  const { rounds } = race.backtest;
  if (!rounds.length) return null;
  const name = MODELS[lane].name;
  const shown = compare ?? [{ key: lane, name }];
  const scored = total(rounds, (r) => r[`${lane}_points`]);
  return h("section", null, h("h2", null, "Podium points"),
    h("p", null, `A driver predicted in the right podium place earns ${POINTS.exact} points, one on the podium in another place ${POINTS.misplaced}. `
      + `The ${name.toLowerCase()} model scored ${scored} of a possible ${MOST_PODIUM * rounds.length} over ${plural(rounds.length, "race")}, `
      + `${(scored / rounds.length).toFixed(1)} a race. `, rulesLink(), "."),
    pointsChart({ rounds, bars: podiumBars(lane, compare), most: MOST_PODIUM,
      readout: h("p", { class: "readout" }, "Point at or tap a race to read its points."),
      label: `Podium points by race: ${compare ? "every" : name} model, out of ${MOST_PODIUM}. The race by race table above has the same numbers.`,
      describe: (r) => `Round ${r.round}, ${r.event}: ${shown.map((m) => `${m.name.toLowerCase()} model ${r[`${m.key}_points`]} points, ${r[`${m.key}_podium`]} of 3 podium drivers right`).join("; ")}.` }));
}

start(async () => {
  const files = await openIndex("race");
  const file = files.choose();
  if (!file) return tooEarly(files, "Race");
  const race = await files.load(files.trained(file));
  files.picker(undefined, file);
  const render = () => {
    const { lane } = state;
    const readout = h("p", { class: "readout" }, "Point at or tap a driver to follow them.");
    show(`${race.event} ${race.season}: F1 race prediction`,
      asphalt(h("h1", null, race.event),
      h("p", null, `${race.season} season, round ${race.round}. `, EXPLAIN[race.grid_pending ? "pending" : race.mode]),
      files.isLast(undefined, file) && h("p", { class: "notice" },
        "There's no upcoming race to predict. The next prediction appears once the first practice of a new season has begun."),
      race.training.train_rounds < 2 && h("p", { class: "notice" },
        "The models had only one race of this season to learn from, so they could do little more than repeat the starting order."),
      openerNotice(race),
      modelSwitch(MODELS, race.lanes, state),
      files.seasonSwitch(file, race),
      files.oddsSwitch(file, race),
      h("div", { class: "lead scored" }, h("div", null, readout, chart(race, lane, compared(MODELS, race.lanes, state), readout)),
        h("aside", null, podiumPicks(race, lane)))),
      h("section", null, h("h2", null, race.mode === "post" ? "Predictions against the result" : "Full prediction"),
        raceTable(race, lane)),
      chancesSection(race, lane),
      record(race, lane, compared(MODELS, race.lanes, state)),
      podiumSection(race, lane, compared(MODELS, race.lanes, state)),
      importance(Object.fromEntries(Object.entries(race.importance).map(([m, list]) => [`${MODELS[m].name} model`, list])),
        "How many places worse the predictions get when one piece of information is scrambled. "
        + "The blended model uses both lists."),
      footer(files.index, trainedOn(race.training, "race")));
  };
  const state = modelState(files.query, MODELS, race, render);
  render();
});
