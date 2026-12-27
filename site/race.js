// Draws the race page from the JSON written by scripts/export_predictions.py.
const SCHEMA = 1;
const DATA = "data/race/";

const MODELS = {
  blend: { name: "Blended", about: "Averages the finishes projected by the other two models." },
  gain: { name: "Gain", about: "Predicts places won or lost from the starting grid." },
  direct: { name: "Direct", about: "Predicts the finishing place outright." },
  grid: { name: "Grid order", about: "Assumes everyone finishes where they start." },
};

const FEATURES = {
  grid: "Grid position",
  quali_delta: "Qualifying gap to pole",
  team_quali_delta: "Team's qualifying gap",
  fp_race_pace_delta: "Long-run practice pace",
  fp_best_delta: "Best practice lap",
  fp_laps: "Practice laps driven",
  sprint_quali_pos: "Sprint qualifying position",
  sprint_finish: "Sprint finish",
  sprint_gain: "Places gained in the sprint",
  driver_form_3: "Driver's last three races",
  driver_form_season: "Driver's season so far",
  driver_last_finish: "Driver's last finish",
  team_form_3: "Team's last three races",
  team_form_season: "Team's season so far",
  driver_points_before: "Driver's points",
  team_points_before: "Team's points",
  h2h_race_season: "Race results against teammate",
  h2h_quali_season: "Qualifying against teammate",
  rounds_before: "Races driven this season",
  circuit_type_id: "Type of circuit",
  team_id: "Team",
};

// --- small helpers -----------------------------------------------------------

function build(node, attrs, children) {
  for (const [key, value] of Object.entries(attrs ?? {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key === "style") Object.assign(node.style, value);
    else node.setAttribute(key, value === true ? "" : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}
const h = (tag, attrs, ...children) => build(document.createElement(tag), attrs, children);
const s = (tag, attrs, ...children) =>
  build(document.createElementNS("http://www.w3.org/2000/svg", tag), attrs, children);

const place = (n) => (n === null ? "–" : `P${n}`);
const percent = (x) => `${Math.round(100 * x)}%`;
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const color = (driver) => (/^#[0-9a-f]{6}$/i.test(driver?.color ?? "") ? driver.color : "var(--muted)");
const retired = (d) => d.status !== null && !/^(finished|lapped|\+)/i.test(d.status);
const byPosition = (race, lane) =>
  [...race.drivers].sort((a, b) => a.predictions[lane].position - b.predictions[lane].position);

function driverTag(race, code) {
  const driver = race.drivers.find((d) => d.driver === code);
  return h("span", { class: "code" },
    h("span", { class: "swatch", style: { background: color(driver) } }), code);
}

function table(head, rows, attrs) {
  return h("div", { class: "scroll" }, h("table", attrs,
    h("thead", null, h("tr", null, head)), h("tbody", null, rows)));
}
const th = (text, num) => h("th", { scope: "col", class: num && "num" }, text);
const td = (content, num) => h("td", { class: num && "num" }, content);

/** Redraws an SVG whenever the width it has to fill changes. */
function responsive(draw) {
  const box = h("div");
  let width = 0;
  new ResizeObserver(([entry]) => {
    const next = Math.round(entry.contentRect.width);
    if (next > 0 && next !== width) box.replaceChildren(draw((width = next)));
  }).observe(box);
  return box;
}

// --- the race: grid box, predicted place, chequered line ----------------------

const ROW = 26;
const TOP = 30;

function describe(d, lane) {
  const p = d.predictions[lane];
  const parts = [`${d.driver}, ${d.team}:`];
  if (d.grid !== null) parts.push(`starts ${place(d.grid)},`);
  parts.push(`predicted ${place(p.position)} (projected ${p.projected_finish.toFixed(1)})`);
  if (d.finish !== null) parts.push(`${retired(d) ? "retired, classified" : "finished"} ${place(d.finish)}`);
  else if (d.status) parts.push(d.status.toLowerCase());
  return parts.join(" ").replace(/\) (.+)$/, "), $1") + ".";
}

/** Hover follows a driver; a tap keeps following until the next tap. */
function follow(svg, group, text, readout) {
  const idle = readout.textContent;
  let pinned = false;
  const on = () => {
    svg.querySelectorAll(".on").forEach((g) => g.classList.remove("on"));
    svg.classList.add("following");
    group.classList.add("on");
    readout.textContent = text;
  };
  const off = () => {
    if (pinned) return;
    svg.classList.remove("following");
    group.classList.remove("on");
    readout.textContent = idle;
  };
  group.addEventListener("pointerenter", on);
  group.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") off(); });
  group.addEventListener("click", () => {
    const again = pinned && group.classList.contains("on");
    pinned = !again;
    again ? off() : on();
  });
}

function orderChart(race, lane, readout) {
  const finished = race.mode === "post";
  return responsive((width) => {
    const count = Math.max(race.drivers.length,
      ...race.drivers.flatMap((d) => [d.grid ?? 0, d.finish ?? 0]));
    const bottom = TOP + count * ROW;
    const y = (n) => TOP + (n - 0.5) * ROW;
    const [boxL, boxR] = [24, 72];
    const line = width - (finished ? 92 : 98);
    const mid = finished ? (boxR + line) / 2 : line;
    const svg = s("svg", {
      viewBox: `0 0 ${width} ${bottom + 4}`, height: bottom + 4, role: "img",
      "aria-label": `Starting grid and predicted order${finished ? " against the result" : ""}. The table below has the same numbers.`,
    });

    for (const [text, x, anchor] of [["Grid", boxL, "start"], ["Predicted", mid, "middle"],
      ...(finished ? [["Result", line + 12, "start"]] : [])])
      svg.append(s("text", { x, y: 14, "text-anchor": anchor, class: "minor" }, text));
    for (const [after, text] of [[3, "podium"], [10, "points"]]) {
      if (count <= after) continue;
      const cut = TOP + after * ROW;
      svg.append(s("line", { x1: 0, x2: width, y1: cut, y2: cut, class: "hair" }),
        s("text", { x: width, y: cut - 5, "text-anchor": "end", class: "minor" }, text));
    }
    for (let n = 1; n <= count; n++)
      svg.append(s("text", { x: 16, y: y(n) + 5, "text-anchor": "end", class: "minor" }, n));
    if (finished) {
      const size = ROW / 4;
      for (let i = 0; i < count * 4; i++)
        svg.append(s("rect", { x: line + (i % 2 ? size : 0) - size, y: TOP + i * size,
          width: size, height: size, class: "chequer" }));
    }

    const curve = (x1, y1, x2, y2) => {
      const bend = (x2 - x1) / 2;
      return `M${x1},${y1}C${x1 + bend},${y1} ${x2 - bend},${y2} ${x2},${y2}`;
    };
    // best predicted last, so the podium lines end up on top
    for (const d of byPosition(race, lane).reverse()) {
      const at = d.predictions[lane].position;
      const paths = [];
      if (d.grid !== null) paths.push(curve(boxR + 3, y(d.grid), mid - 24, y(at)));
      if (finished && d.finish !== null) paths.push(curve(mid + 24, y(at), line - 9, y(d.finish)));
      const group = s("g", { class: at <= 3 ? "car top" : "car" },
        paths.map((path) => [s("path", { d: path, class: "track", stroke: color(d) }),
          s("path", { d: path, class: "hit" })]).flat(),
        d.grid !== null && [
          s("rect", { x: boxL, y: y(d.grid) - 13, width: boxR - boxL, height: 26, class: "plate" }),
          // the painted start box: closed ahead of the car, open behind it
          s("path", { d: `M${boxR - 14},${y(d.grid) - 10}H${boxR}V${y(d.grid) + 10}H${boxR - 14}`, class: "gridbox" }),
          s("text", { x: boxL + 2, y: y(d.grid) + 5 }, d.driver)],
        s("rect", { x: mid - 22, y: y(at) - 12, width: 44, height: 24, class: "plate" }),
        s("text", { x: mid, y: y(at) + 5, "text-anchor": "middle" }, d.driver),
        finished && d.finish !== null && [
          s("rect", { x: line + 10, y: y(d.finish) - 12, width: 34, height: 24, class: "plate" }),
          s("text", { x: line + 12, y: y(d.finish) + 5 }, d.driver),
          retired(d) && s("text", { x: line + 46, y: y(d.finish) + 5, class: "minor" }, "retired")]);
      follow(svg, group, describe(d, lane), readout);
      svg.append(group);
    }
    return svg;
  });
}

/** Without a grid there is no journey to draw: show how close the calls are. */
function projectionChart(race, lane, readout) {
  return responsive((width) => {
    const order = byPosition(race, lane);
    const [left, right] = [76, width - 40];
    const x = (v) => left + ((v - 1) / (order.length - 1)) * (right - left);
    const bottom = TOP + order.length * ROW;
    const svg = s("svg", { viewBox: `0 0 ${width} ${bottom}`, height: bottom, role: "img",
      "aria-label": "Projected finish of every driver. The table below has the same numbers." });
    for (const tick of [1, 5, 10, 15, 20].filter((t) => t <= order.length))
      svg.append(s("line", { x1: x(tick), x2: x(tick), y1: TOP - 8, y2: bottom, class: "hair" }),
        s("text", { x: x(tick), y: 14, "text-anchor": "middle", class: "minor" }, place(tick)));
    order.forEach((d, i) => {
      const cy = TOP + (i + 0.5) * ROW;
      const cx = x(d.predictions[lane].projected_finish);
      const group = s("g", { class: "car" },
        s("rect", { x: 0, y: cy - ROW / 2, width, height: ROW, fill: "transparent" }),
        s("text", { x: 16, y: cy + 5, "text-anchor": "end", class: "minor" }, i + 1),
        s("text", { x: 26, y: cy + 5 }, d.driver),
        s("circle", { cx, cy, r: 6, class: "dot", style: { fill: color(d) } }),
        s("text", { x: cx + 12, y: cy + 5, class: "minor" }, d.predictions[lane].projected_finish.toFixed(1)));
      follow(svg, group, describe(d, lane), readout);
      svg.append(group);
    });
    return svg;
  });
}

function podiumPicks(race, lane) {
  const actual = race.actual_podium;
  const rows = race.lanes;
  return h("div", null, h("h2", null, "Podium picks"),
    table([th("Model"), th("1st"), th("2nd"), th("3rd")], [
      rows.map((m) => h("tr", { class: m === lane && rows.length > 1 && "chosen" },
        h("th", { scope: "row" }, MODELS[m].name),
        byPosition(race, m).slice(0, 3).map((d, i) => td([driverTag(race, d.driver),
          actual?.[i] === d.driver && h("span", { class: "right", title: "Right place" }, " ✓"),
          actual?.includes(d.driver) && actual[i] !== d.driver
            && h("span", { title: "On the podium, wrong place" }, " ~")])))),
      actual && h("tr", null, h("th", { scope: "row" }, "Result"),
        actual.map((code) => td(driverTag(race, code)))),
    ].filter(Boolean).flat()),
    actual && h("p", { class: "quiet" }, "✓ right place, ~ on the podium in another place"));
}

function raceTable(race, lane) {
  const post = race.mode === "post";
  const miss = (d) => (d.finish === null ? null : d.predictions[lane].position - d.finish);
  const columns = [
    ...race.lanes.map((m) => [MODELS[m].name, (d) => d.predictions[m].position, place]),
    race.lanes.length === 1 && ["Projected finish", (d) => d.predictions[lane].projected_finish, (v) => v.toFixed(1)],
    race.mode !== "prequali" && ["Grid", (d) => d.grid, place],
    post && ["Result", (d) => d.finish, (v, d) =>
      (v === null ? d.status ?? "–" : retired(d) ? `${place(v)} (${d.status.toLowerCase()})` : place(v))],
    post && [`${MODELS[lane].name} off by`, miss, (v) =>
      (v === null ? "–" : v === 0 ? h("span", { class: "right" }, "exact") : String(Math.abs(v)))],
  ].filter(Boolean);
  // "off by" sorts by distance, whatever the direction
  const key = (i, d) => { const v = columns[i][1](d); return v === null ? Infinity : post && i === columns.length - 1 ? Math.abs(v) : v; };
  const holder = h("div");
  let sorted = post ? columns.length - 2 : race.lanes.indexOf(lane);
  let up = true;
  const draw = () => {
    const rows = [...race.drivers].sort((a, b) => {
      const [x, z] = [key(sorted, a), key(sorted, b)];
      return x === z ? 0 : (x < z ? -1 : 1) * (up ? 1 : -1);
    });
    holder.replaceChildren(table(
      [th("Driver"), th("Team"), columns.map(([name], i) =>
        h("th", { scope: "col", class: "num", "aria-sort": sorted === i && (up ? "ascending" : "descending") },
          h("button", { type: "button", onclick: () => {
            up = sorted === i ? !up : true;
            sorted = i;
            draw();
            holder.querySelectorAll("th button")[i].focus();
          } }, name)))].flat(),
      rows.map((d) => h("tr", null, h("th", { scope: "row" }, driverTag(race, d.driver)), td(d.team),
        columns.map(([, get, show]) => td(show(get(d), d), true))))));
  };
  draw();
  return holder;
}

// --- track record --------------------------------------------------------------

function record(race, lane) {
  const { summary, rounds } = race.backtest;
  const section = h("section", null, h("h2", null, "Track record this season"));
  if (!summary) {
    section.append(h("p", null, "There aren't enough completed races yet to score the models."));
    return section;
  }
  const columns = [
    ["Average miss", (m) => m.mae, (v) => `${v.toFixed(2)} places`, Math.min],
    ["Winner right", (m) => m.winner_hit_rate, percent, Math.max],
    ["Podium drivers right", (m) => m.podium_hit_rate, percent, Math.max],
    ["Podium points", (m) => m.podium_points ?? null, String, Math.max],
    ["Order match", (m) => m.rank_correlation ?? null, (v) => v.toFixed(2), Math.max],
  ].map(([name, get, show, pick]) => [name, get, show,
    pick(...Object.values(summary).map(get).filter((v) => v !== null))]);
  const early = rounds.filter((r) => Math.min(r.gain_train_rounds, r.direct_train_rounds) < 2);
  build(section, null, [
    h("p", null, `Scored over ${plural(rounds.length, "race")}, each predicted using only the races before it. `
      + "Grid order is the bar to beat."),
    table([th("Model"), columns.map(([name]) => th(name, true))].flat(),
      Object.keys(MODELS).filter((m) => summary[m]).map((m) =>
        h("tr", { class: m === lane && "chosen" }, h("th", { scope: "row" }, MODELS[m].name),
          columns.map(([, get, show, best]) => {
            const value = get(summary[m]);
            return td(value === null ? "–" : value === best ? h("strong", null, show(value)) : show(value), true);
          })))),
    h("p", { class: "quiet", style: { marginTop: ".5rem" } },
      "Podium points: 15 for each driver in the right podium place, 5 for the right driver in the wrong place. "
      + "Order match: 1 means the whole order was right, 0 means no better than chance."),
    early.length > 0 && h("p", { class: "quiet" },
      `Round ${early.map((r) => r.round).join(", ")} had only one race to learn from, so the models could do no more than repeat the grid.`)]);

  const readout = h("p", { class: "readout" }, "Point at or tap a race to read its numbers.");
  section.append(h("h3", { style: { marginTop: "2rem" } }, "Average miss by race, in places"),
    h("p", { class: "key" }, h("span", null, `${MODELS[lane].name} model`), h("span", { class: "base" }, "Grid order")),
    readout, missChart(rounds, lane, readout),
    h("details", null, h("summary", null, `${MODELS[lane].name} model, race by race`),
      table([th("Round", true), th("Race"), th("Average miss", true), th("Grid order miss", true),
        th("Predicted winner"), th("Actual winner"), th("Podium drivers right", true), th("Podium points", true)],
      rounds.map((r) => h("tr", null, td(r.round, true), td(r.event),
        td(r[`${lane}_mae`].toFixed(2), true), td(r.grid_mae.toFixed(2), true),
        td([driverTag(race, r[`${lane}_top1`]), r[`${lane}_top1`] === r.actual_top1 && h("span", { class: "right" }, " ✓")]),
        td(driverTag(race, r.actual_top1)),
        td(`${r[`${lane}_podium`]} of 3`, true), td(r[`${lane}_points`], true))))));
  return section;
}

function missChart(rounds, lane, readout) {
  const idle = readout.textContent;
  return responsive((width) => {
    const [left, right, top, bottom] = [24, width - 10, 10, 200];
    const max = Math.ceil(Math.max(...rounds.flatMap((r) => [r[`${lane}_mae`], r.grid_mae])));
    const x = (i) => (rounds.length === 1 ? (left + right) / 2 : left + 8 + (i / (rounds.length - 1)) * (right - left - 8));
    const y = (v) => bottom - (v / max) * (bottom - top);
    const svg = s("svg", { viewBox: `0 0 ${width} 240`, height: 240, role: "img",
      "aria-label": `Average miss by race: ${MODELS[lane].name} model against grid order. The race by race table has the same numbers.` });
    for (let v = 0; v <= max; v += max > 6 ? 2 : 1)
      svg.append(s("line", { x1: left, x2: right, y1: y(v), y2: y(v), class: "hair" }),
        s("text", { x: left - 8, y: y(v) + 4, "text-anchor": "end", class: "minor" }, v));
    const every = Math.ceil(rounds.length / (width / 34));
    rounds.forEach((r, i) => {
      if (i % every === 0) svg.append(s("text", { x: x(i), y: bottom + 20, "text-anchor": "middle", class: "minor" }, r.round));
    });
    svg.append(s("text", { x: right, y: bottom + 38, "text-anchor": "end", class: "minor" }, "Round"));
    const cursor = s("line", { y1: top, y2: bottom, class: "hair", visibility: "hidden" });
    svg.append(cursor);
    for (const [field, cls] of [["grid_mae", "base"], [`${lane}_mae`, ""]])
      svg.append(s("polyline", { points: rounds.map((r, i) => `${x(i)},${y(r[field])}`).join(" "), class: `series ${cls}` }),
        ...rounds.map((r, i) => s("circle", { cx: x(i), cy: y(r[field]), r: 4.5, class: `dot ${cls}` })));
    const read = (event) => {
      const px = event.clientX - svg.getBoundingClientRect().left;
      const i = rounds.reduce((best, _, j) => (Math.abs(x(j) - px) < Math.abs(x(best) - px) ? j : best), 0);
      const r = rounds[i];
      for (const end of ["x1", "x2"]) cursor.setAttribute(end, x(i));
      cursor.setAttribute("visibility", "visible");
      readout.textContent = `Round ${r.round}, ${r.event}: ${MODELS[lane].name.toLowerCase()} model off by ${r[`${lane}_mae`].toFixed(2)}, grid order by ${r.grid_mae.toFixed(2)}.`;
    };
    svg.append(s("rect", { x: 0, y: 0, width, height: 240, fill: "transparent", onpointermove: read, onpointerdown: read,
      onpointerleave: (e) => {
        if (e.pointerType !== "mouse") return;
        cursor.setAttribute("visibility", "hidden");
        readout.textContent = idle;
      } }));
    return svg;
  });
}

// --- what the models look at -----------------------------------------------------

function importance(race) {
  const models = Object.keys(race.importance);
  const top = Math.max(...models.flatMap((m) => race.importance[m].map((f) => f.importance)));
  const bars = (list) => h("dl", { class: "bars" }, list.flatMap((f) => [
    h("dt", null, FEATURES[f.feature] ?? f.feature),
    h("dd", null, h("i", { style: { width: `${(75 * Math.max(0, f.importance)) / top}%` } }), f.importance.toFixed(2)),
  ]));
  return h("section", null, h("h2", null, "What the models look at"),
    h("p", null, "How many places worse the predictions get when one piece of information is scrambled. "
      + "The blended model uses both lists."),
    h("div", { class: "pair" }, models.map((m) => {
      const list = race.importance[m];
      return h("div", null, h("h3", null, `${MODELS[m].name} model`), bars(list.slice(0, 8)),
        list.length > 8 && h("details", null, h("summary", null, `${list.length - 8} smaller influences`), bars(list.slice(8))));
    })));
}

// --- page ------------------------------------------------------------------------

const EXPLAIN = {
  post: "This race has been run. The models learned only from the races before it, so this is a fair test.",
  pre: "Qualifying is done. The grid shown is the qualifying order, so any grid penalties are not included.",
  prequali: "Qualifying hasn't happened yet, so there is no grid. The direct model predicts alone, from season form and any practice data available.",
  pending: "Qualifying is done but its results aren't published yet. Until they are, the direct model predicts alone, without a grid.",
};

function render(race, index, state) {
  const { lane } = state;
  const readout = h("p", { class: "readout" }, "Point at or tap a driver to follow them.");
  const chart = race.mode === "prequali" ? projectionChart : orderChart;
  const updated = new Date(index.generated_at);
  document.title = `${race.event} ${race.season}: F1 race prediction`;
  const main = document.getElementById("main");
  main.replaceChildren();
  build(main, null, [
    h("h1", null, race.event),
    h("p", null, `${race.season} season, round ${race.round}. `, EXPLAIN[race.grid_pending ? "pending" : race.mode]),
    index.latest && !index.next && h("p", { class: "notice" },
      "There's no upcoming race to predict. The next prediction appears once a new season's first race has been run, because the models need a race to learn from."),
    race.training.train_rounds < 2 && h("p", { class: "notice" },
      "Only one race has been run this season, so the models can do little more than repeat the starting order."),
    race.lanes.length > 1 && h("fieldset", { class: "switch" }, h("legend", null, "Model"),
      h("div", null, race.lanes.map((m) =>
        h("label", null, h("input", { type: "radio", name: "model", value: m, checked: m === lane,
          onchange: () => { state.pick(m); } }), MODELS[m].name))),
      h("span", { class: "quiet" }, MODELS[lane].about)),
    h("div", { class: "lead" }, h("div", null, readout, chart(race, lane, readout)),
      h("aside", null, podiumPicks(race, lane))),
    h("section", null, h("h2", null, race.mode === "post" ? "Predictions against the result" : "Full prediction"),
      raceTable(race, lane)),
    record(race, lane),
    importance(race),
    h("footer", null, `Updated ${updated.toLocaleString(undefined, { dateStyle: "long", timeStyle: "short" })}. `
      + `Trained on ${plural(race.training.train_rounds, "race")} from ${race.season}. `
      + "An unofficial fan project, not associated with Formula 1."),
  ]);
  main.removeAttribute("aria-busy");
}

function raceLinks(index, file) {
  if (index.races.length < 2) return;
  document.getElementById("races").replaceChildren(...index.races.map((r) =>
    h("a", { href: `?race=${r.file.replace(".json", "")}`, "aria-current": r.file === file && "page" },
      r.file === index.next ? `Next: ${r.event}` : r.file === index.latest ? `Latest: ${r.event}` : r.event)));
}

async function load(path) {
  const response = await fetch(DATA + path);
  if (!response.ok) throw new Error(`${path}: HTTP ${response.status}`);
  const data = await response.json();
  if (data.schema_version !== SCHEMA) throw new Error(`${path}: schema ${data.schema_version}, expected ${SCHEMA}`);
  return data;
}

async function main() {
  const query = new URLSearchParams(location.search);
  const index = await load("index.json");
  // only a race the index lists is ever fetched
  const file = index.races.find((r) => r.file === `${query.get("race")}.json`)?.file
    ?? index.next ?? index.latest ?? index.races.at(-1).file;
  const race = await load(file);
  race.lanes = Object.keys(MODELS).filter((m) => race.lanes.includes(m)); // one order everywhere
  raceLinks(index, file);
  const wanted = query.get("model");
  const state = {
    lane: race.lanes.includes(wanted) ? wanted : race.lanes.includes("blend") ? "blend" : race.lanes[0],
    pick(lane) {
      state.lane = lane;
      query.set("model", lane);
      history.replaceState(null, "", `?${query}`);
      const scroll = scrollY;
      render(race, index, state);
      document.querySelector(`input[value="${lane}"]`).focus({ preventScroll: true });
      scrollTo(0, scroll);
    },
  };
  render(race, index, state);
}

main().catch((error) => {
  console.error(error);
  const box = document.getElementById("main");
  box.removeAttribute("aria-busy");
  box.replaceChildren(h("p", { class: "message", role: "alert" },
    "The prediction couldn't be loaded. Reload the page to try again."));
});
