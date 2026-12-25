// The other machine. It works out cell addresses from the tables alone, in whole numbers,
// and shares no code with the page in public/. If the two agree, it is because the rule leaves no choice.
import { cells } from '../public/data.json';

const plus = (x, y) => [x[0] + y[0], x[1] + y[1]];
const minus = (x, y) => [x[0] - y[0], x[1] - y[1]];
const times = (x, y) => [x[0] * y[0] + x[1] * y[1], x[0] * y[1] + x[1] * y[0] + x[1] * y[1]];
const scaled = (v, k) => v.map(([a, b]) => [BigInt(a) * k, BigInt(b) * k]);

// a + b phi < 0 ?  Twice it is t + b sqrt 5, with t = 2a + b.
function below([a, b]) {
  const t = 2n * a + b;
  if (t >= 0n && b >= 0n) return false;
  if (t <= 0n && b <= 0n) return true;
  return t * t > 5n * b * b === t < 0n;
}

const cross = (u, v) => [[1, 2], [2, 0], [0, 1]].map(([i, j]) => minus(times(u[i], v[j]), times(u[j], v[i])));

const faces = cells.triangles.map(([i, j, k]) => {
  const p = scaled(cells.peaks[i], 10n), q = scaled(cells.corners[j], 11n), r = scaled(cells.corners[k], 11n);
  return [cross(q, r), cross(r, p), cross(p, q)];
});

export function address(d, level) {
  const along = (row) => row.reduce((s, [a, b], i) => plus(s, [a * d[i], b * d[i]]), [0n, 0n]);
  let face = 0, w;
  for (; face < faces.length; face++) {
    w = faces[face].map(along);
    if (!w.some(below)) break;
  }
  const whole = plus(plus(w[0], w[1]), w[2]);
  let path = BigInt(face);
  for (let n = 0; n < level; n++) {
    const two = w.map((x) => plus(x, x));
    const child = two.findIndex((x) => !below(minus(x, whole)));
    w = child < 0 ? two.map((x) => minus(whole, x)) : two.map((x, i) => (i === child ? minus(x, whole) : x));
    path = path * 4n + BigInt(child < 0 ? 3 : child);
  }
  return BigInt(level) * 2n ** 59n + path;
}

const WHOLE = /^-?\d{1,18}$/;
const headers = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' };
const reply = (body, status = 200) => new Response(JSON.stringify(body), { status, headers });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/cell') {
      if (request.method !== 'GET') return reply({ error: 'GET only' }, 405);
      const d = (url.searchParams.get('d') ?? '').split(',').map((s) => s.trim());
      const level = Number(url.searchParams.get('level') ?? 20);
      if (d.length !== 3 || !d.every((s) => WHOLE.test(s)) || d.every((s) => /^-?0+$/.test(s)))
        return reply({ error: 'd must be three whole numbers, not all zero, for example d=3,-1,2' }, 400);
      if (!Number.isInteger(level) || level < 0 || level > 26) return reply({ error: 'level must be 0 to 26' }, 400);
      return reply({ direction: d, level, address: address(d.map(BigInt), level).toString(), computed_in: request.cf?.colo ?? null });
    }
    if (url.pathname.startsWith('/api/')) return reply({ error: 'There is only /api/cell' }, 404);
    return env.ASSETS.fetch(request);
  },
};
