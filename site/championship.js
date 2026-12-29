// The championship page: the projected final standings, and how early past champions were called.
import { asphalt, byPosition, callChart, color, compared, footer, h, build, importance, linkSwitch, modelState, modelSwitch,
  MOST_PODIUM, nameTag, openIndex, percent, place, plural, podiumBars, podiumPoints, POINTS, pointsChart, rulesLink, scoreTable, show,
  sortableTable, start, table, td, th, tooEarly, topThree, total } from "./common.js";

const MODELS = {
  blend: { name: "Blended", about: "Averages the totals projected by the other two models." },
  remaining: { name: "Remaining", about: "Predicts the points still to come and adds them to today's total." },
  direct: { name: "Direct", about: "Predicts the final total outright." },
  baseline: { name: "Current pace", about: "Assumes everyone keeps scoring at their average so far." },
};
const KINDS = { drivers: "Drivers", constructors: "Constructors" };

const number = (v) => (v === null ? "–" : v.toFixed(Number.isInteger(v) ? 0 : 1));
const whole = (v) => (v === null ? "–" : String(Math.round(v)));

/** The last race is run: nothing is left to project. An earlier round of a
    finished season still shows its projection, next to how it turned out. */
const settled = (data) => data.mode === "post" && data.round === data.rounds_total;

/** Points scored are solid, points still to come are faded. */
function standings(data, lane, compare) {
  const post = settled(data);
  const order = post ? [...data.entrants].sort((a, b) => a.standing - b.standing) : byPosition(data.entrants, lane);
  const total = (d) => (post ? d.final_points : d.predictions[lane].points);
  const shown = !post && compare;
  const top = Math.max(...order.flatMap((d) => (shown ? shown.map((m) => d.predictions[m.key].points) : [total(d)])), 1);
  const width = (points) => `${((shown ? 60 : 78) * Math.max(0, points)) / top}%`;
  const bar = (d, points) => h("span", { class: "stack", style: { width: width(points) } },
    h("i", { style: { width: `${points > 0 ? (100 * d.points) / points : 100}%`, background: color(d) } }),
    !post && h("i", { class: "faded", style: { flex: 1, background: color(d) } }));
  return h("div", null,
    !post && h("p", { class: "key" }, h("span", { class: "ink" }, "Scored so far"), h("span", { class: "faded" }, "Still to come")),
    h("dl", { class: "bars standings" }, order.flatMap((d) => [
      h("dt", null, nameTag(d.name, d)),
      shown
        ? h("dd", { class: "each" }, shown.map((m) => h("span", null, bar(d, d.predictions[m.key].points),
          `${whole(d.predictions[m.key].points)} ${m.name}`)))
        : h("dd", null, bar(d, total(d)), post ? number(total(d)) : whole(total(d)))])));
}

function titlePicks(data, lane, entry) {
  const known = data.mode === "post"
    && [...data.entrants].sort((a, b) => b.final_points - a.final_points).slice(0, 3).map((d) => d.name);
  return topThree({
    title: "Final top three", heads: ["Champion", "2nd", "3rd"], actual: known || null, tag: (name) => nameTag(name, entry(name)),
    score: podiumPoints,
    picks: data.lanes.map((m) => ({ name: MODELS[m].name, chosen: m === lane,
      codes: byPosition(data.entrants, m).slice(0, 3).map((d) => d.name) })),
    note: { title: "In the top three, wrong place", key: "✓ right place, ~ in the top three in another place" },
  });
}

function pointsTable(data, lane) {
  const post = settled(data);
  const known = data.mode === "post" && !post;
  const drivers = data.championship === "drivers";
  const columns = [
    { name: "Place", get: (d) => d.standing, show: place },
    { name: post ? "Final points" : "Points so far", get: (d) => d.points, show: number, high: true },
    { name: "Points per race", get: (d) => d.points_per_round, show: (v) => v.toFixed(1), high: true },
    ...(post ? [] : data.lanes.map((m) => ({ name: MODELS[m].name, get: (d) => d.predictions[m].points, show: whole, high: true }))),
    ...(known ? [{ name: "Final points", get: (d) => d.final_points, show: number, high: true },
      { name: `${MODELS[lane].name} off by`, get: (d) => Math.abs(d.predictions[lane].points - d.final_points), show: whole }] : []),
  ];
  const first = post ? 0 : 3 + data.lanes.indexOf(lane);
  return sortableTable(drivers ? ["Driver", "Team"] : ["Team"], columns, data.entrants,
    (d) => [h("th", { scope: "row" }, nameTag(d.name, d)), drivers && td(d.team)].filter(Boolean), first, post);
}

function record(data, lane, state, entry) {
  const { summary, seasons, rounds } = data.backtest;
  const section = h("section", null, h("h2", null, "Track record in past seasons"));
  if (!summary) {
    section.append(h("p", null, "There aren't enough complete seasons yet to score the models."));
    return section;
  }
  const scores = Object.fromEntries(Object.entries(summary).map(([m, values]) =>
    [m, { ...values, points: total(rounds, (r) => r[`${m}_points`]) / rounds.length }]));
  const name = MODELS[lane].name;
  const readout = h("p", { class: "readout" }, "Point at or tap a dot to read who was called.");
  return build(section, null, [
    h("p", null, `Each of ${plural(seasons.length, "past season")} was replayed: after every race from round ${Math.min(...rounds.map((r) => r.round))} on, `
      + "the models projected the final table having learned only from earlier seasons. "
      + "Current pace is the bar to beat."),
    settled(data) && modelSwitch(MODELS, data.lanes, state, false),
    scoreTable(scores, MODELS, lane, [
      ["Average miss", (m) => m.mae, (v) => `${v.toFixed(1)} points`, Math.min],
      ["Champion right", (m) => m.champion_hit_rate, percent, Math.max],
      ["Top three right", (m) => m.podium_hit_rate, percent, Math.max],
      ["Top three points", (m) => m.points, (v) => v.toFixed(1), Math.max],
      ["Order match", (m) => m.rank_correlation, (v) => v.toFixed(2), Math.max],
    ]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      "Top three points: the average of a projection, explained below. Order match: 1 means the whole order was right, 0 means no better than chance."),
    h("h3", { style: { marginTop: "2rem" } }, `When the ${lane === "baseline" ? "current pace" : `${name.toLowerCase()} model`} had the champion right`),
    callChart({ readout,
      label: `Champion calls after each round of ${plural(seasons.length, "season")}. The table below sums them up.`,
      rows: [...seasons].reverse().map((season) => ({ name: String(season.season),
        calls: rounds.filter((r) => r.season === season.season).map((r) => ({
          round: r.round, right: r[`${lane}_champion`] === 1,
          text: `${r.season}, after round ${r.round} (${r.event}): called ${r[`${lane}_top1`]}, `
            + `${r[`${lane}_champion`] === 1 ? "who took the title" : `but ${r.actual_top1} took the title`}.` })) })) }),
    table([th("Season"), th("Champion"), th("Calls right", true), th("First right after", true),
      th("Average miss", true), th("Current pace miss", true)],
    [...seasons].reverse().map((season) => {
      const m = season.lanes[lane];
      return h("tr", null, h("th", { scope: "row" }, season.season), td(nameTag(season.champion, season)),
        td(percent(m.champion_hit_rate), true),
        td(m.first_correct_round === null ? "never" : `round ${m.first_correct_round}`, true),
        td(m.mae.toFixed(1), true), td(season.lanes.baseline.mae.toFixed(1), true));
    }))]);
}

/** The podium rules on the final top three, averaged over each past season's
    projections. */
function topThreeSection(data, lane, compare) {
  const { rounds, seasons } = data.backtest;
  if (!rounds.length) return null;
  const mean = (list, key) => total(list, (r) => r[key]) / list.length;
  const rows = seasons.map(({ season }) => {
    const own = rounds.filter((r) => r.season === season);
    return { season, ...Object.fromEntries(data.lanes.flatMap((m) => [`${m}_points`, `${m}_podium`]).map((key) => [key, mean(own, key)])) };
  });
  const who = (m) => (m === "baseline" ? "current pace" : `the ${MODELS[m].name.toLowerCase()} model`);
  const shown = compare?.map((m) => m.key) ?? [lane];
  const kind = data.championship === "drivers" ? "driver" : "team";
  return h("section", null, h("h2", null, "Top three points"),
    h("p", null, `The podium rules, applied to the final standings: ${POINTS.exact} points for a ${kind} projected in the right place of the top three, `
      + `${POINTS.misplaced} for one that ends in another place of it. Over the past seasons ${who(lane)} averaged `
      + `${mean(rounds, `${lane}_points`).toFixed(1)} of ${MOST_PODIUM} points a projection. `, rulesLink(), "."),
    pointsChart({ rounds: rows, bars: podiumBars(lane, compare), most: MOST_PODIUM, tick: (r) => r.season, axis: "Season",
      readout: h("p", { class: "readout" }, "Point at or tap a season to read its points."),
      label: `Average top three points per projection in each past season, out of ${MOST_PODIUM}.`,
      describe: (r) => `${r.season}: ${shown.map((m) => `${who(m)} ${r[`${m}_points`].toFixed(1)} points`).join(", ")} a projection.` }));
}

start(async () => {
  const files = await openIndex("championship", "championship");
  const asked = files.query.get("championship");
  const kind = Object.hasOwn(KINDS, asked) ? asked : "drivers";
  const file = files.choose(kind);
  if (!file) return tooEarly(files, "Championship");
  const data = await files.load(file);
  files.picker(kind, file, "As of");
  const entry = (name) => data.entrants.find((d) => d.name === name);
  const post = settled(data);
  const left = data.rounds_total - data.round;
  const render = () => {
    const { lane } = state;
    show(`${data.season} F1 ${KINDS[kind].toLowerCase()}' championship projection`,
      asphalt(h("h1", null, `${data.season} ${KINDS[kind].toLowerCase()}’ championship`),
      linkSwitch("Championship", Object.entries(KINDS).map(([key, name]) => ({ name, here: key === kind,
        href: `?${new URLSearchParams({ championship: key,
          ...(files.query.has("race") ? { race: files.query.get("race") } : files.season),
          ...(files.query.has("model") && { model: files.query.get("model") }) })}` }))),
      h("p", null, post
        ? `The season is over and ${data.actual_champion} took the title. With no races left there is nothing to project, so these are the final standings.`
        : `Projected final standings after round ${data.round} of ${data.rounds_total} (${data.event}), with ${plural(left, "race")} to go.`
          + (data.mode === "post" ? ` The season has since finished and ${data.actual_champion} took the title, so you can compare.` : "")),
      !post && modelSwitch(MODELS, data.lanes, state),
      h("div", { class: post ? "solo" : "lead wide" }, standings(data, lane, compared(MODELS, data.lanes, state)),
        !post && h("aside", null, titlePicks(data, lane, entry)))),
      h("section", null, h("h2", null, post ? "Final standings" : "Standings and projections"), pointsTable(data, lane)),
      record(data, lane, state, entry),
      topThreeSection(data, lane, compared(MODELS, data.lanes, state)),
      importance(Object.fromEntries(Object.entries(data.importance).map(([m, list]) => [`${MODELS[m].name} model`, list])),
        "How many points worse the projections get when one piece of information is scrambled. "
        + "The blended model uses both lists.", 1),
      footer(files.index, `Trained on ${plural(data.training.train_seasons, "earlier season")}.`));
  };
  const state = modelState(files.query, MODELS, data, render);
  render();
});
