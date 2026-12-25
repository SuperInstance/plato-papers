import numpy as np, itertools, math

phi = (1 + 5 ** 0.5) / 2


def qmul(a, b):
    a0, a1, a2, a3 = np.moveaxis(a, -1, 0)
    b0, b1, b2, b3 = np.moveaxis(b, -1, 0)
    return np.stack([a0*b0 - a1*b1 - a2*b2 - a3*b3,
                     a0*b1 + a1*b0 + a2*b3 - a3*b2,
                     a0*b2 - a1*b3 + a2*b0 + a3*b1,
                     a0*b3 + a1*b2 - a2*b1 + a3*b0], axis=-1)


# ---- the 120 unit quaternions of the binary icosahedral group, from the paper's text
E = []
for i in range(4):
    for t in (1, -1):
        v = [0.0]*4; v[i] = float(t); E.append(v)
for sg in itertools.product((0.5, -0.5), repeat=4):
    E.append(list(sg))
base = [phi/2, 0.5, 1/(2*phi), 0.0]


def is_even(p):
    return sum(1 for i in range(4) for j in range(i+1, 4) if p[i] > p[j]) % 2 == 0


for p in itertools.permutations(range(4)):
    if is_even(p):
        vals = [base[p[k]] for k in range(4)]
        nz = [k for k in range(4) if vals[k] != 0]
        for sg in itertools.product((1, -1), repeat=3):
            w = vals[:]
            for k, t in zip(nz, sg):
                w[k] *= t
            E.append(w)
E = np.array(E)
assert E.shape == (120, 4)
S = set(map(tuple, np.round(E, 9)))
assert len(S) == 120
P = qmul(E[:, None, :], E[None, :, :]).reshape(-1, 4)
assert all(tuple(r) in S for r in np.round(P, 9)), "not closed under product"


def pos(g):
    for c in g:
        if abs(c) > 1e-12:
            return c > 0


reps = np.array([g for g in E if pos(g)])
assert reps.shape == (60, 4)
near = E[np.abs(E[:, 0] - phi/2) < 1e-9]
assert len(near) == 12
Fv = near[:, 1:] / np.linalg.norm(near[:, 1:], axis=1)[:, None]
F = np.array([f for f in Fv if pos(f)])
assert F.shape == (6, 3)
Hm = np.sort(np.abs(F), axis=1)[:, ::-1]
H = Hm[:, 0] + Hm[:, 1] / 2          # support of the cell in direction f, per the paper's formula
print("group ok; 6 axes; H =", np.round(H, 6))


def encode_rot(q):
    gi = np.argmax(np.abs(q @ reps.T), axis=1)
    gc = reps[gi] * np.array([1., -1, -1, -1])
    r = qmul(gc, q)
    r = r * np.where(r[:, :1] < 0, -1., 1.)
    im = r[:, 1:]
    n = np.linalg.norm(im, axis=1)
    ang = np.arctan2(n, r[:, 0])
    v = im * (ang / np.maximum(n, 1e-300))[:, None]
    return gi, v


def decode_rot(gi, v):
    n = np.linalg.norm(v, axis=1)
    w = np.where(n > 0, np.sin(n) / np.maximum(n, 1e-300), 1.0)
    rv = np.concatenate([np.cos(n)[:, None], v * w[:, None]], axis=1)
    return qmul(reps[gi], rv)


def turn_deg(q, qd):
    dm = np.linalg.norm(q - qd, axis=1)
    dp = np.linalg.norm(q + qd, axis=1)
    th = 2*np.arctan2(np.minimum(dm, dp), np.maximum(dm, dp))   # arc on S^3
    return np.degrees(2*th)                                       # turn = 2 x arc


def lat_round(x):
    e = 2*np.round(x/2)
    o = 2*np.round((x - 1)/2) + 1
    de = ((x - e)**2).sum(1)
    do = ((x - o)**2).sum(1)
    return np.where((de <= do)[:, None], e, o).astype(np.int64)


def kept(s, want=False):
    Pm = math.pi/(10*s)
    R = int(0.40/s) + 3
    r = np.arange(-R, R+1)
    X2, X3 = np.meshgrid(r, r, indexing='ij')
    X2 = X2.ravel(); X3 = X3.ravel()
    p2 = X2 % 2; p3 = X3 % 2
    thr = Pm + H
    cnt = 0; out = []; mx = 0
    for x1 in r:
        par = x1 % 2
        m = (p2 == par) & (p3 == par)
        Y = np.empty((int(m.sum()), 3))
        Y[:, 0] = x1; Y[:, 1] = X2[m]; Y[:, 2] = X3[m]
        ok = np.all(np.abs(Y @ F.T) <= thr, axis=1)
        cnt += int(ok.sum())
        if want:
            Yk = Y[ok].astype(np.int64)
            out.append(Yk)
            if len(Yk):
                mx = max(mx, int(np.abs(Yk).max()))
    return cnt, R, (np.concatenate(out) if want else None), mx


def keyof(p, R, W):
    return ((p[:, 0]+R)*W + (p[:, 1]+R))*W + (p[:, 2]+R)


# ---- 1. which step s does the table's bit count allow? (paper gives no rule; test one)
target = 2**28
lo, hi = 0.0018, 0.0026
assert 60*kept(hi)[0] <= target and 60*kept(lo)[0] > target
for _ in range(14):
    mid = (lo+hi)/2
    if 60*kept(mid)[0] <= target:
        hi = mid
    else:
        lo = mid
print("largest s with 60K <= 2^28 (bisection):", round(hi, 7), " paper: 0.002143")

rows = [(12, 0.116757), (16, 0.038692), (20, 0.014195), (21, 0.011144), (22, 0.008771),
        (23, 0.006914), (24, 0.005462), (25, 0.004318), (26, 0.003417), (28, 0.002143), (32, 0.000846)]
for b, s in rows:
    c = kept(s)[0]
    print(f"bits {b:2d} s {s:.6f} K {c:>10d} 60K {60*c:>12d} ceil(log2 60K) {math.ceil(math.log2(60*c)):2d} "
          f"fits {60*c <= 2**b}  worst turn {math.sqrt(5)*s*180/math.pi:.4f} deg")

# ---- 2. corners of the room
e1 = np.array([1., 0, 0, 0])
C = {}
for a, b, c in itertools.combinations(range(12), 3):
    M = np.stack([e1 - near[a], e1 - near[b], e1 - near[c]])
    n = np.linalg.svd(M)[2][-1]
    for sg in (1, -1):
        q = sg*n
        if q[0] < 0:
            continue
        d = np.abs(reps @ q)
        if q[0] >= d.max() - 1e-9 and int((d >= q[0] - 1e-9).sum()) >= 4:
            C[tuple(np.round(q, 8))] = q
CORN = np.array(list(C.values()))
print("room corners found (tie of identity with 3+ others):", len(CORN))

# ---- 3. tight code at the paper's 28-bit row
s = 0.002143
cnt, R, pts, mx = kept(s, want=True)
K = cnt; W = 2*R + 1
keys = keyof(pts, R, W)
o = np.argsort(keys); keys = keys[o]; pts = pts[o]
print(f"28-bit row: K={K}, 60K={60*K}, max |x| of kept={mx}, R={R}")


def roundtrip(Q):
    gi, v = encode_rot(Q)
    p = lat_round(v/s)
    k = keyof(p, R, W)
    idx = np.minimum(np.searchsorted(keys, k), len(keys)-1)
    found = keys[idx] == k
    code = gi.astype(np.int64)*K + idx
    gd = code // K
    ld = pts[code % K] * s
    qd = decode_rot(gd, ld)
    return code, found, turn_deg(Q, qd)


rng = np.random.default_rng(12345)
Q = rng.standard_normal((500000, 4)); Q /= np.linalg.norm(Q, axis=1)[:, None]
code, found, err = roundtrip(Q)
bound = math.sqrt(5)*s*180/math.pi
print(f"random 500k: all in kept set {found.all()}, max code {code.max()} < 2^28 {code.max() < 2**28}, "
      f"max turn {err.max():.5f} deg (bound {bound:.5f}), mean {err.mean():.5f}, violations {(err > bound).sum()}")
code_c, found_c, err_c = roundtrip(CORN)
print(f"corners: all in kept set {found_c.all()}, max code {code_c.max()} < 2^28 {code_c.max() < 2**28}, "
      f"max turn {err_c.max():.5f} deg, violations {(err_c > bound).sum()}")

# ---- 4. smallest three at the same bit budget
def sm3(q, k):
    N = len(q)
    idx = np.argmax(np.abs(q), axis=1)
    rows_ = np.arange(N)
    sg = np.sign(q[rows_, idx])
    qq = q * sg[:, None]
    mask = np.ones((N, 4), bool); mask[rows_, idx] = False
    oth = qq[mask].reshape(N, 3)
    a = 1/np.sqrt(2); L = 2**k - 1
    code = np.clip(np.round((oth + a)/(2*a)*L), 0, L)
    dec = code/L*2*a - a
    drop = np.sqrt(np.maximum(0, 1 - (dec**2).sum(1)))
    rec = np.zeros((N, 4)); rec[mask] = dec.ravel(); rec[rows_, idx] = drop
    return rec


def hill(fn, Q0, iters=400):
    Qc = Q0.copy(); e = fn(Qc)
    for it in range(iters):
        sig = 0.02*(0.99**it)
        Cd = Qc + sig*rng.standard_normal(Qc.shape)
        Cd /= np.linalg.norm(Cd, axis=1)[:, None]
        ec = fn(Cd)
        better = ec > e
        Qc[better] = Cd[better]; e = np.where(better, ec, e)
    return e.max()


top = Q[np.argsort(-err)[:2000]]
rand_sm = {}
for k in (8, 9, 10):
    e_r = turn_deg(Q, sm3(Q, k))
    e_h = hill(lambda X: turn_deg(X, sm3(X, k)), top)
    rand_sm[k] = (e_r.max(), e_h)
    print(f"smallest three k={k} ({2+3*k} bits): random 500k max {e_r.max():.4f} deg, mean {e_r.mean():.4f}, "
          f"hill-climb max {e_h:.4f} deg")
e_h_rooms = hill(lambda X: roundtrip(X)[2], top)
print(f"rooms 28 bits: hill-climb max {e_h_rooms:.5f} deg (bound {bound:.5f})")

# ---- 5. storage per hour at 1000 Hz
n = 3600*1000
print(f"per hour: rooms 28 bits = {28*n/8/1e6:.2f} MB; smallest three 32 bits = {32*n/8/1e6:.2f} MB; "
      f"smallest three 26 bits = {26*n/8/1e6:.2f} MB")
