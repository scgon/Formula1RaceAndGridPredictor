// The best fantasy team for a budget. The same search as optimize_team in
// pipelines/predict_fantasy.py: five drivers, two constructors, and the best
// driver's points counted twice.

/** Assets are {name, price, points}. Returns up to `count` teams, best first,
    or an empty list when nothing fits the budget. */
export function bestTeams(drivers, constructors, budget, count = 5) {
  // whole cents and hundredths, so sums compare exactly
  const cents = (v) => Math.round(v * 100);
  const D = drivers.map((d) => ({ asset: d, price: cents(d.price), points: cents(d.points) }));
  const C = constructors.map((c) => ({ asset: c, price: cents(c.price), points: cents(c.points) }));
  const cap = cents(budget);
  const pairs = [];
  for (let i = 0; i < C.length; i++)
    for (let j = i + 1; j < C.length; j++)
      pairs.push({ cost: C[i].price + C[j].price, points: C[i].points + C[j].points, picks: [C[i], C[j]] });
  pairs.sort((a, b) => a.cost - b.cost);

  const best = [];
  const better = (points, cost, other) => points > other.points || (points === other.points && cost < other.cost);
  const five = [];
  const visit = (from, cost, points, top) => {
    if (five.length === 5) {
      for (const pair of pairs) {
        const total = cost + pair.cost;
        if (total > cap) break;
        const score = points + top.points + pair.points;
        if (best.length === count && !better(score, total, best[count - 1])) continue;
        const team = { points: score, cost: total, drivers: [...five], constructors: pair.picks, drs: top };
        const at = best.findIndex((other) => better(score, total, other));
        best.splice(at < 0 ? best.length : at, 0, team);
        if (best.length > count) best.pop();
      }
      return;
    }
    for (let i = from; i < D.length; i++) {
      five.push(D[i]);
      visit(i + 1, cost + D[i].price, points + D[i].points, top && top.points >= D[i].points ? top : D[i]);
      five.pop();
    }
  };
  visit(0, 0, 0, null);
  return best.map((team) => ({
    drivers: team.drivers.map((d) => d.asset), constructors: team.constructors.map((c) => c.asset),
    drs: team.drs.asset, cost: team.cost / 100, points: team.points / 100,
  }));
}

/** The least a full team can cost. */
export function cheapestTeam(drivers, constructors) {
  const lowest = (list, n) => list.map((a) => Math.round(a.price * 100)).sort((a, b) => a - b).slice(0, n)
    .reduce((sum, price) => sum + price, 0);
  return (lowest(drivers, 5) + lowest(constructors, 2)) / 100;
}
