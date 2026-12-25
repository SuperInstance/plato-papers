// Golden-cell address, BigInt, written from the paper's text and the table file only.
import { readFileSync, writeFileSync } from 'node:fs';

const TABLE = '../../experiments/golden_tables.json';
const T = JSON.parse(readFileSync(TABLE, 'utf8'));
// added after the play test: the paper had not said that peaks are taken 10 times and corners 11 times
const toZ = (k) => (v) => v.map((x) => [k * BigInt(x[0]), k * BigInt(x[1])]);
const PEAKS = T.peaks.map(toZ(10n));
const CORNERS = T.corners.map(toZ(11n));
// triangle = [peak index, corner index, corner index]; 60 faces in list order
const FACES = T.triangles.map(([a, b, c]) => [PEAKS[a], CORNERS[b], CORNERS[c]]);

// Z[phi] = a + b*phi, pairs of BigInt
const zadd = (x, y) => [x[0] + y[0], x[1] + y[1]];
const zsub = (x, y) => [x[0] - y[0], x[1] - y[1]];
const zmul = (x, y) => {
  const [a, b] = x, [c, d] = y;
  return [a * c + b * d, a * d + b * c + b * d]; // phi^2 = phi + 1
};
const ZERO = [0n, 0n];

// Lemma 1: sign of a + b*phi from t = 2a + b and t^2 against 5 b^2
function zsgn(x) {
  const [a, b] = x;
  const t = 2n * a + b;
  if (t >= 0n && b >= 0n) return (t === 0n && b === 0n) ? 0 : 1;
  if (t <= 0n && b <= 0n) return -1;
  if (t * t > 5n * b * b) return t > 0n ? 1 : -1;
  return b > 0n ? 1 : -1;
}

const cross = (p, q) => [
  zsub(zmul(p[1], q[2]), zmul(p[2], q[1])),
  zsub(zmul(p[2], q[0]), zmul(p[0], q[2])),
  zsub(zmul(p[0], q[1]), zmul(p[1], q[0])),
];
const dotInt = (p, d) => {
  let s = ZERO;
  for (let c = 0; c < 3; c++) s = zadd(s, zmul(p[c], [d[c], 0n]));
  return s;
};

// weights (w1, w2, w3) of direction d in face, multiplied by det, sign-fixed so all >= 0 inside
function orientedWeights(face, d) {
  const [p1, p2, p3] = face;
  let w = [dotInt(cross(p2, p3), d), dotInt(cross(p3, p1), d), dotInt(cross(p1, p2), d)];
  const c = cross(p2, p3);
  let det = ZERO;
  for (let k = 0; k < 3; k++) det = zadd(det, zmul(p1[k], c[k]));
  if (zsgn(det) < 0) w = w.map((x) => [-x[0], -x[1]]);
  return w;
}

function findFace(d) {
  for (let f = 0; f < FACES.length; f++) {
    const w = orientedWeights(FACES[f], d);
    if (w.every((x) => zsgn(x) >= 0)) return { f, w };
  }
  throw new Error('no face');
}

export function encode(d, n) {
  let { f, w } = findFace(d);
  const digits = [];
  for (let step = 0; step < n; step++) {
    const S = zadd(zadd(w[0], w[1]), w[2]);
    let pick = -1;
    for (let i = 0; i < 3; i++) {
      if (zsgn(zsub(zadd(w[i], w[i]), S)) >= 0) { pick = i; break; }
    }
    if (pick >= 0) {
      w = w.map((x, k) => (k === pick ? zsub(zadd(x, x), S) : zadd(x, x)));
      digits.push(pick);
    } else {
      w = w.map((x) => zsub(S, zadd(x, x)));
      digits.push(3);
    }
  }
  let addr = BigInt(f);
  for (const g of digits) addr = addr * 4n + BigInt(g);
  return BigInt(n) * (1n << 59n) + addr;
}

export function decodeCentre(addr) {
  const n = Number(addr >> 59n);
  const rest = addr & ((1n << 59n) - 1n);
  const digits = [];
  for (let k = 0; k < n; k++) digits.push(Number((rest >> BigInt(2 * (n - 1 - k))) & 3n));
  const f = Number(rest >> BigInt(2 * n));
  const phi = (1 + Math.sqrt(5)) / 2;
  const toF = (z) => [0, 1, 2].map((c) => Number(z[c][0]) + Number(z[c][1]) * phi);
  let corners = FACES[f].map(toF);
  for (const g of digits) {
    if (g < 3) {
      const i = g;
      corners = [0, 1, 2].map((k) => (k === i ? corners[i]
        : corners[i].map((_, c) => (corners[i][c] + corners[k][c]) / 2)));
    } else {
      corners = [[1, 2], [0, 2], [0, 1]].map(([j, l]) => corners[j].map((_, c) => (corners[j][c] + corners[l][c]) / 2));
    }
  }
  return [0, 1, 2].map((c) => (corners[0][c] + corners[1][c] + corners[2][c]) / 3);
}

// batch: node -I? (plain) golden_addr.mjs <directions file> <cuts> <out file>
if (process.argv[1] && process.argv[1].endsWith('golden_addr.mjs') && process.argv[2]) {
  const [, , dirFile, cutsArg, outFile] = process.argv;
  const cuts = Number(cutsArg);
  const lines = readFileSync(dirFile, 'utf8').trim().split('\n');
  const out = lines.map((ln) => {
    const [kind, x, y, z] = ln.split(' ');
    const d = [BigInt(x), BigInt(y), BigInt(z)];
    return `${kind} ${x} ${y} ${z} ${encode(d, cuts).toString()}`;
  });
  writeFileSync(outFile, out.join('\n') + '\n');
  console.log('wrote', out.length);
}
