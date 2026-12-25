# Normalised window T=1, A=1. g = double integral of u (zero start), projected off polynomials of degree m.
import numpy as np
n = 4000
s = (np.arange(n) + 0.5) / n
def g_of(u):
    v = np.cumsum(u) / n          # velocity (zero start)
    x = np.cumsum(v) / n          # position (zero start)
    return x
def rms_P(u, m):
    g = g_of(u)
    Phi = np.vander(s, m + 1, increasing=True)
    coef, *_ = np.linalg.lstsq(Phi, g, rcond=None)
    r = g - Phi @ coef
    return np.sqrt(np.mean(r**2))
hold = np.ones(n)
print("hold m=1 rms:", rms_P(hold, 1), " paper 1/sqrt(720):", 1/np.sqrt(720))
print("tack k=1 check not run here")
def pattern(switches, signs=None):
    cuts = [0.0] + list(switches) + [1.0]
    u = np.zeros(n)
    sg = 1.0
    for a, b in zip(cuts[:-1], cuts[1:]):
        u[(s >= a) & (s < b)] = sg
        sg = -sg
    return u
# VERIFY claim A: m=2, single reversal, best switch point
for m in [2]:
    sw = np.linspace(0.05, 0.95, 181)
    vals = [rms_P(pattern([x]), m) for x in sw]
    i = int(np.argmax(vals))
    print(f"m={m}: best single switch at {sw[i]:.3f}, rms {vals[i]:.6f}; constant rms {rms_P(hold,m):.6f}")
# VERIFY claim B: m=3, two reversals, grid over both switch points
best = (0, None)
grid = np.linspace(0.1, 0.9, 81)
for a in grid:
    for b in grid[grid > a]:
        v = rms_P(pattern([a, b]), 3)
        if v > best[0]:
            best = (v, (a, b))
print("m=3 best two switches:", best[1], "rms", best[0])
print("m=3 paper table (.319,.681) rms:", rms_P(pattern([0.319, 0.681]), 3))
print("m=3 half-coast rms:", rms_P(pattern([0.5]).copy() * (s < 0.5) , 3) if False else rms_P(np.where(s < 0.5, 1.0, 0.0), 3))
print("m=2 paper (.5) rms:", rms_P(pattern([0.5]), 2), " constant m=2:", rms_P(hold, 2))
print("m=2 half-coast rms:", rms_P(np.where(s < 0.5, 1.0, 0.0), 2))
print("m=1 half-coast rms:", rms_P(np.where(s < 0.5, 1.0, 0.0), 1))
# VERIFY the Green's function positivity / K(x,x) and the fuel bound with random bang-bang u
def K_diag(x): return x**3 * (1 - x)**3 / 3
print("max K(x,x) =", K_diag(0.5), " 1/192 =", 1/192)
rng = np.random.default_rng(0)
worst = 0
for L in [0.02, 0.1, 0.3, 0.6, 1.0]:
    for trial in range(300):
        # random |u|<=1 with int|u| = L: random support set, random signs
        k = rng.integers(1, 8)
        u = np.zeros(n)
        cuts = np.sort(rng.uniform(0, 1, 2 * k))
        for j in range(k):
            u[(s >= cuts[2*j]) & (s < cuts[2*j+1])] = rng.choice([-1, 1])
        # scale: keep |u|<=1, adjust total fuel to L by zeroing/truncating
        fuel = np.mean(np.abs(u))
        if fuel == 0: continue
        if fuel > L:
            # keep the first part of the support until fuel reaches L
            c = np.cumsum(np.abs(u)) / n
            u[c > L] = 0
        f = np.mean(np.abs(u))
        r = rms_P(u, 1)
        worst = max(worst, r / (f / np.sqrt(192)) if f > 0 else 0)
print("max over random u of rms_P / (fuel/sqrt192):", worst, "(<=1 supports the bound)")
# midpoint burst of length L vs bound
for L in [0.05, 0.2, 0.5, 0.8, 1.0]:
    res = []
    for c in np.linspace(L/2, 1 - L/2, 201):
        u = np.where((s >= c - L/2) & (s < c + L/2), 1.0, 0.0)
        res.append(rms_P(u, 1))
    res = np.array(res); cs = np.linspace(L/2, 1-L/2, 201)
    print(f"L={L}: best centre {cs[np.argmax(res)]:.3f}, best rms {res.max():.5f}, bound L/sqrt192 {L/np.sqrt(192):.5f}")
