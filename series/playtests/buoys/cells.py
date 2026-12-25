#!/usr/bin/env python3
# Buoy data engineer: golden-cell address from paper 2, Python side.
# Usage: cells.py gen | run | check
import json, random, sys
import numpy as np
from decimal import Decimal, getcontext

HERE = ""
PHI = 1.618033988749895          # float64 value of the golden ratio
LEVEL = 20
CHECK = [12, 16, 20]
Z = (0, 0)

# ---- golden ring: pair (a, b) means a + b*phi, exact integers ----
def one(s): return (s, 0)
def phi(s): return (0, s)
def add(x, y): return (x[0] + y[0], x[1] + y[1])
def sub(x, y): return (x[0] - y[0], x[1] - y[1])
def neg(x): return (-x[0], -x[1])
def mul(x, y):
    a, b = x; c, d = y
    return (a*c + b*d, a*d + b*c + b*d)          # phi^2 = phi + 1
def dbl(x): return (2*x[0], 2*x[1])

def sgn(x):
    # Lemma 1: 2(a + b phi) = t + b sqrt5 with t = 2a + b
    a, b = x
    t = 2*a + b
    if t >= 0 and b >= 0: return 0 if (t == 0 and b == 0) else 1
    if t <= 0 and b <= 0: return -1
    if t*t > 5*b*b: return 1 if t > 0 else -1
    return 1 if b > 0 else -1

def cross(u, v):
    return [sub(mul(u[1], v[2]), mul(u[2], v[1])),
            sub(mul(u[2], v[0]), mul(u[0], v[2])),
            sub(mul(u[0], v[1]), mul(u[1], v[0]))]
def dot(u, v): return add(add(mul(u[0], v[0]), mul(u[1], v[1])), mul(u[2], v[2]))
def det(c1, c2, c3): return dot(c1, cross(c2, c3))

def corners():
    V = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            V += [[Z, one(s1), phi(s2)], [phi(s2), Z, one(s1)], [one(s1), phi(s2), Z]]
    return V

def sqd(p, q):
    r = Z
    for k in range(3):
        e = sub(p[k], q[k]); r = add(r, mul(e, e))
    return r

def faces(V):
    E = lambda i, j: sqd(V[i], V[j]) == (4, 0)     # edge length 2
    F = []
    for i in range(len(V)):
        for j in range(i+1, len(V)):
            for k in range(j+1, len(V)):
                if E(i, j) and E(j, k) and E(i, k): F.append((i, j, k))
    return F

def cell_exact(d, V, F, fix_sign=True):
    for fi, (i, j, k) in enumerate(F):
        P0, P1, P2 = V[i], V[j], V[k]
        sD = sgn(det(P0, P1, P2)) if fix_sign else 1
        w = [det(d, P1, P2), det(P0, d, P2), det(P0, P1, d)]   # Cramer: |det| * weights
        if sD < 0: w = [neg(x) for x in w]
        if all(sgn(x) >= 0 for x in w): break
    else:
        return None
    key, out = fi, {}
    for L in range(1, LEVEL + 1):
        S = add(add(w[0], w[1]), w[2])
        pick = next((c for c in range(3) if sgn(sub(dbl(w[c]), S)) >= 0), None)
        if pick is None:
            w = [sub(S, dbl(x)) for x in w]; dg = 3
        else:
            w = [dbl(x) for x in w]; w[pick] = sub(w[pick], S); dg = pick
        key = key*4 + dg
        if L in CHECK: out[L] = key
    return out

def cell_float(d, V, F, order):
    # d, V hold numpy.float32 or float values; same op order as the JS side
    def s3(a, b, c): return (a+b)+c if order == 0 else (c+b)+a
    def fdet(c1, c2, c3):
        x = [c2[1]*c3[2]-c2[2]*c3[1], c2[2]*c3[0]-c2[0]*c3[2], c2[0]*c3[1]-c2[1]*c3[0]]
        return s3(c1[0]*x[0], c1[1]*x[1], c1[2]*x[2])
    for fi, (i, j, k) in enumerate(F):
        P0, P1, P2 = V[i], V[j], V[k]
        sD = fdet(P0, P1, P2)
        w = [fdet(d, P1, P2), fdet(P0, d, P2), fdet(P0, P1, d)]
        if sD < 0: w = [-x for x in w]
        if all(x >= 0 for x in w): break
    else:
        return None
    key, out = fi, {}
    for L in range(1, LEVEL + 1):
        S = s3(w[0], w[1], w[2])
        pick = next((c for c in range(3) if w[c]+w[c] >= S), None)
        if pick is None:
            w = [S-(x+x) for x in w]; dg = 3
        else:
            w = [x+x for x in w]; w[pick] = w[pick]-S; dg = pick
        key = key*4 + dg
        if L in CHECK: out[L] = key
    return out

def conv_vec(v, T, PT):
    return [[T(c[0]) + T(c[1])*PT for c in comp] for comp in v] if False else \
           [T(c[0]) + T(c[1])*PT for c in v]

def gen():
    rnd = random.Random(20260)
    V = corners(); F = faces(V)
    assert len(F) == 20, len(F)
    smul = lambda k, v: [mul((k, 0), c) for c in v]
    vadd = lambda u, v: [add(a, b) for a, b in zip(u, v)]
    out = []
    for v in V: out.append(["corner", [list(c) for c in v]])
    edges = [(i, j) for i in range(12) for j in range(i+1, 12) if sqd(V[i], V[j]) == (4, 0)]
    for i, j in edges:
        for a, b in [(1,1),(1,2),(2,1),(1,3),(3,1),(2,3)]:
            out.append(["edge", [list(c) for c in vadd(smul(a, V[i]), smul(b, V[j]))]])
    for i, j, k in F:
        out.append(["face", [list(c) for c in vadd(vadd(V[i], V[j]), V[k])]])
    while sum(1 for x in out if x[0] == "lin") < 12000:
        v = [Z, Z, Z]
        for c in V: v = vadd(v, smul(rnd.randint(-3, 3), c))
        if v != [Z, Z, Z]: out.append(["lin", [list(c) for c in v]])
    while sum(1 for x in out if x[0] == "rand") < 8000:
        v = [(rnd.randint(-4096, 4096), rnd.randint(-4096, 4096)) for _ in range(3)]
        if v != [Z, Z, Z]: out.append(["rand", [list(c) for c in v]])
    vals = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    import itertools
    for t in itertools.product(vals, repeat=3):
        if list(t) != [Z, Z, Z]: out.append(["small", [list(c) for c in t]])
    json.dump(out, open(HERE + "directions.json", "w"))
    print("directions:", len(out), {k: sum(1 for x in out if x[0] == k) for k in ["corner","edge","face","lin","rand","small"]})

def run():
    dirs = json.load(open(HERE + "directions.json"))
    V = corners(); F = faces(V)
    variants = {"exact": [], "exact_nodet": [], "d64_o0": [], "d64_o1": [], "f32_o0": [], "f32_o1": []}
    Vd = {"d64": ([[float(c[0]) + float(c[1])*PHI for c in v] for v in V], float, PHI),
          "f32": None}
    V64 = [[c[0] + c[1]*PHI for c in v] for v in V]
    PHI32 = np.float32(PHI)
    V32 = [[np.float32(c[0]) + np.float32(c[1])*PHI32 for c in v] for v in V]
    fmt = lambda o: [str(o[12]), str(o[16]), str(o[20])]
    for kind, d in dirs:
        ring = [tuple(c) for c in d]
        variants["exact"].append(fmt(cell_exact(ring, V, F)))
        o = cell_exact(ring, V, F, fix_sign=False)
        variants["exact_nodet"].append(fmt(o) if o else ["none"]*3)
        d64 = [c[0] + c[1]*PHI for c in ring]
        d32 = [np.float32(c[0]) + np.float32(c[1])*PHI32 for c in ring]
        for name, dd, VV, o in [("d64_o0", d64, V64, 0), ("d64_o1", d64, V64, 1),
                                ("f32_o0", d32, V32, 0), ("f32_o1", d32, V32, 1)]:
            r = cell_float(dd, VV, F, o)
            variants[name].append(fmt(r) if r else ["none"]*3)
    json.dump({"kinds": [k for k, _ in dirs], **variants}, open(HERE + "out_py.json", "w"))
    print("wrote out_py.json", len(dirs))

def check():
    getcontext().prec = 120
    s5 = Decimal(5).sqrt(); ph = (1 + s5) / 2
    rnd = random.Random(7); bad = 0; n = 0
    for _ in range(50000):
        a = rnd.randint(-10**6, 10**6)
        b = int(round(-a*0.618033988749895)) + rnd.randint(-2, 2) if rnd.random() < 0.5 else rnd.randint(-10**6, 10**6)
        if a == 0 and b == 0: continue
        n += 1
        v = Decimal(a) + Decimal(b)*ph
        true = (v > 0) - (v < 0)
        if sgn((a, b)) != true: bad += 1
    print("Lemma 1 sign check:", n, "cases, mismatches:", bad)
    V = corners(); F = faces(V)
    dirs = json.load(open(HERE + "directions.json"))
    sample = [d for k, d in dirs if k in ("lin", "rand")][:2000]
    ks = {"x2": (2, 0), "x3": (3, 0), "x7": (7, 0), "x101": (101, 0), "xphi": (0, 1), "x(1+phi)": (1, 1)}
    res = {name: 0 for name in ks}
    for d in sample:
        ring = [tuple(c) for c in d]
        base = cell_exact(ring, V, F)
        for name, k in ks.items():
            scaled = [mul(k, c) for c in ring]
            if cell_exact(scaled, V, F) != base: res[name] += 1
    print("scale invariance mismatches over", len(sample), "directions:", res)

if __name__ == "__main__":
    {"gen": gen, "run": run, "check": check}[sys.argv[1]]()
