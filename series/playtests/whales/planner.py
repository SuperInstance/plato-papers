import numpy as np
from scipy.optimize import least_squares

SIG = np.deg2rad(0.2)      # bearing noise, 1 sigma
RATE = 2.0                 # bearings per second
A = 0.05                   # own sideways acceleration limit, m/s^2
U = 2.0                    # own forward speed (assumed, quiet boat), m/s
TMAX = 180.0
TG = np.arange(0, TMAX + 1e-9, 1.0 / RATE)
GEOM = {
    'cross': np.array([1500.0, 0.0, 0.0, 2.0]),   # crosses the bow
    'head':  np.array([1500.0, 0.0, -2.0, 0.0]),  # comes straight at us
}


def own_a(fam, p, T, e):
    """Our departure from a steady course, a(0)=a'(0)=0. e = unit LOS at t=0."""
    perp = np.array([-e[1], e[0]])
    if fam == 'none':
        return np.zeros((len(T), 2))
    if fam == 'hold':
        Tp = p
        s = np.where(T <= Tp, 0.5 * A * T**2, 0.5 * A * Tp**2 + A * Tp * (T - Tp))
        return np.outer(s, perp)
    if fam == 'reverse':
        Tp = p
        h = Tp / 2
        s2 = 0.5 * A * h**2 + A * h * (T - h) - 0.5 * A * (T - h)**2
        s = np.where(T <= h, 0.5 * A * T**2, np.where(T <= Tp, s2, A * h**2))
        return np.outer(s, perp)
    if fam == 'weave':            # surge along the line of sight, omega = p
        om = p
        s = (A / om**2) * (1 - np.cos(om * T))
        return np.outer(s, e)
    raise ValueError(fam)


def course_deg(fam, p):
    """Noticeability proxy: heading change (sideways) or speed change angle (weave)."""
    if fam == 'none':
        return 0.0
    if fam == 'hold':
        return np.degrees(np.arctan(A * p / U))
    if fam == 'reverse':
        return np.degrees(np.arctan(A * p / 2 / U))
    if fam == 'weave':
        return np.degrees(np.arctan((A / p) / U))


def rel(th, T, a):
    return th[:2][None, :] + T[:, None] * th[2:][None, :] - a


def res(th, T, a, bobs):
    r = rel(th, T, a)
    d = np.arctan2(r[:, 1], r[:, 0]) - bobs
    return ((d + np.pi) % (2 * np.pi) - np.pi) / SIG


def jac(th, T, a, bobs=None):
    r = rel(th, T, a)
    x, y = r[:, 0], r[:, 1]
    q = x * x + y * y
    dx, dy = -y / q, x / q
    return np.stack([dx, dy, T * dx, T * dy], axis=1) / SIG


def pred_rel(th, T, a):
    """Cramer-Rao std of distance / distance, from the paper-style Fisher information."""
    R = np.hypot(th[0], th[1])
    D = np.array([R, R, R / T[-1], R / T[-1]])   # scale parameters to natural units
    Js = jac(th, T, a) * D[None, :]
    Fs = Js.T @ Js
    ev = np.linalg.eigvalsh(Fs)
    if ev[0] < 1e-12 * ev[-1]:
        return np.inf
    C = D[:, None] * np.linalg.inv(Fs) * D[None, :]
    g = np.array([th[0] / R, th[1] / R, 0, 0])
    return np.sqrt(g @ C @ g) / R


def candidates(budget):
    out = [('none', 0.0, 30.0)]
    for Tobs in [30, 60, 90, 120, 150, 180]:
        for Tp in np.arange(1, Tobs, 1.0):
            for fam, lim in [('hold', U * np.tan(np.radians(budget)) / A),
                             ('reverse', 2 * U * np.tan(np.radians(budget)) / A)]:
                if Tp <= lim + 1e-9:
                    out.append((fam, Tp, float(Tobs)))
        wmin = A / (U * np.tan(np.radians(budget)))
        for om in np.geomspace(max(wmin, 2 * np.pi / 60), 2 * np.pi / 20, 25):
            if om >= wmin:
                out.append(('weave', om, float(Tobs)))
    return out


def plan(budget):
    best = None
    for fam, p, Tobs in candidates(budget):
        T = TG[TG <= Tobs + 1e-9]
        worst = 0.0
        for g in GEOM.values():
            R = np.hypot(g[0], g[1])
            e = g[:2] / R
            a = own_a(fam, p, T, e)
            worst = max(worst, pred_rel(g, T, a))
        if best is None or worst < best[0]:
            best = (worst, fam, p, Tobs)
    return best


def draw(kind, n, rng):
    out = []
    for _ in range(n):
        R = rng.uniform(1300, 1700)
        v = rng.uniform(1, 3)
        if kind == 'cross':
            b0 = np.deg2rad(rng.uniform(-10, 10))
            e = np.array([np.cos(b0), np.sin(b0)])
            perp = np.array([-e[1], e[0]]) * rng.choice([-1, 1])
            ang = np.deg2rad(rng.uniform(-15, 15))
            d = np.cos(ang) * perp + np.sin(ang) * e
            w = v * d
        else:
            b0 = np.deg2rad(rng.uniform(-3, 3))
            e = np.array([np.cos(b0), np.sin(b0)])
            psi = np.deg2rad(rng.uniform(-3, 3))
            d = np.array([np.cos(psi) * e[0] - np.sin(psi) * e[1],
                          np.sin(psi) * e[0] + np.cos(psi) * e[1]])
            w = -v * d
        out.append(np.concatenate([R * e, w]))
    return out


def fit(bobs, T, a):
    b = bobs[0]
    best = None
    for Rg in [1000.0, 2500.0]:
        for w in [(0, 0), (0, 2), (0, -2), (-2, 0), (2, 0)]:
            th0 = np.array([Rg * np.cos(b), Rg * np.sin(b), w[0], w[1]], float)
            try:
                s = least_squares(res, th0, jac=jac, args=(T, a, bobs), method='lm', max_nfev=300)
            except Exception:
                continue
            if best is None or s.cost < best.cost:
                best = s
    return best.x


def run(fam, p, Tobs, kind, n=300, seed=0):
    rng = np.random.default_rng(seed)
    T = TG[TG <= Tobs + 1e-9]
    err, prom = [], []
    for th in draw(kind, n, rng):
        R = np.hypot(th[0], th[1])
        e = th[:2] / R
        a = own_a(fam, p, T, e)
        r = rel(th, T, a)
        btrue = np.arctan2(r[:, 1], r[:, 0])
        bobs = btrue + SIG * rng.standard_normal(len(T))
        th_hat = fit(bobs, T, a)
        err.append((np.hypot(th_hat[0], th_hat[1]) - R) / R)
        prom.append(pred_rel(th, T, a))
    err = np.array(err)
    prom = np.array(prom)
    z = np.abs(err) / prom
    return dict(med_abs=np.median(np.abs(err)), p90_abs=np.percentile(np.abs(err), 90),
                rms=np.sqrt(np.mean(err**2)), pred_med=np.median(prom),
                within1=np.mean(z <= 1.0), calib=np.sqrt(np.mean(z**2)))


if __name__ == '__main__':
    import sys
    mode = sys.argv[1]
    if mode == 'plan':
        for budget in [2, 5, 10, 20, 45]:
            worst, fam, p, Tobs = plan(budget)
            ex = []
            for name, g in GEOM.items():
                T = TG[TG <= Tobs + 1e-9]
                R = np.hypot(g[0], g[1])
                a = own_a(fam, p, T, g[:2] / R)
                ex.append(f"{name}={pred_rel(g, T, a)*100:.2f}%")
            print(f"budget {budget:>2} deg: {fam} p={p:.1f} Tobs={Tobs:.0f} worst={worst*100:.2f}%  "
                  + " ".join(ex) + f"  course={course_deg(fam,p):.1f}deg")
        for fam in ['none', 'hold', 'reverse', 'weave']:
            for name, g in GEOM.items():
                T = TG[TG <= 120 + 1e-9]
                R = np.hypot(g[0], g[1])
                a = own_a(fam, 6.0 if fam != 'weave' else 2*np.pi/60, T, g[:2] / R)
                print('fixed', fam, name, f"{pred_rel(g, T, a)*100:.2f}%")
    else:
        fam, p, Tobs = mode, float(sys.argv[2]), float(sys.argv[3])
        for kind in ['cross', 'head']:
            print(kind, run(fam, p, Tobs, kind))
