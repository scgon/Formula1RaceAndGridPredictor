// The milestones page: all eight calls at a glance, or one of them in full.
import { asphalt, callChart, callPointsChart, color, driverTag, footer, h, build, importance, linkSwitch, openIndex, percent, plural,
  POINTS, pointsChart, rulesLink, show, start, table, td, th, total } from "./common.js";

// `points` is the colour class of a milestone the points rules cover
const MILESTONES = {
  pole: { name: "Pole position", rule: "the best average qualifier this season", points: "alt" },
  winner: { name: "Race winner", rule: "the driver starting from pole" },
  podium: { name: "Podium finish", rule: "the top three in qualifying" },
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
/** Drivers side by side, a tick on each who achieved the milestone. */
const tags = (data, codes, actual) => codes.map((code, i) => [i > 0 && ", ", driverTag(data, code),
  actual?.includes(code) && h("span", { class: "right" }, " ✓")]).flat();
const split = (codes) => codes?.split(" / ") ?? []; // the track record joins several drivers

function outcome(data) {
  if (data.actual) return tags(data, data.actual);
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
          td(tags(data, data.picks, data.actual)),
          td(data.picks.map((_, i) => chance(data.drivers[i].probability)).join(", "), true), td(outcome(data)),
          td(summary?.rounds_scored ? percent(summary.hit_rate) : "–", true),
          td(summary?.rounds_scored ? percent(summary.baseline_hit_rate) : "–", true),
          td(MILESTONES[data.milestone].points && summary?.rounds_scored ? total(data.backtest.rounds, callPoints) : "–", true));
      })),
    h("p", { class: "quiet", style: { marginTop: ".75rem" } },
      "Right so far: how often the model's pick came true this season, each time knowing only the earlier rounds. "
      + "The podium has three picks on both sides, so there it is the share of them that finished on it. "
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
    h("p", { class: "quiet", style: { marginTop: "1rem" } }, data.picks.length > 1
      ? "Three drivers finish on the podium, so the chances add up to 300%." : "One driver gets it, so the chances add up to 100%."));
}

function verdict(data) {
  const { rule, points } = MILESTONES[data.milestone];
  const earned = ([code]) => points && data.actual && td(callPoints({ hit: Number(data.actual.includes(code)) }), true);
  return h("div", null, h("h2", null, "The call"),
    table([th(""), th(data.picks.length > 1 ? "Drivers" : "Driver"), points && data.actual && th("Points", true)], [
      h("tr", null, h("th", { scope: "row" }, "Model"), td(tags(data, data.picks, data.actual)), earned(data.picks)),
      h("tr", null, h("th", { scope: "row" }, "Simple rule"), td(tags(data, data.baseline_picks, data.actual)), earned(data.baseline_picks)),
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
  const several = data.picks.length > 1; // the podium: hit and base are the share of three picks that was right
  const count = (rate, of = scored) => `${Math.round(rate * of)} of ${of}`;
  const readout = h("p", { class: "readout" }, "Point at or tap a dot to read the call.");
  const given = rounds.filter((r) => r.hit !== null && r.pick_proba !== null).map((r) => r.pick_proba);
  const average = given.reduce((sum, p) => sum + p, 0) / given.length;
  // the nth pick of each round: one row of dots per pick
  const calls = (field, name, nth) => rounds.map((r) => {
    const code = split(r[field])[nth];
    return { round: r.round, right: r.hit === null ? null : split(r.actual).includes(code),
      text: `Round ${r.round}, ${r.event}: ${name} ${code ?? "nobody"}${r.actual ? `, result ${split(r.actual).join(", ")}` : ""}.` };
  });
  const ordinals = ["1st", "2nd", "3rd"].slice(0, data.picks.length);
  return build(section, null, [
    scored
      ? h("p", null, several
        ? `The model got ${count(summary.hit_rate, data.picks.length * scored)} podium drivers right, and the simple rule `
          + `${count(summary.baseline_hit_rate, data.picks.length * scored)}. `
          + `At least one of the model's three was on the podium in ${count(summary.top3_hit_rate)} rounds.`
        : `The model picked right in ${count(summary.hit_rate)} rounds, and the simple rule in ${count(summary.baseline_hit_rate)}. `
          + `The right driver was among its three favourites in ${count(summary.top3_hit_rate)}.`)
      : h("p", null, "None of this season's calls can be scored until the title is decided."),
    // one title makes one outcome, and a few rounds prove nothing
    data.milestone !== "champion" && given.length >= 6 && Math.abs(average - summary.hit_rate) >= 0.1 && h("p", null,
      `It gave its picks a ${percent(average)} chance on average but was right ${percent(summary.hit_rate)} of the time, so read its chances as `
      + `${average > summary.hit_rate ? "too confident" : "too cautious"}.`),
    scored > 0 && scored < 6 && h("p", { class: "quiet" }, "That is too few rounds to judge the model by."),
    callChart({ readout, label: "Right and wrong calls by round. The round by round table has the same information.",
      rows: several
        ? [...ordinals.map((nth, i) => ({ name: `Model's ${nth}`, calls: calls("picks", `the model's ${nth} choice was`, i) })),
          ...ordinals.map((nth, i) => ({ name: `Qualified ${nth}`, calls: calls("baseline", `${nth} in qualifying was`, i) }))]
        : [{ name: "Model", calls: calls("picks", "the model picked", 0) },
          { name: "Simple rule", calls: calls("baseline", "the simple rule picked", 0) }] }),
    h("details", null, h("summary", null, "Round by round"),
      table([th("Round", true), th("Race"), th("Model"), th(several ? "Average chance" : "Chance given", true), th("Simple rule"), th("Result"), points && th("Points", true)],
        rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
          td(r.picks ? tags(data, split(r.picks), split(r.actual)) : "–"),
          td(r.pick_proba === null ? "–" : chance(r.pick_proba), true),
          td(r.baseline ? tags(data, split(r.baseline), split(r.actual)) : "–"),
          td(r.actual ? tags(data, split(r.actual)) : "–"),
          points && td(r.hit === null ? "–" : callPoints(r), true)))))]);
}

/** What the model learned from, for the footer. */
function learnedFrom({ milestone, season, training: { train_rounds: rounds, first_season: first } }) {
  if (milestone === "champion") return "The rest of the season is played out from the standings and each driver's recent points.";
  if (milestone === "first_dnf") return "The chances share out the retirement odds of the race page.";
  // the sprint models learn from Grand Prix weekends too
  return `Trained on ${plural(rounds, milestone.startsWith("sprint_") ? "Grand Prix or sprint session" : "race")} from ${first} to ${season}.`;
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
    footer(files.index, learnedFrom(data)));
}

start(async () => {
  const files = await openIndex("extras", "milestone");
  const key = files.query.get("milestone");
  await (Object.hasOwn(MILESTONES, key ?? "") ? detail(files, key) : overview(files));
});
