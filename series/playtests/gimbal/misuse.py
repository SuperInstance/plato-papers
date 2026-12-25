import numpy as np, math
src = open('run.py').read().split('# ---- 1.')[0]
parts = {}
exec(src, parts)
reps, qmul, decode_rot, lat_round = (parts[k] for k in ('reps', 'qmul', 'decode_rot', 'lat_round'))
turn_deg, encode_rot, kept, keyof = (parts[k] for k in ('turn_deg', 'encode_rot', 'kept', 'keyof'))
s = 0.002143
rng = np.random.default_rng(7)
Q = rng.standard_normal((100000, 4)); Q /= np.linalg.norm(Q, axis=1)[:, None]
bound = math.sqrt(5)*s*180/math.pi
# misuse A: skip the sign flip (Re < 0 case)
gi = np.argmax(np.abs(Q @ reps.T), axis=1)
gc = reps[gi] * np.array([1., -1, -1, -1]); r = qmul(gc, Q)
im = r[:, 1:]; n = np.linalg.norm(im, axis=1)
v = im * (np.arctan2(n, r[:, 0]) / np.maximum(n, 1e-300))[:, None]
qd = decode_rot(gi, lat_round(v/s)*s)
e = turn_deg(Q, qd)
print(f"misuse A (no sign flip, s-grid rounding): max turn {e.max():.3f} deg vs bound {bound:.3f}; over bound {(e>bound).mean()*100:.1f}%")
# misuse B: round only to the all-even lattice
gi2, v2 = encode_rot(Q)
x = v2/s
pe = 2*np.round(x/2)
cnt, R, pts, mx = kept(s, want=True)
W = 2*R+1; keys = np.sort(keyof(pts, R, W))
k = keyof(pe.astype(np.int64), R, W)
idx = np.minimum(np.searchsorted(keys, k), len(keys)-1)
print(f"misuse B (even-only rounding): share of codes outside the 28-bit kept set {(keys[idx]!=k).mean()*100:.1f}%")
qd2 = decode_rot(gi2, pe*s)
e2 = turn_deg(Q, qd2)
print(f"misuse B error: max {e2.max():.3f} deg, over bound {(e2>bound).mean()*100:.1f}%")
# misuse A, membership: does the no-flip code land in the kept set?
p = lat_round(v/s); kA = keyof(p, R, W)
idxA = np.minimum(np.searchsorted(keys, kA), len(keys)-1)
print(f"misuse A: share of codes outside the kept set {(keys[idxA]!=kA).mean()*100:.1f}%, share with Re<0 {(gc[:,0]<0).mean()*100:.1f}%")
