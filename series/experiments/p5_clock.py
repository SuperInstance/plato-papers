"""Paper 5: what a clock gives a pilot, and what it takes a push to know."""
import numpy as np
from style import AQUA, BLUE, INK, ORANGE, SOFT, plt, save

t = np.linspace(0, 60, 121)
R0, W, S = np.array([900.0, 1500.0]), np.array([-7.0, -9.0]), 12.0  # where it is, how it closes, how large it is
cross = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
OWN = {"steady": lambda s: np.zeros((len(s), 2)),
       "a turn": lambda s: np.maximum(0, s - 30)[:, None] * np.array([3.0, -2.0]),
       "thrust": lambda s: 0.05 * s[:, None] ** 2 / 2 * np.array([0.0, 1.0])}


def seen(r0, w, size, own, s=t):
    r = r0 + s[:, None] * w - OWN[own](s) if isinstance(own, str) else r0 + s[:, None] * w - own
    d = np.linalg.norm(r, axis=1)
    return np.degrees(np.arctan2(r[:, 0], r[:, 1])), size / d


print("three worlds, 1, 3 and 10 times as large: largest difference in bearing (deg) and in apparent size (relative)")
for own in OWN:
    a = [seen(k * R0, k * W, k * S, own) for k in (1, 3, 10)]
    print(f"  {own}: {max(np.abs(x[0]-a[0][0]).max() for x in a):.1e}  {max(np.abs(x[1]/a[0][1]-1).max() for x in a):.1e}")

BEAR, SIZE = 0.2, 0.02  # noise of one look: degrees, and share of the size


def misfit(k, own):
    """Best fit of a world k times as large to what is seen: chi-squared per look."""
    b, th = seen(R0, W, S, own)
    x = np.array([*(k * R0), *(k * W)])
    f = lambda x: np.r_[(seen(x[:2], x[2:], k * S, own)[0] - b) / BEAR, (seen(x[:2], x[2:], k * S, own)[1] / th - 1) / SIZE]
    for _ in range(30):
        J = np.stack([(f(x + h) - f(x - h)) / (2 * h.max()) for h in np.eye(4) * [0.1, 0.1, 1e-3, 1e-3]], 1)
        x = x - np.linalg.lstsq(J, f(x), rcond=None)[0]
    return (f(x) ** 2).sum()


def spread(own, upto, sizes=True):
    """Smallest possible error of the distance, relative (Cramer-Rao)."""
    s = t[t <= upto]
    x = np.array([*R0, *W, S])
    def f(x):
        b, th = seen(x[:2], x[2:4], x[4], own, s)
        return np.r_[b / BEAR, np.log(th) / SIZE] if sizes else b / BEAR
    J = np.stack([(f(x + h) - f(x - h)) / (2 * h.max()) for h in np.eye(5) * [0.1, 0.1, 1e-3, 1e-3, 1e-3]], 1)
    J = J * [1000, 1000, 10, 10, 10]
    J = J if sizes else J[:, :4]
    sv = np.linalg.svd(J, compute_uv=False)
    if sv[-1] / sv[0] < 1e-8:
        return np.inf
    C = np.linalg.inv(J.T @ J)[:2, :2] * 1e6
    u = R0 / np.linalg.norm(R0)
    return np.sqrt(u @ C @ u) / np.linalg.norm(R0)


ks = np.geomspace(0.25, 4, 61)
curves = {o: np.array([misfit(k, o) for k in ks]) for o in OWN}
print("misfit of a world twice as large: ", {o: round(float(misfit(2.0, o)), 3) for o in OWN})
fig = plt.figure(figsize=(11.5, 3.9))
ax = fig.add_axes([0.02, 0.12, 0.27, 0.74])
for k, c in ((3, "#c9c9c9"), (2, "#949494"), (1, INK)):
    r = k * (R0 + t[:, None] * W)
    ax.plot(*r.T, color=c); ax.plot(*r[-1], marker="o", color=c, markersize=3 + 3 * k)
    ax.annotate(f"{k}x", k * R0, xytext=(5, 2), textcoords="offset points", color=INK)
for s in (0, 30, 60):
    e = 3 * (R0 + s * W); ax.plot([0, e[0]], [0, e[1]], color=SOFT, linewidth=0.8, linestyle=":")
ax.plot(0, 0, "^", color=INK, markersize=8); ax.set(aspect="equal", xticks=[], yticks=[]); ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Three worlds, one view\n(size, distance, speed)")
ax = fig.add_axes([0.36, 0.15, 0.27, 0.68])
for o, c in (("steady", ORANGE), ("a turn", BLUE), ("thrust", AQUA)):
    ax.plot(ks, curves[o], color=c)
ax.set_xscale("log", base=2); ax.set(ylim=(-6, 150), xlabel="world this many times as large", xticks=(0.25, 0.5, 1, 2, 4), xticklabels=("1/4", "1/2", "1", "2", "4"), title="How badly it fits what was seen")
ax.annotate("steady course:\nfits them all", (0.26, 5), color=INK, fontsize=9)
ax = fig.add_axes([0.71, 0.15, 0.27, 0.68])
T = np.arange(6, 61, 1.0)
for o, c, at in (("a turn", BLUE, (45, 3)), ("thrust", AQUA, (8, 40))):
    ax.plot(T, [100 * min(spread(o, u), 1e9) for u in T], color=c)
ax.set_yscale("log"); ax.set(ylim=(1, 1000), xlabel="seconds of looking", title="Distance known to, %")
ax.axvline(30, color=SOFT, linewidth=1, linestyle="--"); ax.annotate("the turn", (30, 1.15), xytext=(-4, 0), textcoords="offset points", ha="right", color=SOFT)
ax.annotate("thrust", (17, 480), color=INK); ax.annotate("turn", (36, 330), color=INK)
save(fig, "5-one-view.png")
print("distance known after 60 s to (relative):", {o: round(float(spread(o, 60)), 4) for o in OWN})

print("\nbearings alone: the one steady thrust that teaches nothing")
u = np.array([0.0, 1.0])
blind = -2 * cross(R0, W) * cross(W, u) / cross(R0, u) ** 2
def smallest(alpha, course=u, r0=R0, w=W):
    J = []
    a = alpha * t[:, None] ** 2 / 2 * course
    r = r0 + t[:, None] * w - a
    n = np.c_[r[:, 1], -r[:, 0]] / (r**2).sum(1)[:, None]
    J = np.c_[n * 1000, n * t[:, None] * 10]
    s = np.linalg.svd(J, compute_uv=False)
    return s[-1] / s[0]
print(f"  formula: {blind:.6f} m/s^2")
for f in (0, 0.5, 0.99, 1, 1.01, 2, -1):
    print(f"  {f:5} times that: smallest singular value {smallest(f * blind):.1e}")
rng = np.random.default_rng(0)
ok = 0
for _ in range(1000):
    r0, w, c = rng.normal(size=2) * 1000, rng.normal(size=2) * 10, rng.normal(size=2)
    c /= np.linalg.norm(c)
    b = -2 * cross(r0, w) * cross(w, c) / cross(r0, c) ** 2
    ok += smallest(b, c, r0, w) < 1e-4 * smallest(1.5 * b, c, r0, w)
print(f"  random meetings where half as much thrust again tells at least 10,000 times more than the blind one: {ok} of 1000")
meet = -cross(R0, u) / cross(W, u)
print(f"  held on, that thrust brings the two together at {meet:.1f} s: distance then {np.linalg.norm(R0 + meet*W - blind*meet**2/2*u):.1e} m")
print("collision course, bearings alone, course changed at 30 s: smallest singular value")
line = R0 / np.linalg.norm(R0)
for name, dv in (("faster or slower along the line of sight", 3 * line), ("across it", 3 * np.array([line[1], -line[0]]))):
    a = np.maximum(0, t - 30)[:, None] * dv
    r = R0 + t[:, None] * (-15 * line) - a
    n = np.c_[r[:, 1], -r[:, 0]] / (r**2).sum(1)[:, None]
    s = np.linalg.svd(np.c_[n * 1000, n * t[:, None] * 10], compute_uv=False)
    print(f"  {name}: {s[-1]/s[0]:.1e}")
    q = lambda k: seen(k * R0, k * (-15 * line), k * S, a)[1]
    print(f"     with apparent size as well, a world twice as large looks different by up to {100*np.abs(q(2)/q(1)-1).max():.0f}%")

print("\ntime to contact in three worlds, from apparent size and a clock (0.02 mrad noise, 10 looks a second for 4 s)")
for k in (0.1, 1, 10):
    for left in (40, 10):
        s = np.arange(-4, 0.01, 0.1)
        est = []
        for _ in range(500):
            th = 12 * k / (10 * k * (left - s)) + rng.normal(0, 2e-5, len(s))
            p = np.polyfit(s, 1 / th, 1)
            est.append(-p[1] / p[0])
        print(f"  {k}x, {left} s left: {np.mean(est):.2f} +- {np.std(est):.2f}")
