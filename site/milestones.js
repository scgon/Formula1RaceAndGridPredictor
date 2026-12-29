// The milestones page: all eight calls at a glance, or one of them in full.
import { asphalt, callChart, callPointsChart, color, driverTag, earlyRounds, footer, h, build, importance, linkSwitch, openIndex, percent, plural,
  POINTS, pointsChart, rulesLink, show, start, table, td, th, total } from "./common.js";

// `points` is the colour class of a milestone the points rules cover
const MILESTONES = {
  pole: { name: "Pole position", rule: "the best average qualifier this season", points: "alt" },
  winner: { name: "Race winner", rule: "the driver starting from pole" },
  podium: { name: "Podium finish", rule: "the driver starting from pole" },
  fastest_lap: { name: "Fastest lap", rule: "the driver with the most fastest laps this season", points: "alt4" },
  first_dnf: { name: "First retirement", rule: "the driver with the most retirements this season", points: "alt3" },
  sprint_pole: { name: "Sprint pole", rule: "the best sprint qualifier so far" },
  sprint_win: { name: "Sprint winner", rule: "the driver starting the sprint from pole", points: "alt2" },
  champion: { name: "Champion", rule: "the championship leader" },
};

const EXPLAIN = {
  post: "This one has been decided. The model learned only from what came before it, so this is a fair test.",
  pre: "Qualifying is done, so the model knows the grid.",
  prequali: "Qualifying hasn't happened yet. The model uses season form and any practice data available.",
};

const chance = (p) => (p > 0 && p < 0.001 ? "<0.1%" : `${(100 * p).toFixed(p < 0.0995 ? 1 : 0)}%`);
const link = (key, { query, season }) => `?${new URLSearchParams({ milestone: key,
  ...(query.has("race") ? { race: query.get("race") } : season) })}`;
const callPoints = (r) => (r?.hit === 1 ? POINTS.call : 0);
const right = (data) => data.actual?.includes(data.pick);

function outcome(data) {
  if (data.actual) return data.actual.map((code, i) => [i > 0 && ", ", driverTag(data, code)]).flat();
  if (data.mode !== "post") return "to come";
  return data.milestone === "first_dnf" ? "nobody retired" : "not decided yet";
}

/** Every milestone's latest or next call in one table. */
async function overview(files) {
  files.picker(null, null);
  const listed = Object.keys(MILESTONES).map((key) => files.choose(key)).filter(Boolean);
  const all = await Promise.all(listed.map(files.load));
  show("F1 milestone predictions",
    asphalt(h("h1", null, "Milestones"),
    h("p", null, "Eight small models, each answering one question about a race weekend. Choose one to see every driver's chances and how often it is right.")),
    h("section", { class: "near" }, table(
      [th("Milestone"), th("Race"), th("Pick"), th("Chance", true), th("Result"), th("Right so far", true), th("Simple rule", true), th("Points", true)],
      all.map((data) => {
        const { summary } = data.backtest;
        return h("tr", null,
          h("th", { scope: "row" }, h("a", { href: link(data.milestone, files) }, MILESTONES[data.milestone].name)),
          td(data.event.replace(/ Grand Prix$/, "")),
          td([driverTag(data, data.pick), right(data) && h("span", { class: "right" }, " ✓")]),
          td(chance(data.drivers[0].probability), true), td(outcome(data)),
          td(summary?.rounds_scored ? percent(summary.hit_rate) : "–", true),
          td(summary?.rounds_scored ? percent(summary.baseline_hit_rate) : "–", true),
          td(MILESTONES[data.milestone].points && summary?.rounds_scored ? total(data.backtest.rounds, callPoints) : "–", true));
      })),
    h("p", { class: "quiet", style: { marginTop: ".75rem" } },
      "Right so far: how often the model's pick came true this season, each time knowing only the earlier rounds. "
      + "Simple rule: how often an obvious guess, such as the driver on pole, would have been right. "
      + "Points: only the pole, fastest lap, first retirement and sprint winner earn them.")),
    pointsByRound(all),
    footer(files.index, ""));
}

/** The points of the scored milestones, stacked for each round. */
function pointsByRound(all) {
  const scored = all.filter((data) => MILESTONES[data.milestone].points && data.backtest.rounds.length);
  if (!scored.length) return null;
  const rounds = new Map();
  for (const { milestone, backtest } of scored)
    for (const r of backtest.rounds) rounds.set(r.round, { round: r.round, event: r.event, ...rounds.get(r.round), [milestone]: r });
  const list = [...rounds.values()].sort((a, b) => a.round - b.round);
  const parts = scored.map(({ milestone }) => ({ key: milestone, name: MILESTONES[milestone].name, cls: MILESTONES[milestone].points,
    get: (r) => callPoints(r[milestone]) }));
  const sum = (r) => total(parts, ({ get }) => get(r));
  return h("section", null, h("h2", null, "Milestone points"),
    h("p", null, `Each of these calls earns ${POINTS.call} points when it is right. Together they scored ${total(list, sum)} points over ${plural(list.length, "round")}. `,
      rulesLink(), "."),
    pointsChart({ rounds: list, bars: [parts], most: POINTS.call * parts.length,
      readout: h("p", { class: "readout" }, "Point at or tap a round to read its points."),
      label: "Milestone points by round. Each milestone's own page lists its calls round by round.",
      describe: (r) => `Round ${r.round}, ${r.event}: ${sum(r)} points. ${parts.filter(({ key }) => r[key] && r[key].hit !== null)
        .map(({ name, get }) => `${name} ${get(r)}`).join(", ")}.` }));
}

/** One milestone's points added up over the season, next to the simple rule's. */
function pointsSection(data) {
  const { rounds, summary } = data.backtest;
  if (!summary?.rounds_scored) return null;
  const { name, points } = MILESTONES[data.milestone];
  if (!points) return h("section", null, h("h2", null, "Points"),
    h("p", null, "The points rules don't cover this milestone. ", rulesLink(), "."));
  return h("section", null, h("h2", null, "Points"),
    h("p", null, `A right call earns ${POINTS.call} points. The model scored ${total(rounds, callPoints)} of a possible `
      + `${POINTS.call * summary.rounds_scored}, and the simple rule ${total(rounds, (r) => callPoints({ hit: r.base }))}. `, rulesLink(), "."),
    h("h3", { style: { marginTop: "1.5rem" } }, "Points added up over the season"),
    callPointsChart({ rounds, readout: h("p", { class: "readout" }, "Point at or tap a round to read the totals."),
      series: [{ name: "Model", cls: "", hit: (r) => r.hit === 1 }, { name: "Simple rule", cls: "base", hit: (r) => r.base === 1 }],
      label: `Running points for ${name.toLowerCase()}: the model against the simple rule. The round by round table above has the points of each call.` }));
}

function chances(data) {
  const top = Math.max(...data.drivers.map((d) => d.probability), 1e-9);
  const bars = (list) => h("dl", { class: "bars" }, list.flatMap((d) => [
    h("dt", null, driverTag(data, d.driver)),
    h("dd", null, h("i", { style: { width: `${(75 * d.probability) / top}%`, background: color(d) } }), chance(d.probability),
      data.actual?.includes(d.driver) && h("span", { class: "right" }, "✓ came true"))]));
  return h("div", null, bars(data.drivers.slice(0, 10)),
    data.drivers.length > 10 && h("details", null, h("summary", null, `${data.drivers.length - 10} more drivers`), bars(data.drivers.slice(10))),
    h("p", { class: "quiet", style: { marginTop: "1rem" } }, "Each driver is scored on their own, so the chances don't add up to 100%."));
}

function verdict(data) {
  const { rule, points } = MILESTONES[data.milestone];
  const earned = (code) => points && data.actual && td(callPoints({ hit: Number(data.actual.includes(code)) }), true);
  return h("div", null, h("h2", null, "The call"),
    table([th(""), th("Driver"), points && data.actual && th("Points", true)], [
      h("tr", null, h("th", { scope: "row" }, "Model"), td([driverTag(data, data.pick), right(data) && h("span", { class: "right" }, " ✓")]), earned(data.pick)),
      h("tr", null, h("th", { scope: "row" }, "Simple rule"), td(data.baseline_pick ? [driverTag(data, data.baseline_pick),
        data.actual?.includes(data.baseline_pick) && h("span", { class: "right" }, " ✓")] : "–"), earned(data.baseline_pick)),
      h("tr", null, h("th", { scope: "row" }, "Result"), td(outcome(data)), points && data.actual && td(""))]),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } }, `The simple rule picks ${rule}.`));
}

function record(data) {
  const { summary, rounds } = data.backtest;
  const section = h("section", null, h("h2", null, `Track record in ${data.season}`));
  if (!rounds.length) {
    section.append(h("p", null, "There aren't enough completed rounds yet to score this model."));
    return section;
  }
  const { points } = MILESTONES[data.milestone];
  const scored = summary.rounds_scored;
  const count = (rate) => `${Math.round(rate * scored)} of ${scored}`;
  const readout = h("p", { class: "readout" }, "Point at or tap a dot to read the call.");
  const early = earlyRounds(data, rounds, "rounds").trim();
  const given = rounds.filter((r) => r.hit !== null && r.pick_proba !== null).map((r) => r.pick_proba);
  const average = given.reduce((sum, p) => sum + p, 0) / given.length;
  const calls = (field, name) => rounds.map((r) => ({ round: r.round, right: r[field] === null ? null : r[field] === 1,
    text: `Round ${r.round}, ${r.event}: ${name} picked ${r[field === "hit" ? "top1" : "baseline"] ?? "nobody"}`
      + `${r.actual ? `, result ${r.actual.replaceAll(" / ", ", ")}` : ""}.` }));
  return build(section, null, [
    scored
      ? h("p", null, `The model picked right in ${count(summary.hit_rate)} rounds, and the simple rule in ${count(summary.baseline_hit_rate)}. `
        + `${data.milestone === "podium" ? "One of its three favourites was on the podium" : "The right driver was among its three favourites"} in ${count(summary.top3_hit_rate)}.`)
      : h("p", null, "None of this season's calls can be scored until the title is decided."),
    early && h("p", { class: "quiet" }, early),
    // one title makes one outcome, and a few rounds prove nothing
    data.milestone !== "champion" && given.length >= 6 && Math.abs(average - summary.hit_rate) >= 0.1 && h("p", null,
      `It gave its picks a ${percent(average)} chance on average but was right ${percent(summary.hit_rate)} of the time, so read its chances as `
      + `${average > summary.hit_rate ? "too confident" : "too cautious"}.`),
    scored > 0 && scored < 6 && h("p", { class: "quiet" }, "That is too few rounds to judge the model by."),
    callChart({ readout, label: "Right and wrong calls by round. The round by round table has the same information.",
      rows: [{ name: "Model", calls: calls("hit", "the model") }, { name: "Simple rule", calls: calls("base", "the simple rule") }] }),
    h("details", null, h("summary", null, "Round by round"),
      table([th("Round", true), th("Race"), th("Model"), th("Chance given", true), th("Simple rule"), th("Result"), points && th("Points", true)],
        rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
          td([r.top1 ? driverTag(data, r.top1) : "–", r.hit === 1 && h("span", { class: "right" }, " ✓")]),
          td(r.pick_proba === null ? "–" : chance(r.pick_proba), true),
          td([r.baseline ? driverTag(data, r.baseline) : "–", r.base === 1 && h("span", { class: "right" }, " ✓")]),
          td(r.actual ? r.actual.split(" / ").map((code, i) => [i > 0 && ", ", driverTag(data, code)]).flat() : "–"),
          points && td(r.hit === null ? "–" : callPoints(r), true)))))]);
}

async function detail(files, key) {
  const file = files.choose(key);
  const title = h("h1", null, MILESTONES[key].name);
  const others = linkSwitch("Milestone", [{ name: "All", href: `milestones.html${files.season.season ? `?${new URLSearchParams(files.season)}` : ""}` },
    ...Object.entries(MILESTONES).map(([k, { name }]) => ({ name, here: k === key, href: link(k, files) }))]);
  if (!file) {
    show(`${MILESTONES[key].name}: F1 milestone prediction`, asphalt(title, others,
      h("p", { class: "message" }, "There is no prediction for this milestone yet.")), footer(files.index, ""));
    return;
  }
  const data = await files.load(file);
  files.picker(key, file);
  const champion = key === "champion";
  show(`${MILESTONES[key].name}, ${data.event} ${data.season}: F1 milestone prediction`,
    asphalt(title, others,
    h("p", null, champion
      ? `Who takes the ${data.season} title, as seen going into round ${data.round} (${data.event}).`
      : `${data.event}, ${data.season} season, round ${data.round}. `, !champion && EXPLAIN[data.mode]),
    files.isLast(key, file) && h("p", { class: "notice" },
      "There's no upcoming prediction for this milestone right now, so this is the latest one."),
    h("div", { class: "lead" }, h("div", null, h("h2", null, "Chances"), chances(data)), h("aside", null, verdict(data)))),
    record(data),
    pointsSection(data),
    data.importance.length > 0 && importance({ "": data.importance },
      "How much worse the chances fit what happened when one piece of information is scrambled (rise in log loss).", 3),
    footer(files.index, champion
      ? `Trained on ${plural(data.training.train_rounds, "race")} from earlier seasons.`
      : `Trained on ${plural(data.training.train_rounds, key.startsWith("sprint_") ? "sprint weekend" : "race")} from ${data.season}.`));
}

start(async () => {
  const files = await openIndex("extras", "milestone");
  const key = files.query.get("milestone");
  await (Object.hasOwn(MILESTONES, key ?? "") ? detail(files, key) : overview(files));
});
