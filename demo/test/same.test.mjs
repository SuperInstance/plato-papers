// The page, the Worker and the Python reference must agree, and the demonstrations must show what the papers say.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { test } from 'node:test';

const data = JSON.parse(readFileSync(new URL('../public/data.json', import.meta.url)));
// Node wants to be told that a JSON import is JSON; the Worker's bundler does not, and gives named exports
registerHooks({
  load(url, context, next) {
    if (!url.endsWith('data.json')) return next(url, context);
    return { format: 'module', shortCircuit: true, source: `export const cells = ${JSON.stringify(data.cells)};` };
  },
});
const app = await import('../public/app.js');
const { default: worker, address } = await import('../src/worker.js');
const maker = app.cellMaker(data.cells);
let seed = 1;
const random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);

test('the addresses printed in paper 2', () => {
  for (const [d, a] of [[[3, -1, 2], 11529227235826719472n], [[1, 2, 3], 11529218521120302576n], [[-5, 7, 11], 11529217119586292271n]]) {
    assert.equal(address(d.map(BigInt), 20), a);
    assert.equal(maker.exact(d.map(BigInt), 20).address, a);
  }
});

test('page and Worker agree everywhere, ties and edges too', () => {
  const small = [];
  for (let x = -4; x < 5; x++) for (let y = -4; y < 5; y++) for (let z = -4; z < 5; z++) if (x || y || z) small.push([x, y, z]);
  const large = Array.from({ length: 1500 }, () => [0, 0, 0].map(() => Math.floor((random() * 2 - 1) * 2 ** 40)));
  for (const d of [...small, ...large]) for (const n of [0, 7, 26]) assert.equal(maker.exact(d.map(BigInt), n).address, address(d.map(BigInt), n), `${d} ${n}`);
});

test('the drawn cell holds the direction', () => {
  for (let i = 0; i < 200; i++) {
    const d = [0, 0, 0].map(() => Math.floor((random() * 2 - 1) * 1e6)), { face, digits } = maker.exact(d.map(BigInt), 8);
    const [a, b, c] = maker.outline(face, digits).at(-1);
    const det = (u, v, w) => u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0]) + u[2] * (v[0] * w[1] - v[1] * w[0]);
    const s = Math.sign(det(a, b, c));
    for (const v of [det(d, b, c), det(a, d, c), det(a, b, d)]) assert.ok(s * v > -1, `${d}`);
  }
});

test('the API answers, and refuses nonsense', async () => {
  const ask = async (path, init) => { const r = await worker.fetch(new Request(`https://x.test${path}`, init), { ASSETS: { fetch: () => new Response('page') } }); return [r.status, await r.text()]; };
  const [ok, body] = await ask('/api/cell?d=3,-1,2&level=20');
  assert.equal(ok, 200);
  assert.equal(JSON.parse(body).address, '11529227235826719472');
  for (const bad of ['?d=0,0,0', '?d=1,2', '?d=1.5,2,3', '?d=1,2,3&level=27', '?d=1,2,3&level=-1', '?d=1,2,3&level=x', '?d=9999999999999999999999,1,1', '']) assert.equal((await ask(`/api/cell${bad}`))[0], 400, bad);
  assert.equal((await ask('/api/other'))[0], 404);
  assert.equal((await ask('/api/cell?d=1,2,3', { method: 'POST' }))[0], 405);
  assert.equal((await ask('/'))[1], 'page');
});

const sail = (name, upTo = app.LENGTH) => { const v = app.voyage(); for (let t = 0; t <= upTo; t += app.STEP) v.look(name === 'weave' ? app.weave : app.PLANS[name](t)); return v; };

test('the helm: steady and weave teach nothing, reversing beats holding', () => {
  assert.ok(sail('steady').error() > 1e2, `${sail('steady').error()}`);
  assert.ok(sail('weave').error() > 1e2, `${sail('weave').error()}`);
  assert.ok(sail('weave').shows() < 1e-3);
  const hold = sail('hold').error(), back = sail('reverse').error();
  assert.ok(back < hold && back < 0.1, `${hold} ${back}`);
  assert.ok(sail('reverse').shows() > 3);
});

test('rooms never pass their promise', () => {
  assert.equal(app.SIXTY.length, 60);
  let worst = 0, usual = 0;
  for (let i = 0; i < 60000; i++) { const q = app.anyTurn(random); worst = Math.max(worst, app.apart(q, app.rooms(q))); usual = Math.max(usual, app.apart(q, app.smallestThree(q))); }
  assert.ok(worst < 4.958 && worst > 4.5, `${worst}`);
  assert.ok(usual > 7, `${usual}`);
});

test('zoom: 32-bit differences stay a picture, 64 bits in full do not', () => {
  const kinds = (r) => new Set(r.counts).size;
  assert.ok(kinds(app.zoom(1e-20, 60, 'relative')) > 12);
  const a = app.zoom(1e-20, 60, 'absolute').counts;
  for (let i = 0; i < 60; i++) for (let j = 1; j < 60; j++) assert.equal(a[j * 60 + i], a[i]);
  const u = app.zoom(1e-6, 60, 'relative').counts, v = app.zoom(1e-6, 60, 'absolute').counts;
  assert.ok(u.filter((k, i) => k === v[i]).length > 3500);
});

test('costumes: one fingerprint, and four bits work only in the common form', () => {
  const x = data.digits.map((s) => [...s].map((c) => parseInt(c, 17) / 16)), y = [...data.labels].map(Number);
  const right = (n) => x.filter((v, i) => app.guess(n, v) === y[i]).length / y.length;
  const own = app.fingerprint(app.canonical(data.net)), full = right(data.net);
  assert.ok(full > 0.95);
  for (let i = 0; i < 40; i++) {
    const d = app.disguise(data.net, random);
    assert.equal(app.fingerprint(app.canonical(d)), own);
    assert.notEqual(app.fingerprint(d), own);
    if (i < 5) assert.equal(right(d), full);
    if (i < 5) assert.ok(right(app.fourBits(app.canonical(d))) > 0.9 && right(app.fourBits(d)) < 0.8, `${right(app.fourBits(app.canonical(d)))} ${right(app.fourBits(d))}`);
  }
});
