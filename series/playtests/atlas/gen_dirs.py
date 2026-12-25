import sys, random
import numpy as np
import golden_addr as G
phi = (1+5**0.5)/2
random.seed(20261224)
out = []
for _ in range(9500):
    while True:
        d = tuple(random.randint(-1000, 1000) for _ in range(3))
        if any(d): break
    out.append(('random', d))
# exact edge points (some weight zero) and exact tie points (2w_i == S), found in a small box
R = 40
g = np.arange(-R, R+1)
D = np.array(np.meshgrid(g, g, g, indexing='ij')).reshape(3, -1).T
D = D[np.any(D != 0, axis=1)]
fl = [np.array([[c[0]+c[1]*phi for c in v] for v in face]) for face in [(G.FACES[f]) for f in range(60)]]
edge, tie = [], []
for f, face in enumerate(fl):
    p1, p2, p3 = face
    W = np.stack([D @ np.cross(p2, p3), D @ np.cross(p3, p1), D @ np.cross(p1, p2)], axis=1)
    det = p1 @ np.cross(p2, p3)
    W = W * np.sign(det)
    S = W.sum(axis=1)
    for i in range(3):
        for idx in np.where(np.abs(W[:, i]) < 1e-7)[0]:
            edge.append((f, tuple(int(x) for x in D[idx])))
        for idx in np.where(np.abs(2*W[:, i] - S) < 1e-7)[0]:
            tie.append((f, tuple(int(x) for x in D[idx])))
def exact_ok(f, d, kind):
    w = G.oriented_weights(G.FACES[f], d)
    S = (sum(x[0] for x in w), sum(x[1] for x in w))
    if kind == 'edge':
        return any(x == (0, 0) for x in w) and all(G.zsgn(x) >= 0 for x in w)
    return any(G.zsgn(G.zsub(G.zadd(x, x), S)) == 0 for x in w) and all(G.zsgn(x) >= 0 for x in w)
seen = set(); E = []; T_ = []
for f, d in edge:
    if d in seen: continue
    if exact_ok(f, d, 'edge'): E.append(d); seen.add(d)
for f, d in tie:
    if d in seen: continue
    if exact_ok(f, d, 'tie'): T_.append(d); seen.add(d)
print('exact edge points', len(E), 'exact tie points', len(T_), file=sys.stderr)
out += [('edge', d) for d in E[:400]] + [('tie', d) for d in T_[:400]]
# near corners: nearest whole-number vectors to scaled corner directions
for c in G.FACES:
    for corner in c[1:]:
        v = np.array([x[0]+x[1]*phi for x in corner])
        for s in (1000, 100000):
            d = tuple(int(round(x)) for x in v*s)
            if any(d): out.append(('corner', d))
print('total', len(out), file=sys.stderr)
with open('directions.txt', 'w') as fh:
    for kind, d in out:
        fh.write(f"{kind} {d[0]} {d[1]} {d[2]}\n")
