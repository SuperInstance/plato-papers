"""Paper 2: an address that no two machines can disagree about."""
import sys
from pathlib import Path

import numpy as np
from style import BLUE, INK, ORANGE, plt, save

sys.path.insert(0, str(Path(__file__).parent))
import golden_cells as g  # the reference version from constraint-theory-core/tools

PHI = (1 + 5**0.5) / 2
ROWS = np.array([[[c[0] + c[1] * PHI for c in row] for row in t] for t in g.ROWS])


def machine(D, level, dtype, habit):
    """The same recipe in floating point. `habit` is the order in which a machine happens to add three products."""
    M = (ROWS / np.abs(ROWS).max()).astype(dtype)
    d = D.astype(dtype)
    p = M[None] * d[:, None, None, :]
    w = (p[..., 0] + p[..., 1]) + p[..., 2] if habit == 0 else p[..., 0] + (p[..., 1] + p[..., 2])
    ok = (w >= 0).all(2)
    face = np.where(ok.any(1), ok.argmax(1), w.min(2).argmax(1))
    w = w[np.arange(len(d)), face]
    S = (w[:, 0] + w[:, 1]) + w[:, 2] if habit == 0 else w[:, 0] + (w[:, 1] + w[:, 2])
    path = face.astype(np.uint64)
    for _ in range(level):
        t = w * 2
        up = t >= S[:, None]
        c = np.where(up.any(1), up.argmax(1), 3)
        w = np.where((c == 3)[:, None], S[:, None] - t, t)
        k = np.where(c < 3)[0]
        w[k, c[k]] -= S[k]
        path = path << np.uint64(2) | c.astype(np.uint64)
    return path | np.uint64(level << 59)


rng = np.random.default_rng(0)
D = rng.integers(-(2**24), 2**24, (20_000, 3))
levels = range(8, 25, 2)
apart, wrong = [], []
for n in levels:
    a, b = machine(D, n, np.float32, 0), machine(D, n, np.float32, 1)
    exact = np.array([g.cell(tuple(map(int, d)), n) for d in D[:4000]], np.uint64)
    apart.append(100 * (a != b).mean())
    wrong.append(100 * (a[:4000] != exact).mean())
print("level, two 32-bit machines give different addresses %, one of them is wrong %:")
for n, x, y in zip(levels, apart, wrong):
    print(f"  {n}: {x:.2f} {y:.2f}")

# The value stays as large as it was; its two whole numbers grow by one bit a cut
def widths(d, level):
    for three in g.ROWS:
        w = [(sum(c[0] * x for c, x in zip(r, d)), sum(c[1] * x for c, x in zip(r, d))) for r in three]
        if not any(map(g.negative, w)):
            break
    whole = g.add(g.add(w[0], w[1]), w[2])
    out = [max(abs(x) for y in w for x in y).bit_length()]
    for _ in range(level):
        two = [g.add(x, x) for x in w]
        i = next((i for i in range(3) if not g.negative(g.add(two[i], whole, -1))), 3)
        w = [g.add(whole, x, -1) for x in two] if i == 3 else two
        if i < 3:
            w[i] = g.add(w[i], whole, -1)
        out.append(max(abs(x) for y in w for x in y).bit_length())
    return out
W = np.array([widths(tuple(map(int, d)), 24) for d in D[:500]])
print("largest whole number, bits, after 0, 8, 16, 24 cuts (inputs of 24 bits):", W[:, [0, 8, 16, 24]].max(0))
many = [g.cell(tuple(map(int, d)), 24) == g.cell(tuple(7919 * int(x) for x in d), 24) for d in D[:2000]]
print("directions 7,919 times as long that get the same address:", sum(many), "of", len(many))

# Evenness: every triangle seen from the middle
def unit(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)
def cut(tri, n):
    for _ in range(n):
        a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        tri = np.concatenate([np.stack(x, 1) for x in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (bc, ca, ab))])
    return tri
def area(tri):
    a, b, c = (unit(tri[:, i]) for i in range(3))
    dot = lambda u, v: (u * v).sum(1)
    return 2 * np.arctan2(np.abs(dot(a, np.cross(b, c))), 1 + dot(a, b) + dot(b, c) + dot(c, a))
val = lambda v: np.array([[x + y * PHI for x, y in p] for p in v])
C, V = val(g.TABLES["peaks"]), val(g.TABLES["corners"])
pyramid = np.array([[C[p] * 10, V[q] * 11, V[r] * 11] for p, q, r in g.TABLES["triangles"]])
edge = np.sort(np.linalg.norm(C[:, None] - C[None], axis=2), 1)[0, 1]
near = lambda i, j: abs(np.linalg.norm(C[i] - C[j]) - edge) < 1e-9
twenty = np.array([[C[i], C[j], C[k]] for i in range(12) for j in range(i) for k in range(j) if near(i, j) and near(j, k) and near(i, k)])
out = {}
for name, t, n in (("icosahedron, 20 faces", twenty, 5), ("with pyramids, 60 faces", pyramid, 4)):
    a = area(cut(t, n)); out[name] = (cut(t, n), a / a.mean())
    print(f"{name}: {len(a)} cells, largest / smallest {a.max()/a.min():.3f}, total / 4 pi {a.sum()/4/np.pi:.9f}")
    e = t[0]; N = np.cross(e[1] - e[0], e[2] - e[0]); d = abs(e[0] @ N) / np.linalg.norm(N)
    print(f"   (farthest corner / distance of the face)^3 = {(np.linalg.norm(e, axis=1).max()/d)**3:.3f}")

fig = plt.figure(figsize=(11, 4))
view = unit(np.array([0.35, -0.8, 0.5]))
side = unit(np.cross([0, 0, 1], view)); up = np.cross(view, side)
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
cmap = LinearSegmentedColormap.from_list("d", [BLUE, "#f0f0f0", ORANGE])
for i, (name, (t, a)) in enumerate(out.items()):
    ax = fig.add_axes([0.02 + 0.29 * i, 0.02, 0.28, 0.84])
    u = unit(t); front = (u.mean(1) @ view) > 0.02
    xy = np.stack([u[front] @ side, u[front] @ up], -1)
    pc = PolyCollection(xy, array=a[front], cmap=cmap, norm=TwoSlopeNorm(1, 0.65, 1.45), edgecolor="white", linewidth=0.25)
    ax.add_collection(pc); ax.set(xlim=(-1.02, 1.02), ylim=(-1.02, 1.02), aspect="equal"); ax.set_axis_off()
    ax.set_title(f"{name}\nlargest cell {a.max()/a.min():.2f} x the smallest")
bar = fig.colorbar(pc, cax=fig.add_axes([0.60, 0.15, 0.010, 0.6])); bar.set_label("area / average"); bar.outline.set_visible(False)
ax = fig.add_axes([0.73, 0.15, 0.26, 0.66])
ax.plot(list(levels), apart, "-o", color=ORANGE, markersize=4); ax.plot(list(levels), [0] * len(levels), "-o", color=BLUE, markersize=4)
ax.annotate("two 32-bit machines", (levels[-1], apart[-1]), xytext=(-8, 2), textcoords="offset points", ha="right", color=INK)
ax.annotate("whole numbers", (levels[0], 0), xytext=(-4, 7), textcoords="offset points", color=INK)
ax.set(xlabel="times the triangle was cut", title="Directions that get\ntwo different addresses, %")
save(fig, "2-cells.png")
