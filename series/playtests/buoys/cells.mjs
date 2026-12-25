// Buoy data engineer: golden-cell address from paper 2, JavaScript (BigInt) side.
// Usage: node cells.mjs   (reads directions.json, writes out_js.json)
import fs from 'node:fs';

const HERE = '';
const PHI = 1.618033988749895;
const LEVEL = 20;
const CHECK = [12, 16, 20];
const Z = [0n, 0n];
const one = s => [s, 0n];
const phi = s => [0n, s];

// ---- exact golden ring: [a, b] means a + b*phi, BigInt ----
const add = (x, y) => [x[0] + y[0], x[1] + y[1]];
const sub = (x, y) => [x[0] - y[0], x[1] - y[1]];
const neg = x => [-x[0], -x[1]];
const mul = (x, y) => { const [a, b] = x, [c, d] = y; return [a*c + b*d, a*d + b*c + b*d]; };
const dbl = x => [2n*x[0], 2n*x[1]];

function sgn(x) {
  const [a, b] = x;
  const t = 2n*a + b;                       // Lemma 1
  if (t >= 0n && b >= 0n) return (t === 0n && b === 0n) ? 0 : 1;
  if (t <= 0n && b <= 0n) return -1;
  if (t*t > 5n*b*b) return t > 0n ? 1 : -1;
  return b > 0n ? 1 : -1;
}

const cross = (u, v) => [
  sub(mul(u[1], v[2]), mul(u[2], v[1])),
  sub(mul(u[2], v[0]), mul(u[0], v[2])),
  sub(mul(u[0], v[1]), mul(u[1], v[0]))];
const dot = (u, v) => add(add(mul(u[0], v[0]), mul(u[1], v[1])), mul(u[2], v[2]));
const det = (c1, c2, c3) => dot(c1, cross(c2, c3));

function corners() {
  const V = [];
  for (const s1 of [1n, -1n]) for (const s2 of [1n, -1n]) {
    V.push([Z, one(s1), phi(s2)], [phi(s2), Z, one(s1)], [one(s1), phi(s2), Z]);
  }
  return V;
}

function sqd(p, q) {
  let r = Z;
  for (let k = 0; k < 3; k++) { const e = sub(p[k], q[k]); r = add(r, mul(e, e)); }
  return r;
}

function faces(V) {
  const E = (i, j) => { const r = sqd(V[i], V[j]); return r[0] === 4n && r[1] === 0n; };
  const F = [];
  for (let i = 0; i < V.length; i++)
    for (let j = i + 1; j < V.length; j++)
      for (let k = j + 1; k < V.length; k++)
        if (E(i, j) && E(j, k) && E(i, k)) F.push([i, j, k]);
  return F;
}

function cellExact(d, V, F, fixSign = true) {
  let w = null, fi = -1;
  for (let f = 0; f < F.length; f++) {
    const [i, j, k] = F[f];
    const P0 = V[i], P1 = V[j], P2 = V[k];
    const sD = fixSign ? sgn(det(P0, P1, P2)) : 1;
    let cand = [det(d, P1, P2), det(P0, d, P2), det(P0, P1, d)];
    if (sD < 0) cand = cand.map(neg);
    if (cand.every(x => sgn(x) >= 0)) { w = cand; fi = f; break; }
  }
  if (w === null) return null;
  let key = BigInt(fi); const out = {};
  for (let L = 1; L <= LEVEL; L++) {
    const S = add(add(w[0], w[1]), w[2]);
    let pick = -1;
    for (let c = 0; c < 3; c++) { if (sgn(sub(dbl(w[c]), S)) >= 0) { pick = c; break; } }
    let dg;
    if (pick < 0) { w = w.map(x => sub(S, dbl(x))); dg = 3; }
    else { w = w.map(dbl); w[pick] = sub(w[pick], S); dg = pick; }
    key = key * 4n + BigInt(dg);
    if (CHECK.includes(L)) out[L] = key;
  }
  return out;
}

// R: rounding after every operation (Math.fround for 32-bit, identity for 64-bit)
function cellFloat(d, V, F, R, order) {
  const add2 = (a, b) => R(a + b), sub2 = (a, b) => R(a - b), mul2 = (a, b) => R(a * b);
  const s3 = (a, b, c) => order === 0 ? add2(add2(a, b), c) : add2(add2(c, b), a);
  const fdet = (c1, c2, c3) => {
    const x = [sub2(mul2(c2[1], c3[2]), mul2(c2[2], c3[1])),
               sub2(mul2(c2[2], c3[0]), mul2(c2[0], c3[2])),
               sub2(mul2(c2[0], c3[1]), mul2(c2[1], c3[0]))];
    return s3(mul2(c1[0], x[0]), mul2(c1[1], x[1]), mul2(c1[2], x[2]));
  };
  let w = null, fi = -1;
  for (let f = 0; f < F.length; f++) {
    const [i, j, k] = F[f];
    const P0 = V[i], P1 = V[j], P2 = V[k];
    const sD = fdet(P0, P1, P2);
    let cand = [fdet(d, P1, P2), fdet(P0, d, P2), fdet(P0, P1, d)];
    if (sD < 0) cand = cand.map(x => -x);
    if (cand.every(x => x >= 0)) { w = cand; fi = f; break; }
  }
  if (w === null) return null;
  let key = BigInt(fi); const out = {};
  for (let L = 1; L <= LEVEL; L++) {
    const S = s3(w[0], w[1], w[2]);
    let pick = -1;
    for (let c = 0; c < 3; c++) { if (add2(w[c], w[c]) >= S) { pick = c; break; } }
    let dg;
    if (pick < 0) { w = w.map(x => sub2(S, add2(x, x))); dg = 3; }
    else { w = w.map(x => add2(x, x)); w[pick] = sub2(w[pick], S); dg = pick; }
    key = key * 4n + BigInt(dg);
    if (CHECK.includes(L)) out[L] = key;
  }
  return out;
}

const F64 = x => x, F32 = Math.fround;
// same conversion as Python: R(a + R(b * R(phi)))
const conv = (c, R) => { const PR = R(PHI); return R(Number(c[0]) + R(Number(c[1]) * PR)); };

function main() {
  const dirs = JSON.parse(fs.readFileSync(HERE + 'directions.json', 'utf8'));
  const V = corners(), F = faces(V);
  const ringOf = d => d.map(c => [BigInt(c[0]), BigInt(c[1])]);
  const fmt = o => o ? [o[12].toString(), o[16].toString(), o[20].toString()] : ['none', 'none', 'none'];
  let noFace = { d64_o0: 0, d64_o1: 0, f32_o0: 0, f32_o1: 0 };
  const V64 = V.map(v => v.map(c => conv(c.map(Number), F64)));
  const V32 = V.map(v => v.map(c => conv(c.map(Number), F32)));
  const res = { exact: [], exact_nodet: [], d64_o0: [], d64_o1: [], f32_o0: [], f32_o1: [] };
  for (const [kind, d] of dirs) {
    const ring = ringOf(d);
    res.exact.push(fmt(cellExact(ring, V, F)));
    res.exact_nodet.push(fmt(cellExact(ring, V, F, false)));
    const d64 = d.map(c => conv(c.map(Number), F64));
    const d32 = d.map(c => conv(c.map(Number), F32));
    const runs = [['d64_o0', d64, V64, F64, 0], ['d64_o1', d64, V64, F64, 1],
                  ['f32_o0', d32, V32, F32, 0], ['f32_o1', d32, V32, F32, 1]];
    for (const [name, dd, VV, R, o] of runs) {
      const r = cellFloat(dd, VV, F, R, o);
      if (r === null) noFace[name]++;
      res[name].push(fmt(r));
    }
  }
  fs.writeFileSync(HERE + 'out_js.json', JSON.stringify({ kinds: dirs.map(x => x[0]), ...res }));
  console.log('faces', F.length, 'directions', dirs.length, 'no-face failures', JSON.stringify(noFace));
}
main();
