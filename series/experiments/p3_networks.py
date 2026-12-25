"""Paper 3: which part of a network's numbers says something."""
import hashlib

import numpy as np
import torch
from sklearn.datasets import load_digits
from style import AQUA, BLUE, INK, ORANGE, plt, save

torch.set_num_threads(2)
X, y = load_digits(return_X_y=True)
order = np.random.default_rng(0).permutation(len(X))
X, y = X[order] / 16, y[order]
Xt, yt, Xv, yv = X[:1300], y[:1300], X[1300:], y[1300:]
ACT = {"ReLU": lambda x: np.maximum(0, x), "leaky ReLU": lambda x: np.where(x > 0, x, 0.1 * x), "tanh": np.tanh,
       "SiLU": lambda x: x / (1 + np.exp(-x))}
TORCH = {"ReLU": torch.nn.ReLU, "leaky ReLU": lambda: torch.nn.LeakyReLU(0.1), "tanh": torch.nn.Tanh, "SiLU": torch.nn.SiLU}


def train(act, widths, seed):
    torch.manual_seed(seed)
    sizes, parts = [64, *widths, 10], []
    for i, (a, b) in enumerate(zip(sizes, sizes[1:])):
        parts += [torch.nn.Linear(a, b)] + ([TORCH[act]()] if i < len(widths) else [])
    net = torch.nn.Sequential(*parts)
    opt = torch.optim.Adam(net.parameters(), 2e-3)
    A, B = torch.tensor(Xt, dtype=torch.float32), torch.tensor(yt)
    for _ in range(60):
        for i in torch.randperm(len(A)).split(64):
            opt.zero_grad()
            torch.nn.functional.cross_entropy(net(A[i]), B[i]).backward()
            opt.step()
    return [(p.weight.detach().numpy().astype(float), p.bias.detach().numpy().astype(float)) for p in net if hasattr(p, "weight")]


def run(net, act, x=Xv):
    for W, b in net[:-1]:
        x = ACT[act](x @ W.T + b)
    return x @ net[-1][0].T + net[-1][1]


def accuracy(net, act):
    return 100 * (run(net, act).argmax(1) == yv).mean()


def scale(net, k, a):
    """Multiply what enters each neuron of hidden layer k by a, and divide what leaves it."""
    net = list(net)
    (W, b), (V, c) = net[k], net[k + 1]
    net[k], net[k + 1] = (W * a[:, None], b * a), (V / a, c)
    return net


def shuffle(net, k, p):
    net = list(net)
    (W, b), (V, c) = net[k], net[k + 1]
    net[k], net[k + 1] = (W[p], b[p]), (V[:, p], c)
    return net


def disguise(net, rng, order=True, spread=1.5):
    for k in range(len(net) - 1):
        n = len(net[k][1])
        net = scale(net, k, np.exp(rng.normal(0, spread, n)))
        if order:
            net = shuffle(net, k, rng.permutation(n))
    return net


def balance(net, rounds=2000):
    """The one version with the smallest sum of squares: what enters each neuron is as large as what leaves it."""
    for r in range(rounds):
        worst = 0
        for k in range(len(net) - 1):
            into = np.sqrt((net[k][0] ** 2).sum(1) + net[k][1] ** 2)
            out = np.linalg.norm(net[k + 1][0], axis=0)
            a = np.where((into > 0) & (out > 0), np.sqrt(out / np.where(into > 0, into, 1)), 1)
            net = scale(net, k, a)
            worst = max(worst, np.abs(a - 1).max())
        if worst < 1e-15:
            break
    return net


def canonical(net):
    net = balance(net)
    for k in range(len(net) - 1):
        net = shuffle(net, k, np.argsort((net[k][0] ** 2).sum(1) + net[k][1] ** 2, kind="stable"))
    return net


def fingerprint(net):
    h = hashlib.sha256()
    for W, b in net:
        h.update(np.rint(np.c_[W, b] * 1e6).astype("<i8").tobytes())
    return h.hexdigest()[:12]


def store(net, bits):
    top = 2 ** (bits - 1) - 1
    return [(np.rint(W / np.abs(W).max() * top) / top * np.abs(W).max(), b) for W, b in net]


print("activation, hidden layers | accuracy | after rescaling: largest change of an output, accuracy | 4 bits: as trained, rescaled, rescaled then balanced (mean, worst of 5)")
first = None
bars = {}
for act in ACT:
    for widths in ((64,), (128, 128), (64, 64, 64, 64)):
        rows = []
        for seed in range(5):
            net = train(act, widths, seed)
            wild = disguise(net, np.random.default_rng(100 + seed), order=False)
            a, b = run(net, act), run(wild, act)
            back = balance(wild)
            rows.append((accuracy(net, act), np.abs(a - b).max() / np.abs(a).max(), accuracy(wild, act),
                         accuracy(store(net, 4), act), accuracy(store(wild, 4), act), accuracy(store(back, 4), act)))
            if act == "ReLU" and widths == (128, 128) and seed == 0:
                first = net
        r = np.array(rows)
        print(f"{act}, {widths} | {r[:,0].mean():.1f} | {r[:,1].max():.1e}, {r[:,2].mean():.1f} | {r[:,3].mean():.1f} ({r[:,3].min():.1f}), {r[:,4].mean():.1f} ({r[:,4].min():.1f}), {r[:,5].mean():.1f} ({r[:,5].min():.1f})")
        if act == "ReLU":
            bars[len(widths)] = r[:, 3:]

print("\nfingerprints of one network in 200 disguises (rescaled by random factors and shuffled)")
rng = np.random.default_rng(7)
raw, seen, apart = set(), set(), 0
base = canonical(first)
for _ in range(200):
    d = disguise(first, rng)
    raw.add(fingerprint(d))
    c = canonical(d)
    seen.add(fingerprint(c))
    apart = max(apart, max(np.abs(u - v).max() for (u, _), (v, _) in zip(c, base)))
print(f"  as stored: {len(raw)} different; in canonical form: {len(seen)} different; canonical forms differ by at most {apart:.1e}")
hit = [(W.copy(), b.copy()) for W, b in first]
hit[1][0][3, 5] *= 1.01
print("  one weight of the 26,122 made 1% larger: fingerprint", fingerprint(canonical(hit)), "against", fingerprint(base))
print("  five networks trained from other seeds:", len({fingerprint(canonical(train('ReLU', (128, 128), s))) for s in range(1, 6)}), "different, none of them the first:", fingerprint(base) not in {fingerprint(canonical(train('ReLU', (128, 128), s))) for s in range(1, 6)})

twice = [first[0], (first[1][0] * 2, first[1][1]), first[2]]
print(f"  the middle matrix doubled: every cross ratio the same, an output changes by up to {100*np.abs(run(twice,'ReLU')-run(first,'ReLU')).max()/np.abs(run(first,'ReLU')).max():.0f}% of the largest")

print("\nmixing a network with itself in disguise, half and half: accuracy %")
mean = lambda a, b, t=0.5: [((1 - t) * W + t * V, (1 - t) * p + t * q) for (W, p), (V, q) in zip(a, b)]
got = []
for s in range(50):
    r = np.random.default_rng(1000 + s)
    d, e = disguise(first, r, spread=0.5), disguise(first, r, spread=0.5)
    got.append((accuracy(mean(d, e), "ReLU"), accuracy(mean(canonical(d), canonical(e)), "ReLU")))
g = np.array(got)
print(f"  as stored: mean {g[:,0].mean():.1f}, from {g[:,0].min():.1f} to {g[:,0].max():.1f}; canonical: from {g[:,1].min():.1f} to {g[:,1].max():.1f}; the network itself {accuracy(first,'ReLU'):.1f}")
other = train("ReLU", (128, 128), 1)
print(f"  a limit: two networks from different seeds, canonical, mixed: {accuracy(mean(canonical(first), canonical(other)), 'ReLU'):.1f}")

W, V = first[1][0], disguise(first, np.random.default_rng(3), order=False)[1][0]
i = rng.integers(0, 128, (200_000, 4))
cr = lambda M: M[i[:, 0], i[:, 1]] * M[i[:, 2], i[:, 3]] / (M[i[:, 0], i[:, 3]] * M[i[:, 2], i[:, 1]])
print(f"\ncross ratios of 200,000 rectangles: largest relative change under rescaling {np.abs(cr(V)/cr(W)-1).max():.1e}")

# The picture: one function, three sets of numbers, and the form they share
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list("d", [BLUE, "#f7f7f7", ORANGE])
fig, axes = plt.subplots(2, 3, figsize=(9, 6.2))
for j, (name, n) in enumerate((("as trained", first), ("disguise A", disguise(first, np.random.default_rng(1)))
                               , ("disguise B", disguise(first, np.random.default_rng(2))))):
    for ax, m, label in ((axes[0, j], n, name), (axes[1, j], canonical(n), "its canonical form")):
        M = m[1][0][:48, :48]
        lim = np.abs(M).max()
        ax.imshow(M, cmap=cmap, vmin=-lim, vmax=lim, interpolation="nearest")
        ax.set(xticks=[], yticks=[]); ax.grid(False)
        ax.set_title(f"{label}\n{fingerprint(m)}", fontsize=10)
        for s in ax.spines.values(): s.set_visible(False)
save(fig, "3-one-function.png")

fig, ax = plt.subplots(figsize=(7.5, 3))
for g, (depth, r) in enumerate(bars.items()):
    for j, (c, n) in enumerate(((AQUA, "as trained"), (ORANGE, "rescaled"), (BLUE, "rescaled, then balanced"))):
        ax.bar(g + (j - 1) * 0.26, r[:, j].mean(), 0.24, color=c, label=n if g == 0 else None)
        ax.plot([g + (j - 1) * 0.26] * 5, r[:, j], "o", color=INK, markersize=2.5)
ax.set(xticks=range(3), xticklabels=[f"{d} hidden layer{'s' if d > 1 else ''}" for d in bars], ylim=(0, 100), title="Accuracy after storing at 4 bits, % (dots: five networks each)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncols=3); ax.grid(axis="x", visible=False)
save(fig, "3-four-bits.png")
