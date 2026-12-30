// The leaderboard page: every model against the others and against simple rules of thumb, on the same rounds.
import { asphalt, footer, h, MOST_PODIUM, openIndex, percent, plural, POINTS, show, start, table, td, th, total } from "./common.js";

/** The predictors of each table. `key` is the field prefix in the backtest
    records; the rules of thumb come from data/baselines (scripts/baselines.py). */
const RACE = [
  { key: "blend", name: "Blended model", model: true },
  { key: "gain", name: "Gain model", model: true },
  { key: "direct", name: "Direct model", model: true },
  { key: "grid", name: "Starting grid", about: "Everyone finishes where they start." },
  { key: "last_race", name: "Last race's result", about: "Everyone finishes where they finished in the race before." },
  { key: "standings", name: "Championship order", about: "Everyone finishes in the order of the championship before the race." },
];

const QUALIFYING = [
  { key: "blend", name: "Blended model", model: true },
  { key: "anchor", name: "Change model", model: true },
  { key: "direct", name: "Direct model", model: true },
  { key: "last_quali", name: "Last qualifying", about: "Everyone qualifies where they did at the race before." },
  { key: "standings", name: "Championship order", about: "Everyone qualifies in the order of the championship." },
];

const MILESTONES = {
  pole: "Pole position", winner: "Race winner", podium: "Podium finish", fastest_lap: "Fastest lap",
  first_dnf: "First retirement", sprint_pole: "Sprint pole", sprint_win: "Sprint winner", champion: "Champion",
};

const mean = (rounds, get) => total(rounds, get) / rounds.length;

/** The rounds that every predictor of `entries` was scored on, the model's
    record and the rules' record of each round in one. */
function joined(models, rules, entries) {
  const byRound = new Map((rules ?? []).map((r) => [r.round, r]));
  return models.filter((r) => byRound.has(r.round)).map((r) => ({ ...r, ...byRound.get(r.round) }))
    .filter((r) => entries.every(({ key }) => typeof r[`${key}_mae`] === "number"));
}

/** One row per predictor, best average miss first. `columns` are
    [heading, value of a predictor over the rounds, shown as, Math.min or Math.max]. */
function board(rounds, entries, columns) {
  const rows = entries.map((entry) => ({ ...entry, values: columns.map(([, get]) => get(entry.key)) }))
    .sort((a, b) => a.values[0] - b.values[0]);
  const best = columns.map(([, , , pick], i) => pick(...rows.map((r) => r.values[i]).filter((v) => v !== null)));
  return table([th("Place", true), th("Predictor"), th("Kind"), columns.map(([name]) => th(name, true))].flat(),
    rows.map((row, place) => h("tr", null,
      td(place + 1, true),
      h("th", { scope: "row" }, row.name),
      td(row.model ? "Model" : h("span", { class: "quiet" }, "Rule of thumb")),
      row.values.map((v, i) => td(v === null ? "–"
        : v === best[i] ? h("strong", { class: "best" }, columns[i][2](v)) : columns[i][2](v), true)))));
}

/** The best model against the best rule of thumb, in a sentence or two. */
function verdict(rounds, entries, noun) {
  const miss = (key) => mean(rounds, (r) => r[`${key}_mae`]);
  const best = (list) => list.reduce((a, b) => (miss(b.key) < miss(a.key) ? b : a));
  const model = best(entries.filter((e) => e.model));
  const rule = best(entries.filter((e) => !e.model));
  const beat = rounds.filter((r) => r[`${model.key}_mae`] < r[`${rule.key}_mae`]).length;
  const gap = miss(rule.key) - miss(model.key);
  const name = model.name.toLowerCase();
  const lead = Math.abs(gap) < 0.005
    ? `The ${name} and the best rule of thumb, ${rule.name}, are level`
    : gap > 0
      ? `The ${name} beats the best rule of thumb, ${rule.name}, by ${gap.toFixed(2)} places a ${noun}`
      : `The best rule of thumb, ${rule.name}, beats the best model, the ${name}, by ${(-gap).toFixed(2)} places a ${noun}`;
  return h("p", null, `${lead}. Round by round, the ${name} was closer in ${beat} of ${plural(rounds.length, noun)}.`);
}

function raceSection(race, rules) {
  const section = h("section", null, h("h2", null, "Finishing order"));
  const rounds = joined(race?.backtest.rounds ?? [], rules?.race, RACE);
  if (!rounds.length) {
    section.append(h("p", null, "There aren't enough completed races yet to compare the models."));
    return section;
  }
  section.append(
    h("p", null, `Scored over ${plural(rounds.length, "race")}, rounds ${rounds[0].round} to ${rounds.at(-1).round}. `
      + "Ranked by the average miss, lowest first."),
    board(rounds, RACE, [
      ["Average miss", (k) => mean(rounds, (r) => r[`${k}_mae`]), (v) => `${v.toFixed(2)} places`, Math.min],
      ["Winner right", (k) => mean(rounds, (r) => r[`${k}_winner`]), percent, Math.max],
      ["Podium drivers right", (k) => total(rounds, (r) => r[`${k}_podium`]) / (3 * rounds.length), percent, Math.max],
      ["Podium points", (k) => total(rounds, (r) => r[`${k}_points`]), String, Math.max],
      ["Order match", (k) => mean(rounds, (r) => r[`${k}_corr`] ?? 0), (v) => v.toFixed(2), Math.max],
    ]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      `Purple marks the best in each column. Podium points are out of ${MOST_PODIUM * rounds.length}.`),
    verdict(rounds, RACE, "race"));
  return section;
}

function qualifyingSection(grid, rules) {
  const section = h("section", null, h("h2", null, "Qualifying order"));
  const rounds = joined(grid?.backtest.rounds ?? [], rules?.grid, QUALIFYING);
  if (!rounds.length) {
    section.append(h("p", null, "There aren't enough completed qualifying sessions yet to compare the models."));
    return section;
  }
  section.append(
    h("p", null, `Scored over ${plural(rounds.length, "qualifying session")}, rounds ${rounds[0].round} to ${rounds.at(-1).round}. `
      + "Ranked by the average miss, lowest first."),
    board(rounds, QUALIFYING, [
      ["Average miss", (k) => mean(rounds, (r) => r[`${k}_mae`]), (v) => `${v.toFixed(2)} places`, Math.min],
      ["Pole right", (k) => mean(rounds, (r) => r[`${k}_pole`]), percent, Math.max],
      ["Top three right", (k) => total(rounds, (r) => r[`${k}_podium`]) / (3 * rounds.length), percent, Math.max],
      ["Pole points", (k) => total(rounds, (r) => r[`${k}_points`]), String, Math.max],
      ["Order match", (k) => mean(rounds, (r) => r[`${k}_corr`] ?? 0), (v) => v.toFixed(2), Math.max],
    ]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      `Purple marks the best in each column. Pole points are out of ${POINTS.call * rounds.length}.`),
    verdict(rounds, QUALIFYING, "session"));
  return section;
}

function milestoneSection(calls) {
  const rows = calls.map((data) => {
    const rounds = data.backtest.rounds.filter((r) => r.hit !== null && r.base !== null);
    return rounds.length && { data, rounds, model: mean(rounds, (r) => r.hit), rule: mean(rounds, (r) => r.base) };
  }).filter(Boolean);
  if (!rows.length) return null;
  const mark = (v, other) => (v > other ? h("strong", { class: "best" }, percent(v)) : percent(v));
  return h("section", null, h("h2", null, "Milestones"),
    h("p", null, "Each milestone model picks one driver, and its rule of thumb picks one too. For the podium both pick three, "
      + "and the table shows the share of them that finished on it. Purple marks whichever was right more often."),
    table([th("Milestone"), th("Rounds", true), th("Model right", true), th("Rule right", true), th("Rule of thumb")],
      rows.map(({ data, rounds, model, rule }) => h("tr", null,
        h("th", { scope: "row" }, h("a", { href: `milestones.html?milestone=${data.milestone}` }, MILESTONES[data.milestone] ?? data.label)),
        td(rounds.length, true), td(mark(model, rule), true), td(mark(rule, model), true),
        td(h("span", { class: "quiet" }, data.baseline_rule))))));
}

const rules = (entries) => h("ul", null, entries.filter((e) => !e.model).map((e) => h("li", null, h("strong", null, e.name), `: ${e.about}`)));

function scoring() {
  return h("section", null, h("h2", null, "How the table is scored"),
    h("p", null, "Every prediction was made knowing only the rounds before it, and every predictor is scored on exactly the same rounds. "
      + "A round that one of them couldn't predict is left out for all of them."),
    h("p", null, h("strong", null, "Average miss"), " is the main measure. For each driver it counts the places between the predicted "
      + "and the actual position, then averages over the field and over the rounds. It scores the whole order, not only the front, "
      + "and lower is better."),
    h("p", null, h("strong", null, "Winner right"), " and ", h("strong", null, "pole right"), " are the share of rounds where the first pick was right. ",
      h("strong", null, "Podium drivers right"), " and ", h("strong", null, "top three right"),
      " are the share of the three places whose driver was among the three picked, in any order. ",
      h("strong", null, "Podium points"), " and ", h("strong", null, "pole points"), " follow the ",
      h("a", { href: "points.html" }, "points rules"), ". ",
      h("strong", null, "Order match"), " is 1 when the whole order is right and 0 when it is no better than chance."),
    h("h3", { style: { marginTop: "1.5rem" } }, "The rules of thumb for the race"), rules(RACE),
    h("h3", null, "The rules of thumb for qualifying"), rules(QUALIFYING),
    h("p", { class: "quiet" }, "The championship order counts every earlier round of the season, sprints included. "
      + "Drivers level on points keep their grid or last qualifying order. A driver with nothing earlier to go on goes to the back. "
      + "A season's first round has nothing before it, so the rules of thumb start at round 2."));
}

start(async () => {
  const [race, grid, extras, base] = await Promise.all([openIndex("race"), openIndex("grid"), openIndex("extras", "milestone"),
    openIndex("baselines")]);
  const latest = (files) => files.index.latest && files.load(files.index.latest);
  const named = Object.keys(MILESTONES).map((m) => extras.index.latest?.[m]).filter(Boolean);
  const [raceData, gridData, ruleData, calls] = await Promise.all([latest(race), latest(grid),
    base.index.file ? base.load(base.index.file) : null, Promise.all(named.map(extras.load))]);
  race.picker(null, null);
  const year = race.index.season;
  show(`F1 prediction leaderboard ${year}`,
    asphalt(h("h1", null, "Leaderboard"),
      h("p", null, `How every model did in ${year}, against each other and against rules of thumb that need no model at all. `
        + "A model is only worth having if it beats them."),
      raceData && h("p", { class: "quiet" }, `Up to ${raceData.event}, round ${raceData.round}.`)),
    raceSection(raceData, ruleData),
    qualifyingSection(gridData, ruleData),
    milestoneSection(calls),
    scoring(),
    footer(race.index, ""));
});
