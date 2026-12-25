# Physical-units mock: small-sat, 50 kg, thruster F=0.1 N, window T=600 s, 1 Hz position fixes, sigma=0.5 m.
import numpy as np
rng = np.random.default_rng(1)
M, F = 50.0, 0.1
A = F / M                      # thrust acceleration, m/s^2
T, N, SIG, RUNS = 600.0, 600, 0.5, 500
tf = np.linspace(0, T, 6001)   # fine grid for the thruster
ts = np.linspace(0, T, N)      # sample times, 1 Hz
dtf = tf[1] - tf[0]

def displacement(pattern):
    """pattern: function of normalised time s in [0,1] -> u in {-1,0,1}. Returns x per unit A at sample times."""
    u = pattern(tf / T)
    v = np.concatenate([[0], np.cumsum((u[1:] + u[:-1]) / 2) * dtf])   # velocity per unit A
    x = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2) * dtf])   # position per unit A
    return np.interp(ts, tf, x)

def basis(m):
    # polynomial drift basis in time, degree m (position): 1, t, ..., t^m, scaled for conditioning
    return np.vander(ts / T, m + 1, increasing=True)

def proj(vec, Phi):
    coef, *_ = np.linalg.lstsq(Phi, vec, rcond=None)
    return vec - Phi @ coef

const = lambda s: np.ones_like(s)
half  = lambda s: np.where(s < 0.5, 1.0, 0.0)
def paper(m):
    if m == 1: return const
    if m == 2: return lambda s: np.where(s < 0.5, 1.0, -1.0)
    if m == 3: return lambda s: np.where(s < 0.319, 1.0, np.where(s < 0.681, -1.0, 1.0))

patterns = {"paper (reversal design)": paper, "fire constantly": const, "fire first half, coast": half}
results = []
for m in [1, 2, 3]:
    Phi = basis(m)
    for name, pat in [(k, v if k != "paper (reversal design)" else paper(m)) for k, v in patterns.items()]:
        g = displacement(pat)                       # per unit A
        pg = proj(g, Phi)
        info = np.sum(pg**2)
        if info < 1e-12 * np.sum(g**2) + 1e-18:
            results.append((m, name, "unidentifiable (signal lies in drift space)", None, None, None))
            continue
        crb_rel = SIG / (A * np.sqrt(info))          # predicted relative std of mass (m = F/A)
        # Monte Carlo: fit drift poly (true degree m) + A*g, mass = F / A_hat
        X = np.column_stack([Phi, A * g]) if False else None
        D = np.column_stack([Phi, g])
        # random drift per run, fixed physical scale
        mhat = []
        for r in range(RUNS):
            c = np.array([100.0, 0.05, 1e-4, 2e-7][:m + 1]) * rng.uniform(0.5, 1.5, m + 1)
            y = Phi @ (c * np.array([1, T, T**2, T**3][:m + 1]) / np.array([1, T, T**2, T**3][:m + 1])) if False else \
                (np.column_stack([np.ones(N), ts, ts**2/2, ts**3/6][:0] or [np.ones(N)]) @ np.array([0])) if False else None
            true_drift = sum(c[j] * ts**j for j in range(m + 1))
            y = true_drift + A * g + rng.normal(0, SIG, N)
            coef, *_ = np.linalg.lstsq(D, y, rcond=None)
            mhat.append(F / coef[-1])
        mhat = np.array(mhat)
        rel = (mhat - M) / M
        results.append((m, name, "ok", np.sqrt(np.mean(rel**2)), np.mean(rel), crb_rel))

print(f"{'drift deg m':>11} | {'pattern':<26} | {'achieved rms rel err':>20} | {'bias':>9} | {'bound (CRB)':>11}")
for m, name, status, rms, bias, crb in results:
    if status != "ok":
        print(f"{m:>11} | {name:<26} | {status}")
    else:
        print(f"{m:>11} | {name:<26} | {rms:>20.2e} | {bias:>9.1e} | {crb:>11.2e}")
print("paper hold formula sigma*sqrt(720)/(A T^2 sqrt N) =", SIG*np.sqrt(720)/(A*T**2*np.sqrt(N)))

# Fuel-limited: total burn time L*T (propellant ~ integral |u|), amplitude capped at full thrust, m=1
print("\nFuel-limited, m=1 (same burn time L*T; compare placements)")
def burst(a, b):
    return lambda s: np.where((s >= a) & (s < b), 1.0, 0.0)
for L in [0.1, 0.3, 0.5]:
    opts = {"burst centred": burst(0.5 - L/2, 0.5 + L/2),
            "burst at start": burst(0, L),
            "two bursts at 1/4, 3/4": (lambda L: (lambda s: np.where(((s >= 0.25 - L/4) & (s < 0.25 + L/4)) | ((s >= 0.75 - L/4) & (s < 0.75 + L/4)), 1.0, 0.0)))(L)}
    Phi = basis(1)
    for name, pat in opts.items():
        g = displacement(pat); pg = proj(g, Phi); info = np.sum(pg**2)
        crb = SIG / (A * np.sqrt(info))
        mhat = []
        for r in range(RUNS):
            c = np.array([100.0, 0.05]) * rng.uniform(0.5, 1.5, 2)
            y = c[0] + c[1] * ts + A * g + rng.normal(0, SIG, N)
            coef, *_ = np.linalg.lstsq(np.column_stack([Phi, g]), y, rcond=None)
            mhat.append(F / coef[-1])
        rel = (np.array(mhat) - M) / M
        print(f"L={L:>3} {name:<24} MC rms {np.sqrt(np.mean(rel**2)):.2e}  CRB {crb:.2e}  CRB*(1/(L/sqrt192)) check: rms_P/(L/sqrt192)={np.sqrt(info/N)/(A*T**2)/(L/np.sqrt(192)):.3f}")
