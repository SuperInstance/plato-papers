"""Paper 8: the best way to push."""
import numpy as np
from math import factorial
from scipy.optimize import minimize
from sight import mine
from style import BLUE, INK, ORANGE, SOFT, plt, save

N = 1200
t = (np.arange(N) + 0.5) / N


def residual(m, k):
    """The matrix from a control u to what is left of its k-fold integral when the best polynomial of degree m is removed."""
    A = np.eye(N)
    for _ in range(k):
        A = np.cumsum(A, 0) / N - A / (2 * N)
    Q = np.linalg.qr(np.vander(t, m + 1))[0]
    return A - Q @ (Q.T @ A)


rms = lambda x: np.sqrt((x**2).mean())
print("best control of size 1: m = degree of what the other could do, k = which derivative of our position we control")
rng = np.random.default_rng(1)
best = {}
for m in range(0, 6):
    for k in range(1, m + 2):
        M = residual(m, k)
        K = M.T @ M
        ends = {}
        for trial in range(300):
            if trial % 2:
                u = np.where(np.searchsorted(np.sort(rng.random(rng.integers(0, 12))), t) % 2, -1.0, 1.0)
            else:
                u = np.where(np.cumsum(rng.normal(size=N)) > 0, 1.0, -1.0)
            while True:
                v = np.where(K @ u >= 0, 1.0, -1.0)
                if (v == u).all():
                    break
                u = v
            s = np.flatnonzero(np.diff(u))
            ends.setdefault(len(s), []).append((rms(M @ u), s))
        c, (value, s) = max(((c, max(e, key=lambda x: x[0])) for c, e in ends.items()), key=lambda x: x[1][0])
        best[m, k] = np.where(np.searchsorted(s, np.arange(N) - 0.5) % 2, -1.0, 1.0)
        print(f"  m={m} k={k}: reversals {c} (m+1-k = {m+1-k}) at {np.round((s+1)/N, 3)}; leaves {value:.3e}; starts that ended elsewhere: {sum(len(e) for x, e in ends.items() if x != c)} of 300")
print("closed forms: hold, m=1 k=2:", 1 / 720**0.5, " tack at half, m=1 k=1:", 1 / 48**0.5,
      " hold, k=m+1:", [f"{factorial(n)/factorial(2*n)/(2*n+1)**.5:.3e}" for n in (1, 2, 3, 4)])

M = residual(1, 2)
K = M.T @ M * N
print("\nkernel of m=1, k=2: smallest value over largest", f"{K.min()/K.max():.1e}", "; clamped bar formula differs by at most", end=" ")
s, x = np.minimum(t[:, None], t), np.maximum(t[:, None], t)
bar = s**2 * (1 - x) ** 2 * (3 * x * (1 - s) - s * (1 - x)) / 6 + 0
print(f"{np.abs(K - bar).max()/bar.max():.1e}", "; value in the middle", round(K[N // 2, N // 2], 6), "= 1/192 =", round(1 / 192, 6))
w, U = np.linalg.eigh(K / N)
print("smallest effort: first note of a bar held at both ends, wavenumber", round(w[-1] ** -0.25, 4), "(textbook 4.7300)")
hold = rms(M @ np.ones(N))
note = U[:, -1] * np.sign(U[N // 2, -1])
print("same energy, hold against the note: %.4f of it" % (hold / rms(M @ (note / rms(note)))))
for name, u in (("push, then the other way, half and half", np.where(t < 0.5, 1.0, -1.0)), ("out and back to the old course (1/4, 1/2, 1/4)", np.where(abs(t - 0.5) < 0.25, -1.0, 1.0)),
                ("push only for the first half", np.where(t < 0.5, 1.0, 0.0)), ("push only for the middle half", np.where(abs(t - 0.5) < 0.25, 1.0, 0.0))):
    q = rms(M @ u) / hold
    print(f"  {name}: {100*q:.0f}% of holding; to make up for it look {q**(-2/5):.2f} times as long")

M2 = residual(2, 2)
print("\nif our accelerometer has an unknown steady error (m=2): holding leaves", f"{rms(M2 @ np.ones(N)):.1e}", ", push and reverse at half", f"{rms(M2 @ best[2, 2]):.4f}")

print("\nhow long to push: across the line, noise 0.2 deg, 2 looks a second")
for R, A, p in ((1750, 0.05, 0.1), (1750, 0.05, 0.03), (10000, 0.05, 0.1), (1750, 0.5, 0.1)):
    print(f"  {R} m off, {A} m/s^2, to {100*p:.0f}%: {(np.radians(0.2) * R * 720**0.5 / (A * p * 2**0.5)) ** 0.4:.0f} s")

print("\nwhen the bearing sweeps: gentle pushes in any direction, best of 40 climbs, nothing assumed about the other's speed")
n, span = 240, 60.0
T = (np.arange(n) + 0.5) / n * span
D = np.tril(np.ones((n, n))) * (span / n)
D = D @ D - D * (span / n) / 2


def gentle(R0, W, closing=np.inf, noise=np.radians(0.2) / 2**0.5):
    """What a gentle push u(t), two numbers a moment, leaves visible once the other's place and speed are fitted.
    closing: how far off we already know its closing speed to be, m/s."""
    P = R0 + T[:, None] * W
    side = np.stack([-P[:, 1], P[:, 0]], 1) / (P**2).sum(1)[:, None]  # radians for a metre
    M = np.concatenate([side[:, [i]] * D for i in (0, 1)], 1)
    e = R0 / np.linalg.norm(R0)
    f = np.array([-e[1], e[0]])
    free = np.stack([side @ f, side @ f * T], 1)
    Q = np.linalg.qr(free)[0]
    last = side @ e * T
    rest = lambda x: x - Q @ (Q.T @ x)
    M, last = rest(M), rest(last)
    per_look = noise / np.sqrt(span / n)
    h = 0 if (last @ last) < 1e-20 else 1 - np.sqrt(1 / (1 + (closing**2) * (last @ last) / per_look**2)) if np.isfinite(closing) else 1
    v = last / max(np.linalg.norm(last), 1e-300)
    return (M - h * np.outer(v, v @ M)) / per_look


def best_gentle(M):
    top = (0, None)
    for _ in range(40):
        u = np.repeat(rng.normal(size=(8, 2)), 30, 0)
        for _ in range(3000):
            v = (M.T @ (M @ u.T.ravel())).reshape(2, n).T
            v /= np.linalg.norm(v, axis=1, keepdims=True)
            done = np.abs(v - u).max() < 1e-9
            u = v
            if done:
                break
        value = np.linalg.norm(M @ u.T.ravel())
        if value > top[0]:
            top = (value, u)
    return top


Z = np.array([0.0, 1500.0]) + T[:, None] * np.array([4.0, -3.0])
e = Z[0] / np.linalg.norm(Z[0])
f = np.array([-e[1], e[0]])
turned = lambda d: d[:, 0] * Z[:, 1] - d[:, 1] * Z[:, 0]
B = np.stack([turned(np.outer(x, v)) for x, v in ((T**0, f), (T, f), (T, e))], 1)
F = np.polynomial.polynomial.polyfit(T / 60, B, 4)
print("  what the other's motion can imitate, as polynomials: largest share beyond t^2", f"{np.abs(F[3:]).max()/np.abs(F).max():.1e}", ", independent:", np.linalg.matrix_rank(F[:3] / np.abs(F).max(0)))

for sweep in (0, 0.01, 1, 10, 30, 60):
    R0 = np.array([0.0, 1500.0])
    W = np.array([1500 * np.tan(np.radians(sweep)) / 60, 0.0])
    M = gentle(R0, W)
    value, u = best_gentle(M)
    flips = np.flatnonzero(np.diff(np.sign(u[3:-3, 0]))) + 3
    held = np.linalg.norm(M @ np.r_[np.ones(n), np.zeros(n)])
    half = np.linalg.norm(M @ np.r_[np.where(T < 30, 1, -1), np.zeros(n)])
    print(f"  bearing sweeps {sweep:g} deg: the best reverses {len(flips)} times, at {np.round((flips+1)/n, 2)}; holding across learns {100*held/value:.1f}% as much, reversing at half {100*half/value:.1f}%")

print("the same with 10 degrees of sweep, if its closing speed is already known to so many m/s:")
W = np.array([1500 * np.tan(np.radians(10)) / 60, 0.0])
for closing in (0, 0.1, 0.3, 1, 3, 10, 30):
    M = gentle(np.array([0.0, 1500.0]), W, closing)
    held = np.linalg.norm(M @ np.r_[np.ones(n), np.zeros(n)])
    half = np.linalg.norm(M @ np.r_[np.where(T < 30, 1, -1), np.zeros(n)])
    fake = 2 * closing * np.radians(10) / 60
    print(f"  {closing:g}: at 0.05 m/s^2, holding gives {100/(0.05*held):.0f}%, reversing {100/(0.05*half):.0f}%; floor for holding 2 x speed x bearing rate / push = {100*fake/0.05:.0f}%")

print("\nholding need not be useless when it is not along the other's track: 1,500 m, 0.05 m/s^2, 0.2 deg, 2 looks a second, 60 s, closing speed unknown")
T = np.linspace(0, 60, 121)
for W in ((8.0, -15.0), (15.0, -20.0), (-7.0, -9.0)):
    P = np.array([0.0, 1500.0]) + T[:, None] * np.array(W)
    hold = np.stack([0.5 * 0.05 * T**2, 0 * T], 1)
    back = np.stack([0.05 * np.where(T < 30, T**2 / 2, 900 - (60 - T) ** 2 / 2), 0 * T], 1)
    e = [100 * np.radians(0.2) * min(mine(P, P - s * a, T) for s in (1, -1)) for a in (hold, back)]
    print(f"  the other moves {W} m/s: holding across {e[0]:.0f}%, reversing half way {e[1]:.0f}%")

print("\nnear by, where nothing is small: best of 12 searches over 20 pushes in any direction, against holding one push across the first line")
T = np.linspace(0, 60, 121)
for R0, W in ((np.array([900.0, 1500.0]), np.array([-7.0, -9.0])), (np.array([0.0, 1500.0]), np.array([8.0, 0.0])), (np.array([0.0, 800.0]), np.array([3.0, -5.0]))):
    for A in (0.02, 0.1, 0.3):
        P = R0 + T[:, None] * W
        def path(th):
            u = A * np.stack([np.cos(th), np.sin(th)], 1)[np.minimum((T / 60 * len(th)).astype(int), len(th) - 1)]
            v = np.cumsum(u, 0) * 0.5
            return np.cumsum(v, 0) * 0.5 - 0.25 * v
        f = lambda th: np.log(mine(P, P - path(th), T))
        side = np.arctan2(R0[1], R0[0]) + np.pi / 2
        held = min(f(np.full(20, side)), f(np.full(20, side + np.pi)))
        one = min((minimize(f, [side + d], method="Nelder-Mead").fun for d in (0, 1.5, 3, 4.5)))
        found = min((minimize(f, side + np.pi * rng.integers(0, 2) + rng.normal(size=20) * (0.3 + rng.random()), method="L-BFGS-B", options={"maxiter": 150}) for _ in range(12)), key=lambda r: r.fun)
        back = min(f(np.r_[np.full(10, side + d), np.full(10, side + d + np.pi)]) for d in (0, np.pi))
        turn = np.degrees(np.ptp(np.unwrap(found.x)))
        print(f"  {np.linalg.norm(R0):.0f} m, {A} m/s^2 (moves us {A*1800:.0f} m): best error is {100*np.exp(found.fun-held):.0f}% of holding across, {100*np.exp(found.fun-back):.0f}% of reversing at half, {100*np.exp(found.fun-one):.0f}% of the best single direction; the best push swings through {turn:.0f} deg")

fig, axes = plt.subplots(2, 3, figsize=(10.5, 4.4), sharex=True, height_ratios=(1, 2.2))
for (m, k), top, bot, name in (((1, 2), axes[0, 0], axes[1, 0], "Engine limits the push:\nhold it"), ((1, 1), axes[0, 1], axes[1, 1], "Speed is the limit:\none tack, half way"),
                               ((2, 2), axes[0, 2], axes[1, 2], "The bearing sweeps:\nreverse half way")):
    u = best[m, k] * best[m, k][0]
    M = residual(m, k)
    a = u.copy()
    for _ in range(k):
        a = np.cumsum(a) / N
    fit = a - M @ u
    top.step(t, u, color=BLUE, where="mid"); top.set(ylim=(-1.4, 1.4), yticks=[]); top.set_title(name)
    top.axhline(0, color=SOFT, linewidth=0.6)
    bot.fill_between(t, a, fit, color=ORANGE, alpha=0.35, linewidth=0)
    bot.plot(t, a, color=BLUE); bot.plot(t, fit, color=SOFT, linestyle="--", linewidth=1.3)
    bot.set(yticks=[], xticks=(0, 0.5, 1), xticklabels=("start", "half", "end")); bot.grid(axis="y", visible=False)
axes[0, 0].set_ylabel("control"); axes[1, 0].set_ylabel("our shift across")
axes[1, 0].annotate("the best that the\nother's motion can\nimitate (dashed)", (0.03, 0.27), color=SOFT, fontsize=9)
axes[1, 1].annotate("the gap is\nwhat you learn", (0.5, 0.1), ha="center", color=INK, fontsize=9)
fig.subplots_adjust(hspace=0.12, wspace=0.12)
save(fig, "8-best-push.png")
