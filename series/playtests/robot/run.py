import numpy as np, json
from scipy.optimize import least_squares, minimize

A = 0.3          # sideways accel limit, m/s^2
VM = 0.5         # sideways speed limit, m/s
SIG = np.deg2rad(0.5)   # bearing noise, rad
DF = 0.01        # fine time step, s (looks every 10 samples = 10 Hz)
SCEN = [(0.5, 0.0), (-0.5, 0.0), (0.0, 0.5), (0.0, -0.5), (0.35, -0.35), (-0.3, 0.2)]
P0N = np.array([1.2, 6.0])   # nominal trolley start, R = 6.04 m, bearing ~11 deg
C_REV = 0.013975             # paper 8, k=2 m=2 reverse-half-way constant
OUT = '.'


def clamp(a_raw):
    """Project an accel profile onto |a|<=A and |v|<=VM, forward in time."""
    a = np.zeros(len(a_raw)); v = 0.0
    for k, ar in enumerate(a_raw):
        ak = float(np.clip(ar, -A, A)); vn = v + ak * DF
        if abs(vn) > VM:
            vn = np.sign(vn) * VM; ak = (vn - v) / DF
        a[k] = ak; v = vn
    return a


def looks(a_fine, axis):
    v = DF * np.concatenate(([0.0], np.cumsum(a_fine)[:-1]))
    x = DF * np.concatenate(([0.0], np.cumsum(v)[:-1]))
    li = np.arange(0, len(a_fine), 10); tl = li * DF
    z = np.zeros(len(li))
    return (x[li], z, tl) if axis == 'x' else (z, x[li], tl)


def crb_rel(P0, V, xl, yl, tl):
    """Cramer-Rao relative std of R=|P0| from bearings, params (P0x,P0y,Vx,Vy)."""
    rx = P0[0] + V[0] * tl - xl; ry = P0[1] + V[1] * tl - yl
    r2 = rx * rx + ry * ry; cx = ry / r2; cy = -rx / r2
    J = np.column_stack([cx, cy, tl * cx, tl * cy]) / SIG
    I = J.T @ J; R = np.hypot(P0[0], P0[1])
    g = np.array([P0[0], P0[1], 0.0, 0.0]) / R
    return np.sqrt(g @ np.linalg.pinv(I) @ g) / R


def encounters(n=300, seed=7):
    rng = np.random.default_rng(seed)
    R = rng.uniform(3, 10, n); b0 = np.deg2rad(rng.uniform(-20, 20, n))
    s = rng.uniform(0, 0.5, n); th = rng.uniform(0, 2 * np.pi, n)
    P0 = np.column_stack([R * np.sin(b0), R * np.cos(b0)])
    V = np.column_stack([s * np.cos(th), s * np.sin(th)])
    noise = np.random.default_rng(seed + 1).standard_normal((n, 200)) * SIG
    return R, P0, V, noise


def fit(meas, xl, yl, tl):
    def res(p):
        d = meas - np.arctan2(p[0] + p[2] * tl - xl, p[1] + p[3] * tl - yl)
        return np.arctan2(np.sin(d), np.cos(d)) / SIG
    best = None
    for Rg in (4.0, 8.0):
        for vx, vy in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)):
            p0 = [Rg * np.sin(meas[0]), Rg * np.cos(meas[0]), vx, vy]
            r = least_squares(res, p0, method='lm')
            if best is None or r.cost < best.cost:
                best = r
    return best.x


def sim(xl, yl, tl, enc):
    R, P0, V, noise = enc
    n = len(tl)
    crb = np.zeros(len(R)); err = np.zeros(len(R))
    for i in range(len(R)):
        true = np.arctan2(P0[i, 0] + V[i, 0] * tl - xl, P0[i, 1] + V[i, 1] * tl - yl)
        meas = true + noise[i, :n]
        crb[i] = crb_rel(P0[i], V[i], xl, yl, tl)
        p = fit(meas, xl, yl, tl)
        err[i] = abs(np.hypot(p[0], p[1]) - R[i]) / R[i]
    return crb, err


def design(name, T, a_bins=None):
    L = int(round(100 * T)) + 1; t = np.arange(L) * DF
    if name == 'hold':            return looks(clamp(np.full(L, A)), 'x')
    if name == 'sine':            return looks(clamp(A * np.sin(2 * np.pi * t / T)), 'x')
    if name == 'drive':           return looks(clamp(np.full(L, A)), 'y')
    if name == 'paper_unclamped': return looks(np.where(t < T / 2, A, -A), 'x')
    if name == 'paper_clamped':   return looks(clamp(np.where(t < T / 2, A, -A)), 'x')
    if name == 'optimized':
        S = build_S(L, len(a_bins)); return looks(S @ a_bins, 'x')
    raise ValueError(name)


def build_S(L, N):
    k = np.arange(L); S = np.zeros((L, N))
    S[k, np.minimum(k * N // (L - 1), N - 1)] = 1.0
    return S


def optimise(T, use_vmax=True, N=30):
    L = int(round(100 * T)) + 1
    S = build_S(L, N); tri = np.tril(np.ones((L, L)), -1)
    Vm = DF * tri @ S            # fine-sample speeds, linear in bin accels
    Xm = DF * tri @ Vm           # fine-sample positions
    li = np.arange(0, L, 10); tl = li * DF; Xl = Xm[li]
    centers = (np.arange(N) + 0.5) * T / N

    def f(a):
        xl = Xl @ a
        return np.mean([np.log(crb_rel(P0N, s, xl, np.zeros_like(xl), tl) ** 2) for s in SCEN])
    cons = [{'type': 'ineq', 'fun': lambda a: VM - Vm @ a},
            {'type': 'ineq', 'fun': lambda a: VM + Vm @ a}] if use_vmax else []
    rng = np.random.default_rng(0)
    starts = [np.where(centers < T / 2, A, -A), A * np.sin(2 * np.pi * centers / T),
              rng.uniform(-A, A, N)]
    best = None
    for a0 in starts:
        r = minimize(f, a0, method='SLSQP', bounds=[(-A, A)] * N, constraints=cons,
                     options={'maxiter': 300, 'ftol': 1e-10})
        ok = (not use_vmax) or np.max(np.abs(Vm @ r.x)) <= VM + 1e-6
        if ok and (best is None or r.fun < best.fun):
            best = r
    return best.x, best.fun


def vmax_of(a_fine):
    return float(np.max(np.abs(DF * np.concatenate(([0.0], np.cumsum(a_fine)[:-1])))))


if __name__ == '__main__':
    out = {}
    enc = encounters()
    R = enc[0]
    # ---- VERIFY 1: accel-only optimum (paper 8 Thm 6 says reverse once, half way, for k=m=2)
    a4, obj4 = optimise(4.0, use_vmax=False)
    cent = (np.arange(30) + 0.5) * 4 / 30
    sw = [round(float(0.5 * (cent[i] + cent[i + 1])) / 4, 3) for i in range(29) if np.sign(a4[i]) != np.sign(a4[i + 1])]
    xl_p, yl_p, tl_p = design('paper_unclamped', 4.0)
    xl_o, _, _ = looks(build_S(401, 30) @ a4, 'x')
    c_paper = crb_rel(P0N, (0, 0), xl_p, 0 * xl_p, tl_p)
    c_opt = crb_rel(P0N, (0, 0), xl_o, 0 * xl_o, tl_p)
    pred = SIG * 6.04 / (np.sqrt(40) * A * 16 * C_REV)
    out['verify1'] = dict(accel_only_sign_changes_at_fraction=sw, paper_vs_opt_obj=[float(np.mean([np.log(crb_rel(P0N, s, xl_p, 0*xl_p, tl_p)**2) for s in SCEN])), float(obj4)],
                          crb_rel_paper_rule_T4=float(c_paper), crb_rel_opt_T4=float(c_opt), paper_formula_rel_T4_R6=float(pred))
    print('VERIFY1', out['verify1'])
    # ---- VERIFY 2: time-to-10% formula, T=(sigma R /(sqrt(10) A c p))^(2/5)
    T10_paper = (SIG * 6.04 / (np.sqrt(10) * A * C_REV * 0.10)) ** 0.4
    print('VERIFY2 paper T for 10% at R=6.04:', round(T10_paper, 3))
    out['T10_paper_formula_R6'] = float(T10_paper)

    # ---- BUILD: optimised combined-limit designs, CRB over encounters
    Tgrid = [2, 3, 4, 5, 6, 7, 8, 10]
    opt_bins = {}
    for T in Tgrid:
        opt_bins[T], _ = optimise(float(T))
    designs = ['hold', 'sine', 'drive', 'paper_clamped', 'paper_unclamped', 'optimized']
    crb_tab = {}
    for d in designs:
        crb_tab[d] = {}
        for T in Tgrid:
            ab = opt_bins[T] if d == 'optimized' else None
            xl, yl, tl = design(d, float(T), ab)
            crb = np.array([crb_rel(enc[1][i], enc[2][i], xl, yl, tl) for i in range(len(R))])
            crb_tab[d][T] = float(np.median(crb))
    out['crb_median'] = crb_tab
    for d in designs:
        print('CRBmed', d, {T: round(v, 4) for T, v in crb_tab[d].items()})
    for T in Tgrid:
        ab = opt_bins[T]
        print('OPT T', T, 'peak |v|', round(vmax_of(build_S(int(100*T)+1, 30) @ ab), 3),
              'max|a|', round(float(np.max(np.abs(ab))), 3),
              'sign changes at', [round((i + 1) * T / 30, 2) for i in range(29) if np.sign(ab[i]) != np.sign(ab[i + 1])])

    # ---- SIMULATE 300 encounters per design and T
    sim_res = {}
    for d in designs:
        sim_res[d] = {}
        for T in (3, 4, 5, 6):
            ab = opt_bins[T] if d == 'optimized' else None
            xl, yl, tl = design(d, float(T), ab)
            crb, err = sim(xl, yl, tl, enc)
            sim_res[d][T] = dict(crb_med=float(np.median(crb)), err_med=float(np.median(err)),
                                 err_p90=float(np.quantile(err, 0.9)), err_rms=float(np.sqrt(np.mean(err**2))),
                                 frac_le10=float(np.mean(err <= 0.10)), crb_med_ratio=float(np.median(err / crb)))
            print('SIM', d, T, {k: round(v, 4) for k, v in sim_res[d][T].items()}, flush=True)
    out['sim'] = sim_res
    json.dump(out, open(OUT + '/results.json', 'w'), indent=1, default=float)
