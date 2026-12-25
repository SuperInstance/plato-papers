// Go and see: five results from the papers, running in your browser.
// The arithmetic comes first and has no page in it, so that test/ can run it too.

export const PHI = (1 + 5 ** 0.5) / 2;

/* ---------- the helm: what bearings tell (papers 5, 7, 8) ---------- */

export const SIGMA = (0.2 * Math.PI) / 180; // noise of one bearing
export const PUSH = 0.05; // m/s^2
export const STEP = 0.5; // seconds between looks
export const LENGTH = 120;
const SELF = [4, 0];
const OTHER = { at: [1350, 260], speed: [-2, -6] };

export const other = (t) => [OTHER.at[0] + t * OTHER.speed[0], OTHER.at[1] + t * OTHER.speed[1]];
const home = (t) => [t * SELF[0], t * SELF[1]];

function solve(M, b) {
  const n = b.length, A = M.map((r, i) => [...r, b[i]]);
  for (let i = 0; i < n; i++) {
    let p = i;
    for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k;
    [A[i], A[p]] = [A[p], A[i]];
    if (Math.abs(A[i][i]) < 1e-300) return null;
    for (let k = 0; k < n; k++) if (k !== i) {
      const f = A[k][i] / A[i][i];
      for (let j = i; j <= n; j++) A[k][j] -= f * A[i][j];
    }
  }
  return A.map((r, i) => r[n] / r[i]);
}

export function voyage() {
  const looks = []; // {t, own, r}
  let own = [0, 0], across = 0, speed = 0;
  return {
    looks,
    get own() { return own; },
    get time() { return looks.length ? looks.at(-1).t : 0; },
    // push: -1, 0 or 1 across the course; or a function of time that gives our place outright
    look(push) {
      const t = looks.length * STEP;
      if (typeof push === 'function') own = push(t);
      else {
        if (looks.length) { across += speed * STEP + (push * PUSH * STEP ** 2) / 2; speed += push * PUSH * STEP; }
        own = [home(t)[0], across];
      }
      const p = other(t);
      looks.push({ t, own, r: [p[0] - own[0], p[1] - own[1]] });
    },
    // least possible relative error of the distance now, nothing assumed about the other but a steady course
    error() {
      if (looks.length < 5) return Infinity;
      const T = this.time, R = Math.hypot(...looks[0].r);
      const M = [0, 1, 2, 3].map(() => [0, 0, 0, 0]);
      for (const { t, r } of looks) {
        const q = (r[0] ** 2 + r[1] ** 2) / R, s = t / T;
        const j = [-r[1] / q, r[0] / q, (-r[1] / q) * s, (r[0] / q) * s];
        for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) M[a][b] += (j[a] * j[b]) / SIGMA ** 2;
      }
      const r = looks.at(-1).r, d = Math.hypot(...r);
      const g = [r[0] / d, r[1] / d, r[0] / d, r[1] / d].map((v) => (v * R) / d);
      const x = solve(M, g);
      if (!x) return Infinity;
      const v = x.reduce((s, xi, i) => s + xi * g[i], 0);
      return v > 0 && v < 1e6 ? Math.sqrt(v) : Infinity;
    },
    // how many sigmas the other has, at best, for saying that we left our course
    shows() {
      if (looks.length < 5) return 0;
      const T = this.time, p0 = looks[0].r, R = Math.hypot(...p0), e = [p0[0] / R, p0[1] / R], f = [-e[1], e[0]];
      const w = [(OTHER.speed[0] - SELF[0]) * T, (OTHER.speed[1] - SELF[1]) * T];
      let x = [0, (w[0] * e[0] + w[1] * e[1]) / R, (w[0] * f[0] + w[1] * f[1]) / R], left = 0;
      for (let round = 0; round < 12; round++) {
        const M = [0, 1, 2].map(() => [0, 0, 0]), b = [0, 0, 0];
        left = 0;
        for (const { t, r } of looks) {
          const s = t / T, u = 1 + s * x[1], v = x[0] + s * x[2]; // in the axes e, f, distances in R
          const ru = (r[0] * e[0] + r[1] * e[1]) / R, rv = (r[0] * f[0] + r[1] * f[1]) / R;
          const miss = Math.atan2(u * rv - v * ru, u * ru + v * rv), q = u * u + v * v;
          const j = [u / q, (-v * s) / q, (u * s) / q];
          left += miss ** 2;
          for (let a = 0; a < 3; a++) { b[a] += j[a] * miss; for (let c = 0; c < 3; c++) M[a][c] += j[a] * j[c]; }
        }
        for (let a = 0; a < 3; a++) M[a][a] *= 1 + 1e-9;
        const dx = solve(M, b);
        if (!dx) break;
        x = x.map((v, i) => v + dx[i]);
        if (Math.max(...dx.map(Math.abs)) < 1e-12) break;
      }
      return Math.sqrt(left) / SIGMA;
    },
  };
}

// Slides along the lines of sight of a steady course: a lot of engine, and nothing learned.
export function weave(t) {
  const p = other(t), h = home(t), k = 1 + 0.13 * Math.sin((2 * Math.PI * t) / 48);
  return [p[0] - k * (p[0] - h[0]), p[1] - k * (p[1] - h[1])];
}

export const PLANS = {
  steady: () => 0,
  hold: () => 1,
  reverse: (t) => (t <= LENGTH / 2 ? 1 : -1),
  weave,
};

/* ---------- cell addresses in whole numbers (paper 2) ---------- */

const add = (x, y) => [x[0] + y[0], x[1] + y[1]];
const sub = (x, y) => [x[0] - y[0], x[1] - y[1]];
const mul = (x, y) => [x[0] * y[0] + x[1] * y[1], x[0] * y[1] + x[1] * y[0] + x[1] * y[1]];
const neg = ([a, b]) => {
  const t = 2n * a + b;
  if (t >= 0n && b >= 0n) return false;
  if (t <= 0n && b <= 0n) return true;
  return t * t > 5n * b * b === t < 0n;
};

export function cellMaker(cells) {
  const big = (v, k) => v.map(([a, b]) => [BigInt(a * k), BigInt(b * k)]);
  const X = (u, v) => [sub(mul(u[1], v[2]), mul(u[2], v[1])), sub(mul(u[2], v[0]), mul(u[0], v[2])), sub(mul(u[0], v[1]), mul(u[1], v[0]))];
  const corners = cells.triangles.map(([i, j, k]) => [big(cells.peaks[i], 10), big(cells.corners[j], 11), big(cells.corners[k], 11)]);
  const rows = corners.map(([p, q, r]) => [X(q, r), X(r, p), X(p, q)]);
  const real = (v) => v.map(([a, b]) => Number(a) + Number(b) * PHI);
  const solid = corners.map((t) => t.map(real));
  let most = 0;
  const flat = rows.map((t) => t.map((r) => real(r).map((v) => (most = Math.max(most, Math.abs(v)), v))));

  function exact(d, level) {
    let face = 0, w;
    for (; face < rows.length; face++) {
      w = rows[face].map((r) => r.reduce((s, c, i) => add(s, [c[0] * d[i], c[1] * d[i]]), [0n, 0n]));
      if (!w.some(neg)) break;
    }
    const S = add(add(w[0], w[1]), w[2]), digits = [];
    for (let n = 0; n < level; n++) {
      const two = w.map((x) => add(x, x));
      let c = two.findIndex((x) => !neg(sub(x, S)));
      if (c < 0) { c = 3; w = two.map((x) => sub(S, x)); } else { w = two; w[c] = sub(w[c], S); }
      digits.push(c);
    }
    return { face, digits, address: (BigInt(level) << 59n) + digits.reduce((s, c) => (s << 2n) | BigInt(c), BigInt(face)) };
  }

  // The same rule in 32-bit numbers. `habit` is the order in which a machine adds three products.
  const F = Math.fround, f32 = flat.map((t) => t.map((r) => r.map((v) => F(v / most))));
  function machine(d, level, habit) {
    const sum = (a, b, c) => (habit ? F(a + F(b + c)) : F(F(a + b) + c));
    let face = -1, w, best = -Infinity, key = '';
    for (let i = 0; i < f32.length; i++) {
      const v = f32[i].map((r) => sum(F(r[0] * F(d[0])), F(r[1] * F(d[1])), F(r[2] * F(d[2]))));
      const low = Math.min(...v);
      if (low >= 0) { face = i; w = v; break; }
      if (low > best) { best = low; face = i; w = v; }
    }
    const S = sum(...w);
    key = `${face}:`;
    for (let n = 0; n < level; n++) {
      const two = w.map((x) => F(x * 2));
      const c = two.findIndex((x) => x >= S);
      if (c < 0) { w = two.map((x) => F(S - x)); key += 3; } else { w = two; w[c] = F(w[c] - S); key += c; }
    }
    return key;
  }

  // the corners of a cell, for drawing
  function outline(face, digits) {
    let t = solid[face];
    const mid = (a, b) => a.map((v, i) => (v + b[i]) / 2);
    const all = [t];
    for (const c of digits) {
      const m = [mid(t[1], t[2]), mid(t[2], t[0]), mid(t[0], t[1])];
      t = c === 3 ? m : t.map((p, i) => (i === c ? p : m[3 - i - c]));
      all.push(t);
    }
    return all;
  }
  return { exact, machine, outline, solid };
}

/* ---------- zoom (paper 4) ---------- */

const orbit = (() => {
  const re = [0], im = [0];
  let x = 0, y = 0;
  for (let i = 0; i < 700; i++) { [x, y] = [x * x - y * y, 2 * x * y + 1]; re.push(x); im.push(y); }
  return [Float32Array.from(re), Float32Array.from(im)];
})();

export function zoom(width, n, how) {
  const steps = Math.round(60 + 4 * -Math.log10(width)), out = new Int16Array(n * n), F = Math.fround, [Zx, Zy] = orbit;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const dx = ((i - n / 2 + 0.5) / n) * width, dy = (-(j - n / 2 + 0.5) / n) * width;
    let k = steps;
    if (how === 'absolute') {
      const cx = dx, cy = 1 + dy; // 64 bits
      for (let s = 0, x = 0, y = 0; s < steps; s++) {
        [x, y] = [x * x - y * y + cx, 2 * x * y + cy];
        if (x * x + y * y > 1e4) { k = s; break; }
      }
    } else {
      const ax = F(dx), ay = F(dy); // 32 bits, every operation
      for (let s = 0, m = 0, x = 0, y = 0; s < steps; s++) {
        const px = F(2 * Zx[m] + x), py = F(2 * Zy[m] + y);
        [x, y] = [F(F(F(px * x) - F(py * y)) + ax), F(F(F(px * y) + F(py * x)) + ay)];
        m++;
        const zx = F(Zx[m] + x), zy = F(Zy[m] + y);
        if (F(zx * zx + zy * zy) > 1e4) { k = s; break; }
        if (zx * zx + zy * zy < x * x + y * y) { x = zx; y = zy; m = 0; }
      }
    }
    out[j * n + i] = k;
  }
  return { counts: out, steps };
}

/* ---------- rotations in 16 bits (paper 1) ---------- */

const qmul = (a, b) => [
  a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
  a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]];

export const SIXTY = (() => {
  const all = [];
  for (let i = 0; i < 4; i++) for (const s of [1, -1]) all.push([0, 1, 2, 3].map((k) => (k === i ? s : 0)));
  for (let m = 0; m < 16; m++) all.push([0, 1, 2, 3].map((k) => (m & (1 << k) ? -0.5 : 0.5)));
  const orders = [];
  for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) for (let c = 0; c < 4; c++) {
    const p = [a, b, c, 6 - a - b - c];
    if (new Set(p).size < 4 || p[3] < 0 || p[3] > 3) continue;
    let odd = 0;
    for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) if (p[i] > p[j]) odd++;
    if (odd % 2 === 0) orders.push(p);
  }
  for (let m = 0; m < 8; m++) {
    const v = [PHI / 2, 0.5, 1 / (2 * PHI), 0].map((x, i) => (m & (1 << i) ? -x : x));
    for (const p of orders) all.push(p.map((i) => v[i]));
  }
  return all.filter((q, i) => !all.slice(0, i).some((g) => g.every((x, k) => Math.abs(x + q[k]) < 1e-9)));
})();
const S16 = 0.0386918;

export function rooms(q) {
  let room = 0, top = -1;
  SIXTY.forEach((g, i) => { const d = Math.abs(g[0] * q[0] + g[1] * q[1] + g[2] * q[2] + g[3] * q[3]); if (d > top) { top = d; room = i; } });
  const g = SIXTY[room];
  let r = qmul([g[0], -g[1], -g[2], -g[3]], q);
  if (r[0] < 0) r = r.map((x) => -x);
  const n = Math.hypot(r[1], r[2], r[3]), k = n > 1e-12 ? Math.atan2(n, r[0]) / n / S16 : 1 / S16;
  const v = [r[1] * k, r[2] * k, r[3] * k];
  const a = v.map((x) => 2 * Math.round(x / 2)), b = v.map((x) => 2 * Math.round((x - 1) / 2) + 1);
  const far = (p) => p.reduce((s, x, i) => s + (x - v[i]) ** 2, 0);
  const p = (far(a) <= far(b) ? a : b).map((x) => x * S16), m = Math.hypot(...p), f = m > 1e-12 ? Math.sin(m) / m : 1;
  return qmul(g, [Math.cos(m), p[0] * f, p[1] * f, p[2] * f]);
}

export function smallestThree(q, steps = 25) { // 4 x 25^3 codes: 16 bits
  let big = 0;
  q.forEach((x, i) => { if (Math.abs(x) > Math.abs(q[big])) big = i; });
  const s = q[big] < 0 ? -1 : 1, o = [0, 0, 0, 0];
  let left = 1;
  q.forEach((x, i) => {
    if (i === big) return;
    const c = Math.min(steps - 1, Math.max(0, Math.floor(((s * x * Math.SQRT2 + 1) / 2) * steps)));
    o[i] = (((c + 0.5) / steps) * 2 - 1) / Math.SQRT2;
    left -= o[i] ** 2;
  });
  o[big] = Math.sqrt(Math.max(0, left));
  const n = Math.hypot(...o);
  return o.map((x) => x / n);
}

export const apart = (a, b) => {
  let m = 0, p = 0;
  a.forEach((x, i) => { m += (x - b[i]) ** 2; p += (x + b[i]) ** 2; });
  return (4 * Math.asin(Math.min(1, Math.sqrt(Math.min(m, p)) / 2)) * 180) / Math.PI;
};

export function normal(random) {
  return Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
}
export function anyTurn(random) {
  const q = [0, 0, 0, 0].map(() => normal(random)), n = Math.hypot(...q);
  return q.map((x) => x / n);
}

/* ---------- one network, many costumes (paper 3) ---------- */

const copy = (net) => net.map(({ W, b }) => ({ W: W.map((r) => [...r]), b: [...b] }));

export function rescale(net, a) {
  const n = copy(net);
  a.forEach((f, i) => { n[0].W[i] = n[0].W[i].map((x) => x * f); n[0].b[i] *= f; n[1].W.forEach((r) => { r[i] /= f; }); });
  return n;
}
export function reorder(net, p) {
  return [{ W: p.map((i) => [...net[0].W[i]]), b: p.map((i) => net[0].b[i]) }, { W: net[1].W.map((r) => p.map((i) => r[i])), b: [...net[1].b] }];
}
export function disguise(net, random) {
  const n = net[0].b.length, p = [...Array(n).keys()];
  for (let i = n - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
  return reorder(rescale(net, p.map(() => Math.exp(1.3 * normal(random)))), p);
}
const into = (net, i) => net[0].W[i].reduce((s, x) => s + x * x, net[0].b[i] ** 2);
export function canonical(net) {
  // with one hidden layer a single pass balances it
  const n = rescale(net, net[0].b.map((_, i) => (net[1].W.reduce((s, r) => s + r[i] ** 2, 0) / into(net, i)) ** 0.25));
  return reorder(n, [...Array(n[0].b.length).keys()].sort((i, j) => into(n, i) - into(n, j)));
}
export function fourBits(net) {
  return net.map(({ W, b }) => {
    const top = Math.max(...W.flat().map(Math.abs));
    return { W: W.map((r) => r.map((x) => (Math.round((x / top) * 7) / 7) * top)), b };
  });
}
export function fingerprint(net) {
  let a = 0xdeadbeef, c = 0x41c6ce57;
  for (const { W, b } of net) for (const x of [...W.flat(), ...b]) {
    const v = Math.round(x * 1e6) | 0;
    a = Math.imul(a ^ v, 2654435761); c = Math.imul(c ^ v, 1597334677);
    a = (a << 13) | (a >>> 19); c = (c << 7) | (c >>> 25);
  }
  return [a, c].map((v) => (v >>> 0).toString(16).padStart(8, '0')).join('').slice(0, 12);
}
export function guess(net, x) {
  const h = net[0].W.map((r, i) => Math.max(0, r.reduce((s, w, k) => s + w * x[k], net[0].b[i])));
  const o = net[1].W.map((r, i) => r.reduce((s, w, k) => s + w * h[k], net[1].b[i]));
  return o.indexOf(Math.max(...o));
}

/* ---------- the page ---------- */

if (typeof document !== 'undefined') start().catch((e) => { document.getElementById('trouble').textContent = `Something did not load: ${e.message}`; });

async function start() {
  const $ = (id) => document.getElementById(id);
  const data = await (await fetch('./data.json')).json();
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const colour = (name) => { const e = $('swatch'); e.style.color = `var(--${name})`; return getComputedStyle(e).color; };
  const redraw = [];
  const canvas = (id, draw) => {
    const c = $(id), g = c.getContext('2d');
    const go = () => {
      const w = c.clientWidth, h = c.clientHeight, d = Math.min(2, devicePixelRatio || 1);
      if (!w) return;
      if (c.width !== Math.round(w * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); }
      g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); draw(g, w, h);
    };
    const size = new ResizeObserver(go); size.observe(c); redraw.push(go);
    return go;
  };
  const theme = new MutationObserver(() => redraw.forEach((f) => f()));
  theme.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => redraw.forEach((f) => f()));

  /* the helm */
  {
    let trip, plan = 'reverse', hand = 0, playing = !calm, left = 0;
    const words = {
      steady: 'Steady course. Every ghost fits what you see, and it stays that way for ever.',
      hold: 'One push, held. The bearing moves, so for a while this looks much like a different closing speed.',
      reverse: 'Push, and reverse half way. From the turn on, it learns faster than holding.',
      weave: 'Far more engine than you have, all of it along the lines of sight. It teaches nothing.',
      hand: 'You have the helm. Hold a push button, or the up and down arrow keys.',
    };
    const boat = (g, x, y, angle, size, fill, line) => {
      g.save(); g.translate(x, y); g.rotate(angle); g.beginPath();
      g.moveTo(size, 0); g.quadraticCurveTo(size * 0.3, -size * 0.55, -size * 0.8, -size * 0.42);
      g.lineTo(-size * 0.8, size * 0.42); g.quadraticCurveTo(size * 0.3, size * 0.55, size, 0); g.closePath();
      if (fill) { g.fillStyle = fill; g.fill(); } if (line) { g.strokeStyle = line; g.lineWidth = 1.5; g.stroke(); }
      g.restore();
    };
    const paint = canvas('sea', (g, w, h) => {
      const k = Math.min(w / 1900, h / 1000), X = (p) => 40 * k + 60 * k + p[0] * k, Y = (p) => h * 0.5 - (p[1] + 60) * k;
      const ink = colour('ink'), hot = colour('hot'), deep = colour('deep'), faint = colour('contour');
      g.strokeStyle = faint; g.lineWidth = 1;
      for (let i = 0; i < 7; i++) { // depth contours
        g.beginPath();
        for (let x = -20; x <= w + 20; x += 12) {
          const y = h * (0.06 + i * 0.16) + Math.sin(x / 130 + i * 1.7) * 14 + Math.sin(x / 47 + i) * 5;
          x < 0 ? g.moveTo(x, y) : g.lineTo(x, y);
        }
        g.stroke();
      }
      const now = trip.looks.at(-1), e = trip.error(), p = other(now.t), reach = 2.6;
      const at = (f) => [now.own[0] + f * now.r[0], now.own[1] + f * now.r[1]];
      g.globalAlpha = 0.22; g.strokeStyle = deep; g.lineWidth = 1; // old lines of sight
      trip.looks.forEach((l, i) => { if (i % 16) return; g.beginPath(); g.moveTo(X(l.own), Y(l.own)); const q = [l.own[0] + l.r[0], l.own[1] + l.r[1]]; g.lineTo(X(q), Y(q)); g.stroke(); });
      g.globalAlpha = 1; g.setLineDash([5, 5]); g.beginPath(); g.moveTo(X(now.own), Y(now.own)); const f = at(reach); g.lineTo(X(f), Y(f)); g.stroke(); g.setLineDash([]);
      g.lineWidth = 2; g.strokeStyle = ink; g.beginPath(); trip.looks.forEach((l, i) => (i ? g.lineTo(X(l.own), Y(l.own)) : g.moveTo(X(l.own), Y(l.own)))); g.stroke();
      const heading = Math.atan2(-(now.own[1] - (trip.looks.at(-2) ?? now).own[1]), now.own[0] - (trip.looks.at(-2) ?? now).own[0] || 1);
      const course = Math.atan2(6, -2), size = Math.max(9, 26 * k * 1.6);
      for (let i = -9; i <= 9; i++) { // the ghosts: all the boats that fit
        if (!i) continue;
        const ln = i * 0.1, a = Number.isFinite(e) ? Math.exp(-0.5 * (ln / Math.max(e, 0.004)) ** 2) : 1;
        if (a < 0.02) continue;
        const q = at(Math.exp(ln)); g.globalAlpha = 0.75 * a; boat(g, X(q), Y(q), course, size * Math.exp(ln), null, hot);
      }
      g.globalAlpha = 1; boat(g, X(p), Y(p), course, size, hot); boat(g, X(now.own), Y(now.own), heading, size, ink);
      g.fillStyle = ink; g.font = `500 ${Math.max(13, Math.min(16, w / 60))}px Barlow, sans-serif`;
      g.fillText('you', X(now.own) - 8, Y(now.own) + size + 16);
    });
    const show = () => {
      const e = trip.error(), d = trip.shows(), known = e < 0.95;
      $('known').textContent = known ? `± ${e < 0.0995 ? (100 * e).toFixed(1) : Math.round(100 * e)}%` : 'unknown';
      $('seen').textContent = d < 0.05 ? 'no' : d < 10 ? `${d.toFixed(1)} sigma` : `${Math.round(d)} sigma`;
      $('clock').textContent = `${Math.floor(trip.time)} s`;
      $('metres').textContent = known ? `${Math.round(Math.hypot(...trip.looks.at(-1).r) / 10) * 10} m` : '? m';
      paint();
    };
    const step = () => {
      const t = trip.looks.length * STEP;
      if (t > LENGTH) { playing = false; $('go').textContent = 'Again'; return; }
      trip.look(plan === 'hand' ? hand : plan === 'weave' ? weave : PLANS[plan](t));
    };
    const begin = (name) => {
      plan = name; hand = 0; trip = voyage(); step();
      if (calm && name !== 'hand') { while (trip.time < LENGTH) step(); playing = false; } else playing = true;
      $('go').textContent = playing ? 'Pause' : 'Again'; $('say').textContent = words[name];
      document.querySelectorAll('[data-plan]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.plan === name));
      show();
    };
    document.querySelectorAll('[data-plan]').forEach((b) => b.addEventListener('click', () => begin(b.dataset.plan)));
    $('go').addEventListener('click', () => {
      if (trip.time >= LENGTH) return begin(plan);
      playing = !playing; $('go').textContent = playing ? 'Pause' : 'Go on';
    });
    const push = (v) => { if (plan !== 'hand') begin('hand'); hand = v; };
    for (const [id, v] of [['up', 1], ['down', -1]]) {
      const b = $(id);
      b.addEventListener('pointerdown', (e) => { b.setPointerCapture?.(e.pointerId); push(v); });
      for (const stop of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(stop, () => { hand = 0; });
      b.addEventListener('contextmenu', (e) => e.preventDefault());
      b.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); push(v); } });
      b.addEventListener('keyup', () => { hand = 0; });
    }
    $('sea').addEventListener('keydown', (e) => { const v = { ArrowUp: 1, ArrowDown: -1 }[e.key]; if (v) { e.preventDefault(); push(v); } });
    $('sea').addEventListener('keyup', () => { hand = 0; });
    let before = 0;
    const tick = (now) => {
      if (playing && now - before < 200) { left += (now - before) / 1000 * 9; let any = false; while (left >= STEP) { left -= STEP; step(); any = true; } if (any) show(); }
      before = now; requestAnimationFrame(tick);
    };
    begin('reverse'); requestAnimationFrame(tick);
  }

  /* two machines */
  {
    const maker = cellMaker(data.cells);
    let here, view = [0.35, -0.8, 0.5];
    const globe = canvas('globe', (g, w, h) => {
      const R = Math.min(w, h) / 2 - 6, len = Math.hypot(...view), n = view.map((v) => v / len);
      let s = [-n[1], n[0], 0]; const sl = Math.hypot(...s) || 1; s = sl < 1e-9 ? [1, 0, 0] : s.map((v) => v / sl);
      const u = [n[1] * s[2] - n[2] * s[1], n[2] * s[0] - n[0] * s[2], n[0] * s[1] - n[1] * s[0]];
      const place = (p) => { const l = Math.hypot(...p), q = p.map((v) => v / l), d = (a) => a[0] * q[0] + a[1] * q[1] + a[2] * q[2]; return [w / 2 + R * d(s), h / 2 - R * d(u), d(n)]; };
      const arc = (a, b, cut = 10) => Array.from({ length: cut + 1 }, (_, i) => place(a.map((v, k) => v + ((b[k] - v) * i) / cut)));
      g.fillStyle = colour('shoal'); g.beginPath(); g.arc(w / 2, h / 2, R, 0, 7); g.fill();
      g.strokeStyle = colour('deep'); g.lineWidth = 0.8; g.globalAlpha = 0.6;
      for (const t of maker.solid) for (let i = 0; i < 3; i++) { const pts = arc(t[i], t[(i + 1) % 3]); g.beginPath(); pts.forEach((p, k) => (p[2] > 0 && k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); }
      g.globalAlpha = 1; const hot = colour('hot');
      maker.outline(here.face, here.digits.slice(0, 7)).forEach((t, i) => {
        g.beginPath(); [0, 1, 2].forEach((c) => arc(t[c], t[(c + 1) % 3]).forEach((p, k) => (c + k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])))); g.closePath();
        g.fillStyle = hot; g.globalAlpha = 0.1 + 0.08 * i; g.fill(); g.globalAlpha = 1; g.strokeStyle = hot; g.lineWidth = 1.4; g.stroke();
      });
    });
    let asked = 0;
    const work = async () => {
      const raw = ['dx', 'dy', 'dz'].map((id) => $(id).value.trim()), level = Number($('level').value);
      $('cuts').textContent = level;
      if (!raw.every((s) => /^-?\d{1,18}$/.test(s)) || raw.every((s) => /^-?0+$/.test(s))) { $('verdict').textContent = 'Three whole numbers, please, and not all zero.'; return; }
      here = maker.exact(raw.map(BigInt), level); view = raw.map(Number); globe();
      const mine = here.address.toString(); $('mine').textContent = mine;
      const ticket = ++asked;
      $('edge').textContent = '…'; $('verdict').textContent = 'Asking the other machine.';
      try {
        const r = await fetch(`./api/cell?d=${raw.join(',')}&level=${level}`);
        if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) throw new Error('no answer');
        const a = await r.json(); if (ticket !== asked) return;
        $('edge').textContent = a.address;
        $('place').textContent = a.computed_in ? `Cloudflare, data centre ${a.computed_in}` : 'The Worker, on a local machine';
        $('verdict').textContent = a.address === mine ? 'The same, to the last digit. They share no code, only the rule.' : 'They differ. That should be impossible: please tell us these numbers.';
      } catch {
        if (ticket !== asked) return;
        $('edge').textContent = 'not here'; $('place').textContent = 'The other machine';
        $('verdict').textContent = 'This copy of the page has no Worker behind it. On Cloudflare the second answer appears here.';
      }
    };
    for (const id of ['dx', 'dy', 'dz', 'level']) $(id).addEventListener('input', work);
    $('dice').addEventListener('click', () => { for (const id of ['dx', 'dy', 'dz']) $(id).value = Math.floor((Math.random() * 2 - 1) * 1e6); work(); });
    const D = Array.from({ length: 600 }, () => [0, 0, 0].map(() => Math.floor((Math.random() * 2 - 1) * 2 ** 24)));
    $('drift').innerHTML = [12, 16, 18, 20, 22, 24].map((n) => {
      const p = (100 * D.filter((d) => maker.machine(d, n, 0) !== maker.machine(d, n, 1)).length) / D.length;
      return `<div class="bar"><span>${n} cuts</span><i><b style="width:${p}%"></b></i><span>${p < 10 ? p.toFixed(1) : Math.round(p)}%</span></div>`;
    }).join('');
    await 0; work();
  }

  /* zoom */
  {
    const n = 200;
    const show = (id, r) => {
      const c = $(id), g = c.getContext('2d'); c.width = c.height = n;
      const px = colour('hot').match(/[\d.]+/g).map(Number), bg = colour('shoal').match(/[\d.]+/g).map(Number), dk = colour('ink').match(/[\d.]+/g).map(Number);
      const img = g.createImageData(n, n);
      r.counts.forEach((k, i) => {
        const inside = k >= r.steps, f = inside ? 0 : (((k % 10) + 10) % 10) / 9;
        const [a, b] = f < 0.5 ? [dk, px] : [px, bg], t = inside ? 0 : f < 0.5 ? f * 2 : f * 2 - 1;
        for (let j = 0; j < 3; j++) img.data[4 * i + j] = a[j] + (b[j] - a[j]) * t;
        img.data[4 * i + 3] = 255;
      });
      g.putImageData(img, 0, 0);
    };
    let wait;
    const work = () => {
      const e = Number($('depth').value), width = 10 ** -e;
      $('wide').textContent = e;
      show('abs', zoom(width, n, 'absolute')); show('rel', zoom(width, n, 'relative'));
      $('zoomsay').textContent = e < 12 ? 'Both are fine. The left one has twice the digits, and still needs them all.' : e < 17 ? 'The left one is running out: neighbours become the same number.' : 'On the left all rows are now one row. On the right nothing has happened.';
    };
    $('depth').addEventListener('input', () => { clearTimeout(wait); wait = setTimeout(work, 30); });
    redraw.push(work); work();
  }

  /* sixteen bits */
  {
    const width = 0.25, bins = 46, a = new Float64Array(bins), b = new Float64Array(bins);
    let n = 0, worstA = 0, worstB = 0;
    const hist = canvas('hist', (g, w, h) => {
      const L = 8, B = h - 26, top = Math.max(...a, ...b, 1), x = (d) => L + (d / (bins * width)) * (w - 2 * L);
      g.font = '500 13px Barlow, sans-serif'; g.fillStyle = colour('ink');
      for (let d = 0; d <= 11; d += w < 420 ? 2 : 1) g.fillText(`${d}°`, x(d) - 5, h - 6);
      const line = (v, c, fill) => {
        g.beginPath(); g.moveTo(x(0), B);
        v.forEach((c2, i) => { const y = B - (c2 / top) * (B - 24); g.lineTo(x(i * width), y); g.lineTo(x((i + 1) * width), y); });
        g.lineTo(x(bins * width), B); g.globalAlpha = fill; g.fillStyle = c; g.fill(); g.globalAlpha = 1; g.strokeStyle = c; g.lineWidth = 2; g.stroke();
      };
      line(b, colour('deep'), 0.25); line(a, colour('hot'), 0.2);
      g.strokeStyle = colour('hot'); g.setLineDash([5, 4]); g.beginPath(); g.moveTo(x(4.957), 6); g.lineTo(x(4.957), B); g.stroke(); g.setLineDash([]);
      g.fillStyle = colour('ink'); g.fillText('rooms can never pass this line', x(4.957) + 6, 16);
    });
    const throwSome = (m) => {
      for (let i = 0; i < m; i++) {
        const q = anyTurn(Math.random), ea = apart(q, rooms(q)), eb = apart(q, smallestThree(q));
        a[Math.min(bins - 1, Math.floor(ea / width))]++; b[Math.min(bins - 1, Math.floor(eb / width))]++;
        worstA = Math.max(worstA, ea); worstB = Math.max(worstB, eb);
      }
      n += m; $('thrown').textContent = n.toLocaleString('en'); $('worstA').textContent = `${worstA.toFixed(2)}°`; $('worstB').textContent = `${worstB.toFixed(2)}°`; hist();
    };
    $('throw').addEventListener('click', () => throwSome(20000)); throwSome(20000);
  }

  /* costumes */
  {
    const pixels = data.digits.map((s) => [...s].map((c) => parseInt(c, 17) / 16)), labels = [...data.labels].map(Number);
    const right = (net) => `${((100 * pixels.filter((x, i) => guess(net, x) === labels[i]).length) / labels.length).toFixed(1)}%`;
    let worn = data.net;
    const heat = (id, get) => canvas(id, (g, w, h) => {
      const W = get()[0].W, top = Math.max(...W.flat().map(Math.abs)), cw = w / 64, ch = h / W.length, hot = colour('hot'), deep = colour('deep');
      W.forEach((r, i) => r.forEach((v, j) => { g.globalAlpha = Math.min(1, Math.abs(v) / top); g.fillStyle = v > 0 ? hot : deep; g.fillRect(j * cw, i * ch, cw + 0.5, ch + 0.5); }));
      g.globalAlpha = 1;
    });
    let common = canonical(worn);
    const one = heat('wornmap', () => worn), two = heat('commonmap', () => common);
    const work = () => {
      common = canonical(worn);
      $('wornprint').textContent = fingerprint(worn); $('commonprint').textContent = fingerprint(common);
      $('wornfull').textContent = right(worn); $('commonfull').textContent = right(common);
      $('wornfour').textContent = right(fourBits(worn)); $('commonfour').textContent = right(fourBits(common));
      one(); two();
    };
    $('dress').addEventListener('click', () => { worn = disguise(data.net, Math.random); work(); });
    $('undress').addEventListener('click', () => { worn = data.net; work(); });
    worn = disguise(data.net, Math.random); work();
  }
}
