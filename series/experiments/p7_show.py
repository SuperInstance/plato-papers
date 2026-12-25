"""Paper 7: a manoeuvre teaches exactly as much as it shows."""
import numpy as np
from scipy.optimize import least_squares
from sight import across, angle, his, mine
from style import BLUE, INK, ORANGE, SOFT, plt, save

rng = np.random.default_rng(0)


def hidden(r, t, degree):
    """How far the look of r is from what some motion of this degree could imitate: 0 is perfect."""
    P = np.stack([(t / t[-1]) ** i for i in range(degree + 1)], 1)
    J = np.einsum("nij,nk->nijk", across(r), P).reshape(len(t) * r.shape[1], -1)
    s = np.linalg.svd(J, compute_uv=False)
    return s[-1] / s[0]


print("the law, 1,000 random encounters each: median and extreme of the measure (0 means the scale is hidden)")
t = np.linspace(0, 1, 60)
for dim in (2, 3):
    for degree in (1, 2):
        blind, open_ = [], []
        for _ in range(1000):
            delta = np.stack([t**i for i in range(degree + 1)], 1) @ rng.normal(size=(degree + 1, dim)) + 3 * np.eye(dim)[0]
            wiggle = np.exp(0.6 * np.sin(2 * np.pi * (rng.random() * 2 * t + rng.random())))
            blind.append(hidden(delta * wiggle[:, None], t, degree))
            side = np.sin(2 * np.pi * (rng.random() * 2 * t + rng.random()))[:, None] * rng.normal(size=dim) * 0.3
            open_.append(hidden(delta * wiggle[:, None] + side, t, degree))
        print(f"  {dim} dimensions, the other's motion of degree {degree}: along the sight line, largest {max(blind):.1e}; with a sideways part, smallest {min(open_):.1e}, median {np.median(open_):.1e}")


print("\nmy relative error times his sigmas, for the same noise and the same looks (1 is the claim)")
t = np.linspace(0, 60, 121)
cloud = {}
for size in (0.001, 0.01, 0.03, 0.1, 0.3):
    out = []
    while len(out) < 300:
        p0 = np.array([0.0, 1000.0])
        w = rng.normal(size=2) * 6
        p = p0 + t[:, None] * w
        shape = np.cumsum(np.cumsum(np.repeat(rng.normal(size=(6, 2)), 21, 0)[:121], 0), 0)
        a = shape / np.abs(shape).max() * size * 1000
        if np.linalg.norm(p, axis=1).min() < 300 or np.linalg.norm(p - a, axis=1).min() < 300:
            continue
        out.append((mine(p, p - a, t), his(p, p - a, t)))
    out = np.array(out)
    cloud[size] = out
    q = np.percentile(out.prod(1), [5, 50, 95])
    print(f"  push moves us by {100*size:g}% of the distance: 5, 50, 95 percent of cases below {q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f}")

print("bearing standing still, a push across of 0.05 m/s^2: my error times his sigmas, for the distance")
p = np.array([0.0, 1000.0]) + t[:, None] * np.array([0.0, -8.0])
a = np.stack([0.5 * 0.05 * t**2, 0 * t], 1) * 0.01
e = np.array([mine(p, p - a, t, i) for i in range(len(t))]) * his(p, p - a, t)
print(f"  at the start {e[0]:.2f}, at the best moment ({t[e.argmin()]:.0f} s) {e.min():.4f}, at the end {e[-1]:.2f}")

print("looking for the most that can be learned while showing the least: smallest product found (both at least 300 m apart)")
from scipy.optimize import minimize


def product(z, size, full=False):
    w, shape = z[:2] * 6, np.cumsum(np.cumsum(np.repeat(z[2:].reshape(6, 2), 21, 0)[:121], 0), 0)
    p = np.array([0.0, 1000.0]) + t[:, None] * w
    a = shape / np.abs(shape).max() * size * 1000
    r = p - a
    sweep = np.degrees(abs(angle(p[:1], p[-1:])[0]))
    if min(np.linalg.norm(p, axis=1).min(), np.linalg.norm(r, axis=1).min()) < 300 or sweep < 5:
        return 9.0
    return mine(p, r, t) * his(p, r, t)


for size in (0.01, 0.03, 0.1):
    tries = [rng.normal(size=14) for _ in range(200)]
    tries = sorted(tries, key=lambda z: product(z, size))[:4]
    low = min(minimize(product, z, args=(size,), method="Nelder-Mead", options={"maxfev": 1200}).fun for z in tries)
    print(f"  push moves us by {100*size:g}%: {low:.2f}")

# Does an estimator reach it? One encounter, many noisy tries
p = np.array([0.0, 1000.0]) + t[:, None] * np.array([3.0, -2.0])
a = np.stack([0.5 * 0.05 * t**2, 0 * t], 1)
sigma = np.radians(0.1)
bound = mine(p, p - a, t) * sigma
got = []
for _ in range(1000):
    see = np.arctan2(*(p - a).T) + rng.normal(0, sigma, len(t))
    f = lambda x: np.arctan2(*(x[:2] * 1000 + t[:, None] * x[2:] * 10 - a).T) - see
    x = least_squares(f, [0, 1, 0.3, -0.2]).x
    got.append(np.log(np.linalg.norm(x[:2])))
print(f"\na real estimate, 1,000 tries at 0.1 degrees of noise: spread of ln(distance) {np.std(got):.4f}, promised {bound:.4f}; his best sigmas {his(p, p - a, t)/sigma:.1f}, product {np.std(got)*his(p, p - a, t)/sigma:.3f}")

# A wild weave that teaches nothing, and a gentle curve that does
T = np.linspace(0, 240, 241)
P = np.array([-700.0, 1500.0]) + T[:, None] * np.array([6.0, 0.5])
home = T[:, None] * np.array([1.0, 2.0])
delta = P - home
weave = P - delta * (1 + 0.16 * np.sin(2 * np.pi * T / 80))[:, None]
curve = home + np.stack([0.5 * 0.01 * T**2, 0 * T], 1)
for name, own in (("weave along the sight line", weave), ("gentle curve", curve)):
    push = np.linalg.norm(np.gradient(np.gradient(own, T, axis=0), T, axis=0)[2:-2], axis=1).max()
    e = mine(P, P - own, T) * sigma
    print(f"{name}: strongest push {push:.3f} m/s^2, off the steady course by up to {np.linalg.norm(own-home, axis=1).max():.0f} m; hidden measure {hidden(P-own, T, 1):.1e}; distance known to {'nothing' if hidden(P-own, T, 1) < 1e-9 else f'{100*e:.1f}%'}; his sigmas {his(P, P-own, T)/sigma:.2g}")

fig = plt.figure(figsize=(11, 4.6))
ax = fig.add_axes([0.03, 0.05, 0.42, 0.84])
for i in range(0, 241, 24):
    ax.plot(*np.stack([weave[i], P[i]]).T, color="#dddddd", linewidth=0.8)
ax.plot(*P.T, color=INK); ax.annotate("the other", P[-1], xytext=(-4, 7), textcoords="offset points", ha="right", color=INK)
ax.plot(*weave.T, color=ORANGE); ax.plot(*curve.T, color=BLUE)
ax.annotate("wild weave:\nteaches nothing", weave[25], xytext=(-10, -8), textcoords="offset points", ha="right", color=INK)
ax.annotate("gentle curve:\nteaches", curve[150], xytext=(12, -14), textcoords="offset points", color=INK)
ax.set(aspect="equal", xticks=[], yticks=[]); ax.grid(False)
ax.margins(0.12)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Two ways to leave a steady course")
ax = fig.add_axes([0.55, 0.14, 0.43, 0.75])
for size, o in cloud.items():
    ax.plot(o[:, 1] / sigma, 100 * o[:, 0] * sigma, "o", color=BLUE, markersize=2.5, alpha=0.5, markeredgewidth=0)
x = np.array([0.02, 300])
ax.plot(x, 100 / x, color=SOFT, linewidth=1, linestyle="--")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set(xlabel="how sure he can be that we turned, sigmas", xlim=(0.02, 300), ylim=(0.3, 5000), title="1,500 random manoeuvres: my error of the distance, %")
ax.annotate("error x sigmas = 1", (0.05, 2000), xytext=(14, 4), textcoords="offset points", color=SOFT)
save(fig, "7-show.png")
