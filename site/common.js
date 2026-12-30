// Shared by every page: drawing helpers, charts, tables and the page loader.
// The data is written by scripts/export_predictions.py.
const SCHEMA = 3;

/** A readable name for every feature any of the models can report. */
const FEATURES = {
  grid: "Grid position",
  quali_delta: "Qualifying gap to pole",
  team_quali_delta: "Team's qualifying gap",
  fp_race_pace_delta: "Long-run practice pace",
  fp_best_delta: "Best practice lap",
  fp_laps: "Practice laps driven",
  team_fp_best_delta: "Team's best practice lap",
  team_fp_race_pace_delta: "Team's long-run practice pace",
  fp3_best_delta: "Best lap in final practice",
  fp3_race_pace_delta: "Long-run pace in final practice",
  fp3_laps: "Laps driven in final practice",
  team_fp3_best_delta: "Team's best lap in final practice",
  team_fp3_race_pace_delta: "Team's long-run pace in final practice",
  fp12_best_delta: "Best lap in early practice",
  fp12_race_pace_delta: "Long-run pace in early practice",
  fp12_laps: "Laps driven in early practice",
  team_fp12_best_delta: "Team's best lap in early practice",
  team_fp12_race_pace_delta: "Team's long-run pace in early practice",
  sprint_quali_pos: "Sprint qualifying position",
  sprint_quali_delta: "Sprint qualifying gap to pole",
  sprint_quali_pos_last: "Last sprint qualifying position",
  sprint_quali_form_season: "Sprint qualifying this season",
  sprint_finish: "Sprint finish",
  sprint_finish_last: "Last sprint finish",
  sprint_form_season: "Sprint finishes this season",
  sprint_gain: "Places gained in the sprint",
  quali_pos_last: "Last qualifying position",
  quali_form_3: "Driver's last three qualifyings",
  quali_form_season: "Driver's qualifying this season",
  team_quali_form_3: "Team's last three qualifyings",
  team_quali_form_season: "Team's qualifying this season",
  driver_form_3: "Driver's last three races",
  driver_form_season: "Driver's season so far",
  driver_last_finish: "Driver's last finish",
  team_form_3: "Team's last three races",
  team_form_season: "Team's season so far",
  driver_points_before: "Driver's points",
  team_points_before: "Team's points",
  driver_wins_before: "Driver's wins",
  driver_podiums_before: "Driver's podiums",
  driver_fl_before: "Driver's fastest laps",
  driver_dnf_last: "Retired from the last race",
  driver_dnf_rate_season: "How often the driver retires",
  team_dnf_rate_season: "How often the team retires",
  driver_dnf_rate: "How often the driver retires",
  driver_fantasy_form_3: "Driver's last three fantasy scores",
  driver_fantasy_form_season: "Driver's fantasy scores this season",
  driver_fantasy_last: "Driver's last fantasy score",
  team_fantasy_form_3: "Team's last three fantasy scores",
  team_fantasy_form_season: "Team's fantasy scores this season",
  h2h_race_season: "Race results against teammate",
  h2h_quali_season: "Qualifying against teammate",
  rounds_before: "Races driven this season",
  round: "Races into the season",
  rounds_done: "Races run",
  rounds_remaining: "Races left",
  points_so_far: "Points so far",
  points_per_round: "Points per race",
  points_rate_projection: "Points at the current rate",
  points_last3_rate: "Points in the last three races",
  standings_pos: "Place in the standings",
  gap_to_leader: "Gap to the leader",
  leader_points: "Leader's points",
  finish_avg: "Average finish",
  finish_form3: "Average finish, last three races",
  best_finish: "Best finish",
  quali_delta_avg: "Average qualifying gap",
  quali_delta_form3: "Qualifying gap, last three races",
  wins: "Wins",
  podiums: "Podiums",
  dnf_count: "Retirements",
  dnf_rate: "How often they retire",
  team_points_so_far: "Team's points",
  team_points_per_round: "Team's points per race",
  team_points_last3_rate: "Team's points in the last three races",
  team_finish_avg: "Team's average finish",
  team_dnf_rate: "How often the team retires",
  champ_points_before: "Championship points",
  champ_standing_before: "Place in the championship",
  champ_gap_before: "Gap to the championship leader",
  team_title_points_before: "Team's championship points",
  circuit_type_id: "Type of circuit",
  team_id: "Team",
  driver_id: "Driver",
};

// --- small helpers -----------------------------------------------------------

export function build(node, attrs, children) {
  for (const [key, value] of Object.entries(attrs ?? {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key === "style") Object.assign(node.style, value);
    else node.setAttribute(key, value === true ? "" : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}
export const h = (tag, attrs, ...children) => build(document.createElement(tag), attrs, children);
export const s = (tag, attrs, ...children) =>
  build(document.createElementNS("http://www.w3.org/2000/svg", tag), attrs, children);

export const place = (n) => (n === null ? "–" : `P${n}`);
export const percent = (x) => `${Math.round(100 * x)}%`;
export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
export const color = (entry) => (/^#[0-9a-f]{6}$/i.test(entry?.color ?? "") ? entry.color : "var(--muted)");
/** Drivers or teams a model has a prediction for, best first. */
export const byPosition = (entries, lane) => entries.filter((d) => d.predictions[lane])
  .sort((a, b) => a.predictions[lane].position - b.predictions[lane].position);

export const nameTag = (name, entry) => h("span", { class: "code" },
  h("span", { class: "swatch", style: { background: color(entry) } }), name);
export const driverTag = (data, code) => nameTag(code, data.drivers.find((d) => d.driver === code));

export function table(head, rows, attrs) {
  return h("div", { class: "scroll" }, h("table", attrs,
    h("thead", null, h("tr", null, head)), h("tbody", null, rows)));
}
export const th = (text, num) => h("th", { scope: "col", class: num && "num" }, text);
export const td = (content, num) => h("td", { class: num && "num" }, content);

/** A table that sorts by any of its columns, each {name, get, show, key?}:
    `key` is the value to sort by where that is not the one shown. */
export function sortableTable(heads, columns, rows, lead, sorted, up = true) {
  const holder = h("div");
  const key = (d) => (columns[sorted].key ?? columns[sorted].get)(d) ?? null;
  const draw = () => {
    const order = [...rows].sort((a, b) => {
      const [x, z] = [key(a), key(b)];
      if (x === null || z === null) return (x === null) - (z === null); // blanks last
      return x === z ? 0 : (x < z ? -1 : 1) * (up ? 1 : -1);
    });
    holder.replaceChildren(table(
      [heads.map((name) => th(name)), columns.map(({ name }, i) =>
        h("th", { scope: "col", class: "num", "aria-sort": sorted === i && (up ? "ascending" : "descending") },
          h("button", { type: "button", onclick: () => {
            up = sorted === i ? !up : !columns[i].high;
            sorted = i;
            draw();
            holder.querySelectorAll("th button")[i].focus();
          } }, name)))].flat(),
      order.map((d) => h("tr", null, lead(d), columns.map(({ get, show }) => td(show(get(d) ?? null, d), true))))));
  };
  draw();
  return holder;
}

/** Redraws an SVG whenever the width it has to fill changes. One that needs at
    least `min` pixels scrolls sideways where there are fewer. */
function responsive(draw, min = 0) {
  const box = h("div", { class: min ? "pan" : null });
  let width = 0;
  new ResizeObserver(([entry]) => {
    const next = Math.round(Math.max(min, entry.contentRect.width));
    if (entry.contentRect.width <= 0 || next === width) return;
    const svg = draw((width = next));
    if (min) svg.style.width = `${next}px`;
    box.replaceChildren(svg);
  }).observe(box);
  return box;
}

// --- the order chart: where they start, the prediction, the result --------------

const ROW = 26;
const TOP = 30;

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

/** `from` and `to` name the fields holding the place before and after;
    `boxes` paints grid boxes and a chequered line, as for a race. `cuts` are
    [place, text] lines, `describe` and `note` give a driver's readout and the
    small print beside the result. `compare` lists {key, name} models to draw
    side by side; without it the chart shows `lane` alone. */
export function orderChart({ drivers, lane, compare, finished, from, to, heads, label, cuts, boxes, describe, note, readout }) {
  const models = compare ?? [{ key: lane, name: heads[1] }];
  const placed = (d, key) => d.predictions[key]?.position ?? null;
  return responsive((width) => {
    const count = Math.max(drivers.length, ...drivers.flatMap((d) => [d[from] ?? 0, d[to] ?? 0]));
    const bottom = TOP + count * ROW;
    const y = (n) => TOP + (n - 0.5) * ROW;
    const [boxL, boxR] = [24, 72];
    const line = width - (finished ? 92 : 98);
    // evenly spaced; with no result to lead to, the last column takes its place
    const mids = models.map((_, i) => boxR + ((line - boxR) * (i + 1)) / (models.length + (finished ? 1 : 0)));
    const svg = s("svg", {
      viewBox: `0 0 ${width} ${bottom + 4}`, height: bottom + 4, role: "img", "aria-label": label,
    });

    for (const [text, x, anchor] of [[heads[0], boxL, "start"],
      ...models.map(({ name }, i) => [name, mids[i], "middle"]),
      ...(finished ? [[heads[2], line + 12, "start"]] : [])])
      svg.append(s("text", { x, y: 14, "text-anchor": anchor, class: "minor" }, text));
    for (const [after, text] of cuts) {
      if (count <= after) continue;
      const cut = TOP + after * ROW;
      svg.append(s("line", { x1: 0, x2: width, y1: cut, y2: cut, class: "hair" }),
        s("text", { x: width, y: cut - 5, "text-anchor": "end", class: "minor" }, text));
    }
    for (let n = 1; n <= count; n++)
      svg.append(s("text", { x: 16, y: y(n) + 5, "text-anchor": "end", class: "minor" }, n));
    if (finished && boxes) {
      const size = ROW / 4;
      for (let i = 0; i < count * 4; i++)
        svg.append(s("rect", { x: line + (i % 2 ? size : 0) - size, y: TOP + i * size,
          width: size, height: size, class: "chequer" }));
    } else if (finished) {
      svg.append(s("rect", { x: line - 1.5, y: TOP, width: 3, height: count * ROW, class: "chequer" }));
    }

    const curve = (x1, y1, x2, y2) => {
      const bend = (x2 - x1) / 2;
      return `M${x1},${y1}C${x1 + bend},${y1} ${x2 - bend},${y2} ${x2},${y2}`;
    };
    // the top three of the result, or of the chosen prediction while there is none
    const top = (d) => {
      const at = finished ? d[to] : placed(d, lane);
      return at !== null && at <= 3;
    };
    const rank = (d) => placed(d, lane) ?? count + 1;
    // highlighted last, so their lines end up on top
    const order = drivers.filter((d) => models.some(({ key }) => placed(d, key) !== null))
      .sort((a, b) => top(a) - top(b) || rank(b) - rank(a));
    for (const d of order) {
      const [start, end] = [d[from], d[to]];
      const stops = models.map(({ key }, i) => ({ x: mids[i], at: placed(d, key) })).filter((stop) => stop.at !== null);
      const points = [
        ...(start === null ? [] : [{ out: boxR + 3, y: y(start) }]),
        ...stops.map(({ x, at }) => ({ in: x - 24, out: x + 24, y: y(at) })),
        ...(finished && end !== null ? [{ in: line - 9, y: y(end) }] : []),
      ];
      const paths = points.slice(1).map((point, i) => curve(points[i].out, points[i].y, point.in, point.y));
      const small = finished && note?.(d);
      const group = s("g", { class: top(d) ? "car top" : "car" },
        paths.map((path) => [s("path", { d: path, class: "track", stroke: color(d) }),
          s("path", { d: path, class: "hit" })]).flat(),
        start !== null && [
          s("rect", { x: boxL, y: y(start) - 13, width: boxR - boxL, height: 26, class: "plate" }),
          // the painted start box: closed ahead of the car, open behind it
          boxes && s("path", { d: `M${boxR - 14},${y(start) - 10}H${boxR}V${y(start) + 10}H${boxR - 14}`, class: "gridbox" }),
          s("text", { x: boxL + 2, y: y(start) + 5 }, d.driver)].filter(Boolean),
        stops.map(({ x, at }) => [s("rect", { x: x - 22, y: y(at) - 12, width: 44, height: 24, class: "plate" }),
          s("text", { x, y: y(at) + 5, "text-anchor": "middle" }, d.driver)]).flat(),
        finished && end !== null && [
          s("rect", { x: line + 10, y: y(end) - 12, width: 34, height: 24, class: "plate" }),
          s("text", { x: line + 12, y: y(end) + 5 }, d.driver),
          small && s("text", { x: line + 46, y: y(end) + 5, class: "minor" }, small)].filter(Boolean));
      const all = compare && models.map(({ key, name }) => `${name} ${place(placed(d, key))}`).join(", ");
      follow(svg, group, all ? `${describe(d, lane)} All models: ${all}.` : describe(d, lane), readout);
      svg.append(group);
    }
    return svg;
  }, compare ? 500 : 0);
}

/** Without a starting order there is no journey to draw: show how close the
    calls are. */
export function projectionChart({ drivers, lane, value, describe, label, readout }) {
  return responsive((width) => {
    const order = byPosition(drivers, lane);
    const [left, right] = [76, width - 40];
    const x = (v) => left + ((v - 1) / (order.length - 1)) * (right - left);
    const bottom = TOP + order.length * ROW;
    const svg = s("svg", { viewBox: `0 0 ${width} ${bottom}`, height: bottom, role: "img", "aria-label": label });
    for (const at of [1, 5, 10, 15, 20].filter((t) => t <= order.length))
      svg.append(s("line", { x1: x(at), x2: x(at), y1: TOP - 8, y2: bottom, class: "hair" }),
        s("text", { x: x(at), y: 14, "text-anchor": "middle", class: "minor" }, place(at)));
    order.forEach((d, i) => {
      const cy = TOP + (i + 0.5) * ROW;
      const cx = x(value(d));
      const group = s("g", { class: "car" },
        s("rect", { x: 0, y: cy - ROW / 2, width, height: ROW, fill: "transparent" }),
        s("text", { x: 16, y: cy + 5, "text-anchor": "end", class: "minor" }, i + 1),
        s("text", { x: 26, y: cy + 5 }, d.driver),
        s("circle", { cx, cy, r: 6, class: "dot", style: { fill: color(d) } }),
        s("text", { x: cx + 12, y: cy + 5, class: "minor" }, value(d).toFixed(1)));
      follow(svg, group, describe(d, lane), readout);
      svg.append(group);
    });
    return svg;
  });
}

/** Each model's first three against the actual ones (null while unknown).
    `score` gives the points of a model's three. */
export function topThree({ title, heads, picks, actual, tag, note, score }) {
  return h("div", null, h("h2", null, title),
    table([th("Model"), heads.map((name) => th(name)), actual ? th("Points", true) : []].flat(), [
      picks.map(({ name, chosen, codes }) => h("tr", { class: chosen && "chosen" },
        h("th", { scope: "row" }, name),
        codes.map((code, i) => td([tag(code),
          actual?.[i] === code && h("span", { class: "right", title: "Right place" }, " ✓"),
          actual?.includes(code) && actual[i] !== code && h("span", { title: note.title }, " ~")])),
        actual && td(score(codes, actual), true))),
      actual && h("tr", null, h("th", { scope: "row" }, "Result"), actual.map((code) => td(tag(code))), td("")),
    ].filter(Boolean).flat()),
    actual && h("p", { class: "quiet" }, note.key));
}

// --- track record --------------------------------------------------------------

/** One row per model. Columns are [name, get, show, Math.min or Math.max];
    the best value of each is purple, as on the timing screens. */
export function scoreTable(summary, models, lane, columns) {
  const scored = columns.map(([name, get, show, pick]) => [name, get, show,
    pick(...Object.values(summary).map(get).filter((v) => v !== null))]);
  return h("div", null, table([th("Model"), scored.map(([name]) => th(name, true))].flat(),
    Object.keys(models).filter((m) => summary[m]).map((m) =>
      h("tr", { class: m === lane && "chosen" }, h("th", { scope: "row" }, models[m].name),
        scored.map(([, get, show, best]) => {
          const value = get(summary[m]);
          return td(value === null ? "–" : value === best ? h("strong", { class: "best" }, show(value)) : show(value), true);
        })))),
  h("p", { class: "quiet", style: { marginTop: ".5rem" } }, "Purple marks the best in each column."));
}

/** A line per series over the season's rounds. Series are {name, get, cls};
    the first is the one the page is about and is drawn on top. */
export function lineChart({ rounds, series, label, describe, readout }) {
  const idle = readout.textContent;
  return responsive((width) => {
    const highest = Math.max(1, ...rounds.flatMap((r) => series.map(({ get }) => get(r))));
    const step = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000].find((n) => highest / n <= 6) ?? 5000;
    const max = step < 5 ? Math.ceil(highest) : Math.ceil(highest / step) * step;
    const [left, right, top, bottom] = [max < 100 ? 24 : 40, width - 10, 10, 200];
    const x = (i) => (rounds.length === 1 ? (left + right) / 2 : left + 8 + (i / (rounds.length - 1)) * (right - left - 8));
    const y = (v) => bottom - (v / max) * (bottom - top);
    const svg = s("svg", { viewBox: `0 0 ${width} 240`, height: 240, role: "img", "aria-label": label });
    for (let v = 0; v <= max; v += step)
      svg.append(s("line", { x1: left, x2: right, y1: y(v), y2: y(v), class: "hair" }),
        s("text", { x: left - 8, y: y(v) + 4, "text-anchor": "end", class: "minor" }, v));
    const every = Math.ceil(rounds.length / (width / 34));
    rounds.forEach((r, i) => {
      if (i % every === 0) svg.append(s("text", { x: x(i), y: bottom + 20, "text-anchor": "middle", class: "minor" }, r.round));
    });
    svg.append(s("text", { x: right, y: bottom + 38, "text-anchor": "end", class: "minor" }, "Round"));
    const cursor = s("line", { y1: top, y2: bottom, class: "hair", visibility: "hidden" });
    svg.append(cursor);
    for (const { get, cls } of [...series].reverse())
      svg.append(s("polyline", { points: rounds.map((r, i) => `${x(i)},${y(get(r))}`).join(" "), class: `series ${cls}` }),
        ...rounds.map((r, i) => s("circle", { cx: x(i), cy: y(get(r)), r: 4.5, class: `dot ${cls}` })));
    const read = (event) => {
      const px = event.clientX - svg.getBoundingClientRect().left;
      const i = rounds.reduce((best, _, j) => (Math.abs(x(j) - px) < Math.abs(x(best) - px) ? j : best), 0);
      for (const end of ["x1", "x2"]) cursor.setAttribute(end, x(i));
      cursor.setAttribute("visibility", "visible");
      readout.textContent = describe(rounds[i]);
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
export const lineKey = (series) => h("p", { class: "key" },
  series.map(({ name, cls }) => h("span", { class: cls }, name)));

/** Right and wrong calls, one row of dots each. Rows are {name, calls} and a
    call is {round, right, text}, `right` null while it can't be scored. */
export function callChart({ rows, label, readout }) {
  const idle = readout.textContent;
  const all = rows.flatMap((row) => row.calls.map((call) => call.round));
  const [first, last] = [Math.min(...all), Math.max(...all)];
  const left = 12 + 7.5 * Math.max(...rows.map((row) => row.name.length));
  return h("div", null,
    h("p", { class: "key calls" }, h("span", null, "Right"), h("span", { class: "miss" }, "Wrong"),
      rows.some((row) => row.calls.some((c) => c.right === null)) && h("span", { class: "open" }, "Not decided yet")),
    readout,
    responsive((width) => {
      const step = Math.min(40, (width - left) / (last - first + 1));
      const r = Math.min(7, step / 2 - 1.5);
      const x = (round) => left + (round - first + 0.5) * step;
      const y = (i) => (i + 0.5) * ROW;
      const bottom = rows.length * ROW;
      const svg = s("svg", { viewBox: `0 0 ${width} ${bottom + 44}`, height: bottom + 44, role: "img", "aria-label": label });
      const dots = [];
      rows.forEach((row, i) => {
        svg.append(s("text", { x: 0, y: y(i) + 5 }, row.name));
        for (const call of row.calls) {
          const dot = s("circle", { cx: x(call.round), cy: y(i), r,
            class: `call ${call.right === null ? "open" : call.right ? "" : "miss"}` });
          dots.push({ dot, call, px: x(call.round), py: y(i) });
          svg.append(dot);
        }
      });
      const every = Math.ceil(26 / step);
      for (let n = first; n <= last; n += every)
        svg.append(s("text", { x: x(n), y: bottom + 16, "text-anchor": "middle", class: "minor" }, n));
      svg.append(s("text", { x: x(last) + step / 2, y: bottom + 36, "text-anchor": "end", class: "minor" }, "Round"));
      const clear = () => svg.querySelector(".at")?.classList.remove("at");
      const read = (event) => {
        const box = svg.getBoundingClientRect();
        const away = ({ px, py }) => Math.hypot(px - (event.clientX - box.left), py - (event.clientY - box.top));
        const near = dots.reduce((best, dot) => (away(dot) < away(best) ? dot : best));
        clear();
        near.dot.classList.add("at");
        readout.textContent = near.call.text;
      };
      svg.append(s("rect", { x: 0, y: 0, width, height: bottom, fill: "transparent", onpointermove: read, onpointerdown: read,
        onpointerleave: (e) => { if (e.pointerType === "mouse") { clear(); readout.textContent = idle; } } }));
      return svg;
    }));
}

/** Who came first in each round, and under it who each model said would. Rounds
    are backtest records; `models` are {key, name}. */
export function firstChart({ rounds, models, actual, entry, label, describe, readout }) {
  const idle = readout.textContent;
  const rows = [{ name: actual, code: (r) => r.actual_top1 },
    ...models.map(({ key, name }) => ({ name, code: (r) => r[`${key}_top1`], model: true }))];
  const left = 16 + 8 * Math.max(...rows.map((row) => row.name.length));
  const total = 44; // the column counting the right calls
  const [head, line] = [22, 36];
  const y = (i) => head + i * line + (i ? 8 : 0); // the result stands apart
  const bottom = y(rows.length - 1) + line;
  return responsive((width) => {
    const step = Math.min(56, (width - left - total) / rounds.length);
    const end = left + rounds.length * step;
    const svg = s("svg", { viewBox: `0 0 ${width} ${bottom + 2}`, height: bottom + 2, role: "img", "aria-label": label });
    const cursor = s("rect", { y: head - 2, width: step, height: bottom - head + 2, class: "column", visibility: "hidden" });
    svg.append(cursor,
      s("text", { x: 0, y: 14, class: "minor" }, "Round"),
      s("text", { x: end + total, y: 14, "text-anchor": "end", class: "minor" }, "Right"),
      s("line", { x1: 0, x2: end + total, y1: y(1) - 4, y2: y(1) - 4, class: "hair" }));
    rounds.forEach((r, i) => svg.append(s("text", { x: left + (i + 0.5) * step, y: 14, "text-anchor": "middle", class: "minor" }, r.round)));
    rows.forEach((row, i) => {
      svg.append(s("text", { x: 0, y: y(i) + 20 }, row.name));
      rounds.forEach((r, j) => {
        const code = row.code(r);
        const x = left + j * step;
        const right = row.model && code === r.actual_top1;
        svg.append(s("rect", { x: x + 2, y: y(i) + 2, width: step - 4, height: 28, class: right ? "tile right-call" : "tile" }),
          s("rect", { x: x + 5, y: y(i) + 25, width: step - 10, height: 3, style: { fill: color(entry(code)) } }),
          s("text", { x: x + step / 2, y: y(i) + 19, "text-anchor": "middle" }, code));
      });
      if (row.model) svg.append(s("text", { x: end + total, y: y(i) + 20, "text-anchor": "end" },
        `${rounds.filter((r) => row.code(r) === r.actual_top1).length}/${rounds.length}`));
    });
    const read = (event) => {
      const px = event.clientX - svg.getBoundingClientRect().left;
      const i = Math.floor((px - left) / step);
      if (i < 0 || i >= rounds.length) return;
      cursor.setAttribute("x", left + i * step);
      cursor.setAttribute("visibility", "visible");
      readout.textContent = describe(rounds[i]);
    };
    svg.append(s("rect", { x: 0, y: 0, width, height: bottom, fill: "transparent", onpointermove: read, onpointerdown: read,
      onpointerleave: (e) => {
        if (e.pointerType !== "mouse") return;
        cursor.setAttribute("visibility", "hidden");
        readout.textContent = idle;
      } }));
    return svg;
  }, left + total + rounds.length * 40);
}

// --- points --------------------------------------------------------------------

/** What a right prediction earns: a podium driver in the right place, one in
    the wrong place, and a right pole, sprint winner, fastest lap or first
    retirement. The first two repeat podium_points in predict_race.py. */
export const POINTS = { exact: 15, misplaced: 5, call: 10 };
export const MOST_PODIUM = 3 * POINTS.exact;
export const podiumPoints = (picks, actual) => picks.reduce((sum, code, i) =>
  sum + (actual[i] === code ? POINTS.exact : actual.includes(code) ? POINTS.misplaced : 0), 0);
export const total = (rounds, get) => rounds.reduce((sum, r) => sum + get(r), 0);

/** The colour class of the nth compared model. */
export const SHADES = ["", "alt", "alt2"];

/** The columns of a podium points chart, from the backtest's `*_points` and
    `*_podium` (drivers right, whatever their place): the chosen model's split
    by rule, or one column per compared model. */
export function podiumBars(lane, compare) {
  if (compare) return compare.map(({ key, name }, i) => [{ name, cls: SHADES[i], get: (r) => r[`${key}_points`] }]);
  const { exact, misplaced } = POINTS;
  const right = (r) => (r[`${lane}_points`] - misplaced * r[`${lane}_podium`]) / (exact - misplaced);
  return [[{ name: "Right place", cls: "", get: (r) => exact * right(r) },
    { name: "Wrong place", cls: "faded", get: (r) => misplaced * (r[`${lane}_podium`] - right(r)) }]];
}

/** Points per round as columns. `bars` holds the columns drawn side by side,
    each a list of the {name, cls, get} parts stacked in it; `most` is the
    highest score there is, so the height shows how close a round came. */
export function pointsChart({ rounds, bars, most, label, describe, readout, tick = (r) => r.round, axis = "Round" }) {
  const idle = readout.textContent;
  const parts = bars.flat();
  return h("div", null,
    parts.length > 1 && h("p", { class: "key blocks" }, parts.map(({ name, cls }) => h("span", { class: cls }, name))),
    readout,
    responsive((width) => {
      const step = [5, 10, 15].find((n) => most % n === 0 && most / n <= 5) ?? 20;
      const max = Math.ceil(most / step) * step;
      const [left, right, top, bottom] = [32, width - 4, 10, 200];
      const slot = (right - left) / rounds.length;
      const y = (v) => bottom - (v / max) * (bottom - top);
      const thick = Math.min(28, (0.76 * slot) / bars.length);
      const middle = (i) => left + (i + 0.5) * slot;
      const svg = s("svg", { viewBox: `0 0 ${width} 240`, height: 240, role: "img", "aria-label": label });
      for (let v = 0; v <= max; v += step)
        svg.append(s("line", { x1: left, x2: right, y1: y(v), y2: y(v), class: "hair" }),
          s("text", { x: left - 8, y: y(v) + 4, "text-anchor": "end", class: "minor" }, v));
      const every = Math.ceil((axis === "Round" ? 26 : 40) / slot);
      const groups = rounds.map((r, i) => {
        if (i % every === 0) svg.append(s("text", { x: middle(i), y: bottom + 20, "text-anchor": "middle", class: "minor" }, tick(r)));
        const group = s("g", { class: "column" });
        bars.forEach((stack, j) => {
          const x = middle(i) + (j - bars.length / 2) * thick;
          let sum = 0;
          for (const { cls, get } of stack) {
            const value = get(r);
            if (value <= 0) continue;
            // a gap above whatever is below it
            group.append(s("rect", { x: x + 1, width: Math.max(1, thick - 2), y: y(sum + value),
              height: Math.max(1, y(sum) - y(sum + value) - (sum ? 2 : 0)), rx: 1.5, class: `bar ${cls}` }));
            sum += value;
          }
        });
        svg.append(group);
        return group;
      });
      svg.append(s("text", { x: left + rounds.length * slot, y: bottom + 38, "text-anchor": "end", class: "minor" }, axis));
      const clear = () => {
        svg.classList.remove("reading");
        svg.querySelector(".at")?.classList.remove("at");
      };
      const read = (event) => {
        const px = event.clientX - svg.getBoundingClientRect().left;
        const i = Math.min(rounds.length - 1, Math.max(0, Math.floor((px - left) / slot)));
        clear();
        svg.classList.add("reading");
        groups[i].classList.add("at");
        readout.textContent = describe(rounds[i]);
      };
      svg.append(s("rect", { x: 0, y: 0, width, height: 240, fill: "transparent", onpointermove: read, onpointerdown: read,
        onpointerleave: (e) => { if (e.pointerType === "mouse") { clear(); readout.textContent = idle; } } }));
      return svg;
    }, bars.length > 1 && rounds.length > 10 ? 500 : 0));
}

/** The points of one kind of call added up over the season. Series are
    {name, cls, hit}, where `hit` tells whether a round's call was right. */
export function callPointsChart({ rounds, series, label, readout }) {
  const sums = series.map(() => 0);
  const running = rounds.map((r) => ({ round: r.round, event: r.event,
    sums: series.map(({ hit }, i) => (sums[i] += hit(r) ? POINTS.call : 0)) }));
  const lines = series.map(({ name, cls }, i) => ({ name, cls, get: (r) => r.sums[i] }));
  return h("div", null, series.length > 1 && lineKey(lines), readout,
    lineChart({ rounds: running, series: lines, label, readout,
      describe: (r) => `After round ${r.round}, ${r.event}: ${series.map(({ name }, i) => `${name.toLowerCase()} ${r.sums[i]}`).join(", ")}.` }));
}

export const rulesLink = () => h("a", { href: "points.html" }, "All the points rules");

// --- what the models look at -----------------------------------------------------

/** One list of bars per trained model; `lists` maps its heading (empty for a
    page with a single model) to its features. */
export function importance(lists, about, digits = 2) {
  const top = Math.max(...Object.values(lists).flatMap((list) => list.map((f) => f.importance)), 1e-9);
  const bars = (list) => h("dl", { class: "bars" }, list.flatMap((f) => [
    h("dt", null, FEATURES[f.feature] ?? f.feature),
    h("dd", null, h("i", { style: { width: `${(75 * Math.max(0, f.importance)) / top}%` } }), f.importance.toFixed(digits)),
  ]));
  return h("section", null, h("h2", null, `What the model${Object.keys(lists).length > 1 ? "s look" : " looks"} at`),
    h("p", null, about),
    h("div", { class: "pair" }, Object.entries(lists).map(([name, list]) =>
      h("div", null, name && h("h3", null, name), bars(list.slice(0, 8)),
        list.length > 8 && h("details", null, h("summary", null, `${list.length - 8} smaller influences`), bars(list.slice(8)))))));
}

// --- page ------------------------------------------------------------------------

/** The models to draw together, or null while the reader is looking at one.
    The championship's current pace is the rule to beat, not a model. */
export function compared(models, lanes, state) {
  const keys = lanes.filter((key) => key !== "baseline");
  return state.all && keys.length > 1 ? keys.map((key) => ({ key, name: models[key].name })) : null;
}

export function modelSwitch(models, lanes, state, comparable = true) {
  return lanes.length > 1 && h("fieldset", { class: "switch" }, h("legend", null, "Model"),
    h("div", null, lanes.map((m) =>
      h("label", null, h("input", { type: "radio", name: "model", value: m, checked: m === state.lane,
        onchange: () => { state.pick(m); } }), models[m].name))),
    comparable && h("label", { class: "compare" }, h("input", { type: "checkbox", id: "compare", checked: state.all,
      onchange: (e) => { state.compare(e.target.checked); } }), "Show all models on the graphs"),
    h("span", { class: "quiet" }, models[state.lane].about));
}

/** The same switch for choices that are pages of their own. */
export function linkSwitch(label, items, about) {
  return h("nav", { class: "switch", "aria-label": label }, about && h("span", null, label),
    h("div", null, items.map(({ name, href, here }) => h("a", { href, "aria-current": here && "page" }, name))),
    about && h("span", { class: "quiet" }, about));
}

/** Whether a race or qualifying model learned from the previous season too. */
export const withPrevious = (data) => data.training.seasons[0] < data.season;

/** A sentence naming the backtest rounds that learned from the previous
    season too although the page's own model did not: the season's first
    rounds, which had too few rounds before them. Empty when there are none. */
export function earlyRounds(data, rounds, word) {
  if (data.training?.seasons && withPrevious(data)) return "";
  const early = rounds.filter((r) => r.with_previous).map((r) => r.round);
  if (!early.length) return "";
  const many = early.length > 1;
  return ` ${many ? "Rounds" : "Round"} ${early.join(", ")} also learned from ${data.season - 1}, `
    + `since this season had too few ${word} before ${many ? "them" : "it"}.`;
}

/** What a race or qualifying model learned from, for the footer. */
export const trainedOn = ({ train_rounds: rounds, seasons }, word) =>
  `Trained on ${plural(rounds, word)} from ${seasons.join(" and ")}.`;

/** The season opener has no form to go by, and maybe no entry list. */
export const openerNotice = (data) => data.round === 1 && h("p", { class: "notice" },
  `This is the first round of ${data.season}, so there is no form to go by and the models learned from ${data.season - 1} only.`,
  data.training.entrants_assumed && ` The entry list isn't published yet: the drivers and teams are those of the last ${data.season - 1} race.`);

export function footer(index, trained) {
  const updated = new Date(index.generated_at);
  return h("footer", null, `Updated ${updated.toLocaleString(undefined, { dateStyle: "long", timeStyle: "short" })}. `
    + `${trained} An unofficial fan project, not associated with Formula 1.`);
}

/** The top of a page, drawn as track up to the kerb. */
export const asphalt = (...content) => h("div", { class: "asphalt" }, content);

/** Fills the page, keeping the reader's place when they switch something. */
export function show(title, ...content) {
  document.title = title;
  const main = document.getElementById("main");
  main.replaceChildren();
  build(main, null, content);
  main.removeAttribute("aria-busy");
}

async function load(path) {
  const response = await fetch(`data/${path}`);
  if (!response.ok) throw new Error(`${path}: HTTP ${response.status}`);
  const data = await response.json();
  if (data.schema_version !== SCHEMA) throw new Error(`${path}: schema ${data.schema_version}, expected ${SCHEMA}`);
  return data;
}

const raceId = (entry) => `${entry.season}-${String(entry.round).padStart(2, "0")}`;

/** The predictions of a pipeline as its index lists them. `group` is the
    index field that splits them (championship, milestone), if any. */
export async function openIndex(folder, group) {
  const query = new URLSearchParams(location.search);
  const current = await load(`${folder}/index.json`);
  // the previous season is only loaded for a reader who asks for it
  const asked = query.get("race")?.split("-")[0] ?? query.get("season");
  const archived = Boolean(current.previous) && asked === String(current.previous);
  const base = archived ? `previous/${folder}` : folder;
  const index = archived ? await load(`${base}/index.json`) : current;
  const named = (which, value) => (group ? index[which]?.[value] : index[which]) ?? null;
  const entries = (value) => index.races.filter((r) => !group || r[group] === value);
  return {
    index, query, entries,
    /** What a link needs to stay in the season shown. */
    season: archived ? { season: index.season } : {},
    /** The race asked for in the address, else the next one, else the latest. */
    choose(value) {
      const list = entries(value);
      // only a file the index lists is ever fetched
      return list.find((r) => raceId(r) === query.get("race"))?.file
        ?? named("next", value) ?? named("latest", value) ?? list.at(-1)?.file ?? null;
    },
    load: (file) => load(`${base}/${file}`),
    /** The race's file for the training seasons and the retirement odds in
        the address, else `file`, the default for that race. */
    trained(file) {
      const { seasons = {}, no_odds } = index.races.find((r) => r.file === file);
      const choice = seasons[query.get("seasons")] ? query.get("seasons")
        : Object.keys(seasons).find((key) => seasons[key] === file);
      return (query.get("odds") === "off" ? no_odds?.[choice] : null) ?? seasons[choice] ?? file;
    },
    /** The choice between them, where a race has both. */
    seasonSwitch(file, data) {
      const files = index.races.find((r) => r.file === file).seasons ?? {};
      if (Object.keys(files).length < 2) return null;
      const both = withPrevious(data);
      const href = (choice) => {
        const next = new URLSearchParams(query);
        next.set("seasons", choice);
        return `?${next}`;
      };
      return linkSwitch("Trained on", [
        { name: `${index.season} only`, href: href("one"), here: !both },
        { name: `${index.season - 1} and ${index.season}`, href: href("both"), here: both }],
      `The usual choice for this round is ${files.one === file ? "one season" : "both seasons"}.`);
    },
    /** The race with or without retirement odds, where both exist. */
    oddsSwitch(file, data) {
      if (!index.races.find((r) => r.file === file).no_odds) return null;
      const href = (off) => {
        const next = new URLSearchParams(query);
        off ? next.set("odds", "off") : next.delete("odds");
        return `?${next}`;
      };
      return linkSwitch("Retirement odds", [
        { name: "On", href: href(false), here: data.retirement_odds },
        { name: "Off", href: href(true), here: !data.retirement_odds }],
      data.retirement_odds
        ? "The order is each driver's average finish over simulated races in which cars can retire."
        : "The order takes no account of cars that may retire.");
    },
    /** Whether `file` is the latest one while there is no next one to show. */
    isLast: (value, file) => !archived && file === named("latest", value) && !named("next", value),
    /** The choice of season and race in the page header, newest first. */
    picker(value, file, label = "Race") {
      const list = entries(value).sort((a, b) => b.season - a.season || b.round - a.round);
      const at = list.findIndex((r) => r.file === file);
      const href = (r) => {
        const next = new URLSearchParams(query);
        next.set("race", raceId(r));
        next.delete("season"); // the race says it
        return `?${next}`;
      };
      const years = [current.season, current.previous].filter(Boolean);
      const seasons = years.length > 1 && [
        h("label", { for: "season-choice" }, "Season"),
        h("select", { id: "season-choice", class: "year", autocomplete: "off", onchange: (e) => {
          const next = new URLSearchParams(query);
          next.delete("race");
          next.delete("season");
          if (Number(e.target.value) !== current.season) next.set("season", e.target.value);
          location.search = `?${next}`;
        } }, years.map((year) => h("option", { value: year, selected: year === index.season }, year)))];
      const step = (r, text, sign) => (r
        ? h("a", { class: "step", href: href(r), "aria-label": `${text}: ${r.event}`, title: r.event }, sign)
        : h("span", { class: "step", "aria-hidden": "true" }, sign));
      document.getElementById("races").replaceChildren(...[seasons || [], list.length < 2 ? [] : h("span", { class: "races" },
        h("label", { for: "race-choice" }, label),
        step(list[at + 1], "Previous race", "‹"),
        // off: the browser must not restore an old choice on the way back
        h("select", { id: "race-choice", autocomplete: "off",
          onchange: (e) => { location.search = href(list[e.target.selectedIndex]); } },
        list.map((r) => h("option", { selected: r.file === file }, `${r.round}. ${r.event}`
          + (r.file === named("next", value) ? " (next)" : !archived && r.file === named("latest", value) ? " (latest)" : "")))),
        step(list[at - 1], "Next race", "›"))].flat());
    },
  };
}

/** The start of a season, before there is anything to predict from. */
export function tooEarly({ index, picker }, title) {
  picker(null, null);
  show(`${title}: F1 predictions`, asphalt(h("h1", null, title),
    h("p", null, `There is no ${index.season} prediction yet. The models first need some of this season's races to learn from. `
      + `Predictions start by round ${index.first_round}.`)), footer(index, ""));
}

/** The chosen model, kept in the address; `render` redraws the page. */
export function modelState(query, models, data, render) {
  data.lanes = Object.keys(models).filter((m) => data.lanes.includes(m)); // one order everywhere
  const wanted = query.get("model");
  const preferred = data.recommended_lane ?? "blend";
  const redraw = (selector) => {
    history.replaceState(null, "", `?${query}`);
    const scroll = scrollY;
    render();
    document.querySelector(selector).focus({ preventScroll: true });
    scrollTo(0, scroll);
  };
  const state = {
    all: query.get("compare") === "all",
    compare(on) {
      state.all = on;
      on ? query.set("compare", "all") : query.delete("compare");
      redraw("#compare");
    },
    lane: data.lanes.includes(wanted) ? wanted : data.lanes.includes(preferred) ? preferred : data.lanes[0],
    pick(lane) {
      state.lane = lane;
      query.set("model", lane);
      redraw(`input[value="${lane}"]`);
    },
  };
  return state;
}

export function start(page) {
  page().catch((error) => {
    console.error(error);
    const box = document.getElementById("main");
    box.removeAttribute("aria-busy");
    box.replaceChildren(asphalt(h("p", { class: "message", role: "alert" },
      "The prediction couldn't be loaded. Reload the page to try again.")));
  });
}
