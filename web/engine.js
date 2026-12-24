/* The same kitchen model as kitchen/*.py, small enough to run in a phone browser.
   Search: schedule backwards from "serve" so every step sits as late as it can, then improve the
   order of the blocks by local search. tests: web/parity.js compares it with CP-SAT. */
(function (root) {
  function build(R, menu) {
    const T = [], ix = {};
    menu.forEach((d) => R[d].steps.forEach((s) => {
      const k = d + "." + s.id; ix[k] = T.length;
      T.push({ key: k, dish: d, sid: s.id, dur: s.dur, h: s.hands, b: s.burner, o: s.oven, temp: s.temp,
        after: s.after.map((a) => ix[d + "." + a]), nowait: s.nowait, name: s.name });
    }));
    return T;
  }
  function blocks(T) {
    const head = [], off = [], B = [], at = {};
    T.forEach((t, i) => {
      if (t.nowait) { const a = t.after[0]; head[i] = head[a]; off[i] = off[a] + T[a].dur; }
      else { head[i] = i; off[i] = 0; at[i] = B.length; B.push({ items: [], len: 0, pred: [], succ: [] }); }
      const b = B[at[head[i]]]; b.items.push([i, off[i]]); b.len = Math.max(b.len, off[i] + t.dur); t.block = at[head[i]]; t.off = off[i];
    });
    T.forEach((t) => { if (!t.nowait) t.after.forEach((a) => { B[t.block].pred.push(a); B[T[a].block].succ.push([a, t.block]); }); });
    return B;
  }
  const H = 700;
  function grid() { return { h: new Int8Array(H), b: new Int8Array(H), v: new Int8Array(H), t: new Int16Array(H) }; }
  function fits(T, items, s, U, K) {
    for (const [i, o] of items) { const t = T[i];
      if (!(t.h || t.b || t.o)) continue;
      for (let m = s + o, e = m + t.dur; m < e; m++)
        if (U.h[m] + t.h > K.cooks || U.b[m] + t.b > K.burners || (t.o && (U.v[m] + 1 > K.shelves || (U.v[m] && U.t[m] !== t.temp)))) return false; }
    return true;
  }
  function book(T, items, s, U, S) {
    for (const [i, o] of items) { const t = T[i]; S[i] = s + o;
      for (let m = s + o, e = m + t.dur; m < e; m++) { U.h[m] += t.h; U.b[m] += t.b; if (t.o) { U.v[m]++; U.t[m] = t.temp; } } }
  }
  function forward(T, B, order, K, serial) {
    const U = grid(), S = [];
    for (const d of order) {
      const base = serial ? S.reduce((a, s, i) => Math.max(a, s + T[i].dur), 0) : 0;
      B.forEach((b) => { if (T[b.items[0][0]].dish !== d) return;
        let s = Math.max(base, ...b.pred.map((a) => S[a] + T[a].dur)); while (!fits(T, b.items, s, U, K)) s++;
        book(T, b.items, s, U, S); });
    }
    return S;
  }
  /* prio: one number per block, higher = nearer to serving time */
  function backward(T, B, prio, K) {
    const U = grid(), S = [], left = B.map((b) => b.succ.length), done = [], END = H;
    for (let n = 0; n < B.length; n++) {
      let p = -1; for (let i = 0; i < B.length; i++) if (!done[i] && !left[i] && (p < 0 || prio[i] > prio[p])) p = i;
      const b = B[p]; let s = END - b.len;
      for (const [a, sb] of b.succ) s = Math.min(s, S[B[sb].items[0][0]] - T[a].off - T[a].dur);
      while (!fits(T, b.items, s, U, K)) s--;
      book(T, b.items, s, U, S); done[p] = true;
      b.pred.forEach((a) => left[T[a].block]--);
    }
    const t0 = Math.min(...S); return S.map((s) => s - t0);
  }
  function countBack(T, B, order, K) {
    const U = grid(), S = [];
    for (const d of order) for (let p = B.length - 1; p >= 0; p--) {
      const b = B[p]; if (T[b.items[0][0]].dish !== d) continue;
      let s = H - b.len; for (const [a, sb] of b.succ) s = Math.min(s, S[B[sb].items[0][0]] - T[a].off - T[a].dur);
      while (!fits(T, b.items, s, U, K)) s--; book(T, b.items, s, U, S);
    }
    const t0 = Math.min(...S); return S.map((s) => s - t0);
  }
  function score(R, T, S) {
    let serve = 0, t0 = 1e9; const ready = {};
    T.forEach((t, i) => { const e = S[i] + t.dur; serve = Math.max(serve, e); t0 = Math.min(t0, S[i]); ready[t.dish] = Math.max(ready[t.dish] || 0, e); });
    let cold = 0, worst = 0; const waits = {};
    for (const d in ready) if (R[d].hot) { waits[d] = serve - ready[d]; cold += waits[d]; worst = Math.max(worst, waits[d]); }
    return { window: serve - t0, cold, worst, waits, cost: (serve - t0) * 10000 + cold };
  }
  function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function length(R, d) { const e = {}; let m = 0; R[d].steps.forEach((s) => { e[s.id] = Math.max(0, ...s.after.map((a) => e[a])) + s.dur; m = Math.max(m, e[s.id]); }); return m; }
  function plan(R, menu, K, iters) {
    const T = build(R, menu), B = blocks(T), n = B.length, r = rng(11);
    let best = null, bestC = 1e18; const restarts = 8, each = Math.ceil((iters || 12000) / restarts);
    for (let q = 0; q < restarts; q++) {
      let P = B.map(() => r()), c = score(R, T, backward(T, B, P, K)).cost;
      for (let i = 0; i < each; i++) {
        const Q = P.slice(), a = Math.floor(r() * n);
        if (r() < 0.5) { const b = Math.floor(r() * n), x = Q[a]; Q[a] = Q[b]; Q[b] = x; } else Q[a] = r();
        const S = backward(T, B, Q, K), v = score(R, T, S).cost;
        if (v <= c || r() < 0.01) { P = Q; c = v; }
        if (v < bestC) { bestC = v; best = S; }
      }
    }
    return { tasks: T, start: best, ...score(R, T, best) };
  }
  function rule(R, menu, K, name) {
    const T = build(R, menu), B = blocks(T);
    const order = name === "longest_first" || name === "count_back" ? menu.slice().sort((a, b) => length(R, b) - length(R, a)) : menu;
    const S = name === "count_back" ? countBack(T, B, order, K) : forward(T, B, order, K, name === "one_at_a_time");
    return { tasks: T, start: S, ...score(R, T, S) };
  }
  function lanes(T, S, attr) {
    const free = [], out = {};
    T.map((t, i) => i).filter((i) => T[i][attr]).sort((a, b) => S[a] - S[b]).forEach((i) => {
      let j = free.findIndex((f) => f <= S[i]); if (j < 0) j = free.push(0) - 1; free[j] = S[i] + T[i].dur; out[i] = j; });
    return out;
  }
  const E = { build, plan, rule, lanes, score };
  if (typeof module !== "undefined") module.exports = E; else root.Engine = E;
})(this);
