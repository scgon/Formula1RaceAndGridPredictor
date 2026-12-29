// The fantasy page: the best teams under the budget cap.
import { asphalt, footer, h, build, importance, lineChart, lineKey, modelState, modelSwitch, nameTag, openIndex, percent, plural,
  rulesLink, show, sortableTable, start, table, td, th, tooEarly } from "./common.js";

const MODELS = {
  direct: { name: "Direct", about: "Predicts each driver's fantasy points outright." },
  blend: { name: "Blended", about: "Averages the points projected by the other two models." },
  delta: { name: "Form", about: "Predicts points above or below the driver's season average." },
};

const EXPLAIN = {
  post: "This race has been run, so you can see what the team would have scored.",
  pre: "Qualifying is done, so the models know the grid.",
  prequali: "Qualifying hasn't happened yet. The models use season form and any practice data available.",
  pending: "Qualifying is done but its results aren't published yet, so the models predict without a grid.",
};

const money = (v) => `$${v.toFixed(1)}M`;
const points = (v) => (v === null ? "–" : v.toFixed(1).replace("-", "−"));
const boosted = (team, asset) => (asset === team.drs ? 2 : 1);

function teamTable(team, post) {
  const row = (asset) => h("tr", null,
    h("th", { scope: "row" }, nameTag(asset.name, asset), asset === team.drs && h("span", { class: "boost" }, "2× boost")),
    td(money(asset.price), true), td(points(asset.points * boosted(team, asset)), true),
    post && td(points(asset.actual === null ? null : asset.actual * boosted(team, asset)), true));
  const byPoints = (list) => [...list].sort((a, b) => b.points - a.points);
  return table([th("Pick"), th("Price", true), th("Projected", true), post && th("Scored", true)].filter(Boolean), [
    ...byPoints(team.drivers).map(row), ...byPoints(team.constructors).map(row),
    h("tr", { class: "total" }, h("th", { scope: "row" }, "Total"), td(money(team.cost), true),
      td(points(team.points), true), post && td(points(team.actual), true))]);
}

function record(data, lane, tagOf) {
  const { summary, rounds } = data.backtest;
  const section = h("section", null, h("h2", null, `Track record in ${data.season}`));
  if (!summary) {
    section.append(h("p", null, "There aren't enough completed races yet to score the models."));
    return section;
  }
  const blended = lane === "blend";
  const field = blended ? "blend_pts" : "model_pts";
  const name = MODELS[blended ? "blend" : "direct"].name;
  let [mine, form, dream] = [0, 0, 0];
  const running = rounds.map((r) => ({ round: r.round, event: r.event,
    mine: (mine += r[field] ?? 0), form: (form += r.base_pts ?? 0), dream: (dream += r.dream_pts ?? 0) }));
  const series = [{ name: `${name} model`, get: (r) => r.mine, cls: "" },
    { name: "Season averages", get: (r) => r.form, cls: "base" },
    { name: "Best possible", get: (r) => r.dream, cls: "dream" }];
  const readout = h("p", { class: "readout" }, "Point at or tap a race to read the totals.");
  const rows = [["Direct model", summary.model_points, lane === "direct"], ["Blended model", summary.blend_points, blended],
    ["Season averages", summary.baseline_points], ["Best possible", summary.dream_points]];
  return build(section, null, [
    h("p", null, `Every race since round ${rounds[0].round} was replayed with a ${money(data.budget)} budget and a new team each time, using only what was known before it. `
      + "A team picked on each driver's season average is the bar to beat. These are fantasy points, which follow the game's own scoring. ",
      rulesLink(), "."),
    lane === "delta" && h("p", { class: "quiet" }, "The form model isn't scored on its own, so the chart shows the direct model."),
    table([th("Team picked by"), th("Points", true), th("Per race", true), th("Share of the best possible", true)],
      rows.map(([label, total, chosen]) => h("tr", { class: chosen && "chosen" }, h("th", { scope: "row" }, label),
        td(Math.round(total), true), td((total / rounds.length).toFixed(1), true),
        td(summary.dream_points > 0 ? percent(total / summary.dream_points) : "–", true)))),
    h("h3", { style: { marginTop: "2rem" } }, "Fantasy points added up over the season"),
    lineKey(series), readout,
    lineChart({ rounds: running, series, readout,
      label: `Running fantasy points: ${name} model, season averages and the best possible team. The race by race table has the numbers.`,
      describe: (r) => `After round ${r.round}, ${r.event}: ${name.toLowerCase()} model ${Math.round(r.mine)}, season averages ${Math.round(r.form)}, best possible ${Math.round(r.dream)}.` }),
    h("details", null, h("summary", null, "Race by race"),
      table([th("Round", true), th("Race"), th("Direct model", true), th("Blended model", true), th("Season averages", true),
        th("Best possible", true), th("Direct model's team"), th("Boosted")],
      rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
        ["model_pts", "blend_pts", "base_pts", "dream_pts"].map((key) => td(r[key] === null ? "–" : Math.round(r[key]), true)),
        td([...r.model_team, ...r.model_constructors].join(", ")), td(tagOf(r.drs))))))]);
}

start(async () => {
  const files = await openIndex("fantasy");
  const file = files.choose();
  if (!file) return tooEarly(files, "Fantasy");
  const data = await files.load(file);
  files.picker(undefined, file);
  const post = data.mode === "post";
  const assets = (list, key, get) => list.map((a) => ({ name: a[key], color: a.color, team: a.team, price: a.price,
    actual: a.actual_points, points: get(a) })).filter((a) => a.points !== null && a.points !== undefined);
  const tagOf = (code) => nameTag(code, data.drivers.find((d) => d.driver === code));

  const render = () => {
    const { lane } = state;
    const get = (a) => a.predictions[lane]?.points;
    const drivers = assets(data.drivers, "driver", get);
    const constructors = assets(data.constructors, "team", get);
    const find = (list, names) => names.map((name) => list.find((a) => a.name === name));
    const teams = data.lineups[lane].map((team) => ({ cost: team.cost, points: team.points, actual: team.actual_points,
      drivers: find(drivers, team.drivers), constructors: find(constructors, team.constructors), drs: find(drivers, [team.drs])[0] }));
    const best = teams[0];
    const { dream } = data.lineups;
    const chosen = new Set([...best.drivers, ...best.constructors]);
    const mark = (a) => (chosen.has(a) ? h("strong", null, nameTag(a.name, a), h("span", { class: "right" }, " ✓")) : nameTag(a.name, a));
    const list = (picks) => picks.flatMap((a, i) => [i > 0 && ", ", nameTag(a.name, a)]);
    const others = teams.length < 2 ? h("p", null, "No other team fits the budget.")
      : table([th("Swap out"), th("Swap in"), th("Boosted"), th("Price", true), th("Projected", true), post && th("Scored", true)].filter(Boolean),
        teams.slice(1).map((team) => {
          const own = [...team.drivers, ...team.constructors];
          return h("tr", null, td(list([...chosen].filter((a) => !own.includes(a)))), td(list(own.filter((a) => !chosen.has(a)))),
            td(nameTag(team.drs.name, team.drs)), td(money(team.cost), true), td(points(team.points), true),
            post && td(points(team.actual), true));
        }));
    const columns = [
      { name: "Price", get: (a) => a.price, show: money, high: true },
      { name: "Projected", get: (a) => a.points, show: points, high: true },
      { name: "Points per $1M", get: (a) => a.points / a.price, show: (v) => points(v), high: true },
      post && { name: "Scored", get: (a) => a.actual, show: points, high: true },
    ].filter(Boolean);

    show(`${data.event} ${data.season}: F1 fantasy team`,
      asphalt(h("h1", null, data.event),
      h("p", null, `The best fantasy team for ${data.season} round ${data.round}: five drivers and two constructors for at most ${money(data.budget)}, with one driver's points counted twice. `,
        EXPLAIN[data.grid_pending ? "pending" : data.mode]),
      files.isLast(undefined, file) && h("p", { class: "notice" },
        "There's no upcoming race to pick a team for right now, so this is the latest one."),
      modelSwitch(MODELS, data.lanes, state),
      h("div", { class: "lead" }, h("div", null, teamTable(best, post)),
        h("aside", null, h("div", null, h("h2", null, `${points(best.points)} points projected`),
          h("p", null, `${best.drs.name} gets the 2× boost. The team costs ${money(best.cost)}, leaving ${money(data.budget - best.cost)} unspent.`),
          dream && best.actual !== null && h("p", null, `It would have scored ${points(best.actual)} points. The best possible team scored ${points(dream.points)}: `
            + `${[...dream.drivers, ...dream.constructors].join(", ")}, with ${dream.drs} boosted.`)))),
      data.price_source === "bundled" && h("p", { class: "notice" },
        "The official prices for this race weren't available, so these are older or estimated ones.")),
      h("section", null, h("h2", null, "Next best teams"), others),
      h("section", null, h("h2", null, "Every driver and constructor"),
        h("p", null, "✓ marks the team above."),
        h("div", { class: "pair" }, [["Driver", drivers], ["Constructor", constructors]].map(([label, rows]) =>
          h("div", null, sortableTable([label], columns, rows, (a) => [h("th", { scope: "row" }, mark(a))], 1, false)))),
        h("p", { class: "quiet", style: { marginTop: ".75rem" } },
          "Scores are worked out from the results with an estimated pit stop and qualifying bonus for constructors, so they can differ from the official game.")),
      record(data, lane, tagOf),
      importance(Object.fromEntries(Object.entries(data.importance).map(([m, list]) => [`${MODELS[m].name} model`, list])),
        "How many fantasy points worse the predictions get when one piece of information is scrambled. "
        + "The blended model uses both lists."),
      footer(files.index, `Trained on ${plural(data.training.train_rounds, "race")} from this and earlier seasons.`));
  };
  const state = modelState(files.query, MODELS, data, render);
  render();
});
