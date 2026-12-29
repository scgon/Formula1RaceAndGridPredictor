// The points page: what each right prediction earns, and what the models have scored this season.
import { asphalt, byPosition, driverTag, footer, h, MOST_PODIUM, openIndex, percent, plural, podiumPoints, POINTS, pointsChart,
  show, start, table, td, th, topThree, total } from "./common.js";

const RACE_MODELS = { blend: "Blended", gain: "Gain", direct: "Direct" };

const RULES = [
  ["Podium driver in the right place", POINTS.exact, "Predicted 1st, 2nd or 3rd and finished there", "./", "Race"],
  ["Podium driver in the wrong place", POINTS.misplaced, "On the podium, but in another place", "./", "Race"],
  ["Pole position", POINTS.call, "The fastest driver in qualifying", "qualifying.html", "Qualifying"],
  ["Sprint winner", POINTS.call, "Sprint weekends only", "milestones.html?milestone=sprint_win", "Milestones"],
  ["Fastest lap", POINTS.call, "The fastest lap of the race", "milestones.html?milestone=fastest_lap", "Milestones"],
  ["First retirement", POINTS.call, "The first driver out, or any of them if several stop on the same lap",
    "milestones.html?milestone=first_dnf", "Milestones"],
];

/** Everything that earns points in a weekend. `get` gives a round's points,
    or null when there was nothing to predict. */
const call = (hit) => (hit === null || hit === undefined ? null : hit === 1 ? POINTS.call : 0);
const SOURCES = [
  { key: "race", name: "Podium", cls: "", most: MOST_PODIUM, get: (r) => r.blend_points },
  { key: "grid", name: "Pole position", cls: "alt", most: POINTS.call, get: (r) => call(r.blend_pole) },
  { key: "sprint_win", name: "Sprint winner", cls: "alt2", most: POINTS.call, get: (r) => call(r.hit) },
  { key: "fastest_lap", name: "Fastest lap", cls: "alt4", most: POINTS.call, get: (r) => call(r.hit) },
  { key: "first_dnf", name: "First retirement", cls: "alt3", most: POINTS.call, get: (r) => call(r.hit) },
];

/** One entry per round, {round, event, race, grid, ...} with the points of
    each source that had something to predict. */
function byRound(sources) {
  const rounds = new Map();
  for (const { key, get, data } of sources)
    for (const r of data.backtest.rounds) {
      const points = get(r);
      if (points === null) continue;
      rounds.set(r.round, { round: r.round, event: r.event, ...rounds.get(r.round), [key]: points });
    }
  return [...rounds.values()].sort((a, b) => a.round - b.round);
}

function season(year, sources) {
  const rounds = byRound(sources);
  const section = h("section", null, h("h2", null, `Points in ${year}`));
  if (!rounds.length) {
    section.append(h("p", null, "There aren't enough completed rounds yet to score the models."));
    return section;
  }
  const rows = sources.map(({ key, name, most }) => {
    const scored = rounds.filter((r) => key in r);
    return { name, points: total(scored, (r) => r[key]), possible: most * scored.length };
  }).filter(({ possible }) => possible);
  const all = { points: total(rows, (r) => r.points), possible: total(rows, (r) => r.possible) };
  const sum = (r) => total(sources, ({ key }) => r[key] ?? 0);
  // the season's first rounds had too few races before them to learn from alone
  const early = sources.some(({ data }) => data.backtest.rounds.some((r) => r.with_previous));
  const cells = ({ points, possible }) => [td(points, true), td(possible, true), td(percent(points / possible), true)];
  section.append(
    h("p", null, `Over ${plural(rounds.length, "round")} the models scored ${all.points} of a possible ${all.possible} points, `
      + `${(all.points / rounds.length).toFixed(1)} a weekend. Every prediction was made knowing only what came before it`
      + `${early ? `, and the first rounds also learned from ${year - 1}, since this season had too few races before them` : ""}. `
      + "The podium and pole are the blended model's."),
    pointsChart({ rounds, most: Math.max(...rounds.map(sum), MOST_PODIUM),
      bars: [sources.map(({ key, name, cls }) => ({ name, cls, get: (r) => r[key] ?? 0 }))],
      readout: h("p", { class: "readout" }, "Point at or tap a round to read its points."),
      label: "Points by round, split by what was predicted. The table below has the season's totals.",
      describe: (r) => `Round ${r.round}, ${r.event}: ${sum(r)} points. `
        + `${sources.filter(({ key }) => key in r).map(({ key, name }) => `${name} ${r[key]}`).join(", ")}.` }),
    h("h3", { style: { marginTop: "1.5rem" } }, "Season totals"),
    table([th("Prediction"), th("Points", true), th("Most possible", true), th("Share", true)],
      [...rows.map((row) => h("tr", null, h("th", { scope: "row" }, row.name), cells(row))),
        h("tr", { class: "total" }, h("th", { scope: "row" }, "Total"), cells(all))]),
    h("details", null, h("summary", null, "Round by round"),
      table([th("Round", true), th("Race"), sources.map(({ name }) => th(name, true)), th("Total", true)].flat(),
        rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
          sources.map(({ key }) => td(r[key] ?? "–", true)), td(sum(r), true))))));
  return section;
}

/** The podium rules worked out on a real race. */
function example(race) {
  if (!race?.actual_podium) return null;
  const picks = Object.keys(RACE_MODELS).filter((m) => race.lanes.includes(m)).map((m) => ({ name: RACE_MODELS[m], chosen: m === "blend",
    codes: byPosition(race.drivers, m).slice(0, 3).map((d) => d.driver) }));
  return h("section", null, topThree({
    title: `An example: ${race.event} ${race.season}`, heads: ["1st", "2nd", "3rd"], actual: race.actual_podium, picks,
    tag: (code) => driverTag(race, code), score: podiumPoints,
    note: { title: "On the podium, wrong place",
      key: `✓ right place, ${POINTS.exact} points. ~ on the podium in another place, ${POINTS.misplaced} points.` } }));
}

start(async () => {
  const extras = await openIndex("extras", "milestone");
  const [race, grid] = await Promise.all([openIndex("race"), openIndex("grid")]);
  // the latest completed one of each: its track record covers the season so far
  const file = { race: race.index.latest, grid: grid.index.latest };
  const loaded = await Promise.all(SOURCES.map(async (source) => {
    const files = { race, grid }[source.key] ?? extras;
    const name = source.key in file ? file[source.key] : extras.index.latest?.[source.key];
    return name && { ...source, data: await files.load(name) };
  }));
  const sources = loaded.filter(Boolean);
  extras.picker(null, null);
  show("F1 prediction points",
    asphalt(h("h1", null, "Points"),
      h("p", null, "Every prediction is scored by the same rules, so the models can be compared across a race weekend."),
      table([th("Right prediction"), th("Points", true), th("What counts"), th("Page")],
        RULES.map(([name, points, about, href, page]) => h("tr", null, h("th", { scope: "row" }, name), td(points, true),
          td(about), td(h("a", { href }, page))))),
      h("p", { style: { marginTop: "1rem" } }, `A race's podium is worth up to ${MOST_PODIUM} points. A full weekend is worth up to `
        + `${MOST_PODIUM + 3 * POINTS.call}, or ${MOST_PODIUM + 4 * POINTS.call} with a sprint.`)),
    season(race.index.season, sources),
    example(sources.find(({ key }) => key === "race")?.data),
    h("section", null, h("h2", null, "Where else points appear"),
      h("p", null, "The ", h("a", { href: "championship.html" }, "championship page"),
        " uses the two podium rules on the projected final top three. The ", h("a", { href: "custom.html" }, "custom race page"),
        " uses them when you keep the real grid."),
      h("p", null, "The other milestones earn nothing: the race winner is already part of the podium. The ",
        h("a", { href: "fantasy.html" }, "fantasy page"), " counts fantasy points, which follow the game's own scoring.")),
    footer(race.index, ""));
});
