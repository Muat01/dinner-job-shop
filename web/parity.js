/* Compare the browser engine with the CP-SAT optimum: every menu in the baseline kitchen, a tenth of the
   menus in the other four. `node web/parity.js 25` is the quick version CI runs. */
const fs = require("fs"), path = require("path"), E = require("./engine.js");
const root = path.join(__dirname, ".."), R = JSON.parse(fs.readFileSync(root + "/kitchen/recipes.json", "utf8"));
const KS = { "baseline": { cooks: 1, burners: 2, shelves: 2 }, "second cook": { cooks: 2, burners: 2, shelves: 2 },
  "third burner": { cooks: 1, burners: 3, shelves: 2 }, "one burner only": { cooks: 1, burners: 1, shelves: 2 }, "one oven shelf only": { cooks: 1, burners: 2, shelves: 1 } };
const step = +(process.argv[2] || 1), bad = [];
let n = 0, same = 0, sameW = 0, better = 0, ruleBad = 0, maxGap = 0;
fs.readFileSync(root + "/results/menus.csv", "utf8").trim().split(/\r?\n/).slice(1).forEach((l, i) => {
  const [, menu, kn, method, w, c] = l.split(","), M = menu.split("+");
  if (method !== "optimal") { const q = E.rule(R, M, KS[kn], method); if (q.window !== +w || q.cold !== +c) ruleBad++; return; }
  if (kn === 'baseline' ? i % step : i % (10 * step)) return;
  const p = E.plan(R, M, KS[kn]); n++;
  if (p.window === +w) sameW++; maxGap = Math.max(maxGap, p.window - w);
  if (p.window === +w && p.cold === +c) same++; else { if (p.window < +w || (p.window === +w && p.cold < +c)) better++; bad.push([kn, menu, p.window, +w, p.cold, +c]); }
});
const out = { plans: n, same_window: sameW, same_window_and_cold: same, max_window_gap_min: maxGap, better_than_optimal: better, rule_mismatches: ruleBad };
console.log(out, bad.slice(0, 5));
if (step === 1) fs.writeFileSync(root + "/results/browser_engine.json", JSON.stringify(out, null, 1));
process.exit(better || ruleBad || sameW / n < 0.98 ? 1 : 0);
