"""Paper 1: a rotation is a room and a place in it."""
import numpy as np
from geometry import FACES, SIXTY, STEPS, between, climb, from_rooms, qmul, random_turns, rooms, smallest_three
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull, HalfspaceIntersection
from style import AQUA, BLUE, INK, ORANGE, SOFT, plt, save

rng = np.random.default_rng(1)

# The room really is a dodecahedron: where do rotations nearest to "no turn" lie?
q = random_turns(400_000, rng)
own = np.abs(q @ SIXTY.T).argmax(1) == np.where((SIXTY == [1, 0, 0, 0]).all(1))[0][0]
r = q[own] * np.sign(q[own][:, :1])
t = r[:, 1:] / r[:, :1]  # seen from the middle, great spheres become planes
reach = t @ FACES.T
print(f"share of rotations in the room of 'no turn': {own.mean():.5f}, one in sixty is {1/60:.5f}")
print(f"farthest towards any of the 12 faces {reach.max():.4f}, tan 18 deg = {np.tan(np.pi/10):.4f}; "
      f"farthest corner {np.degrees(np.arctan(np.linalg.norm(t, axis=1).max())):.2f} deg")
box = 0.45 * (2 * rng.random((400_000, 3)) - 1)
inside = (box @ FACES.T <= np.tan(np.pi / 10)).all(1)
quat = np.c_[np.ones(len(box)), box] / np.sqrt(1 + (box**2).sum(1))[:, None]
near = np.abs(quat @ SIXTY.T).argmax(1) == np.where((SIXTY == [1, 0, 0, 0]).all(1))[0][0]
print("400,000 points: 'inside the dodecahedron' and 'nearest to no turn' disagree at", int((inside != near).sum()))

fig = plt.figure(figsize=(10, 4.2))
ax = fig.add_subplot(121, projection="3d")
corners = HalfspaceIntersection(np.c_[FACES, -np.full(12, np.tan(np.pi / 10))], np.zeros(3)).intersections
hull = ConvexHull(corners)
for f in FACES:
    on = corners[np.abs(corners @ f - np.tan(np.pi / 10)) < 1e-9]
    c = on.mean(0)
    u = on[0] - c
    w = np.cross(f, u)
    on = on[np.argsort(np.arctan2((on - c) @ w, (on - c) @ u))]
    ax.add_collection3d(Poly3DCollection([on], facecolor=BLUE, alpha=0.10, edgecolor=BLUE, linewidth=1.5))
pick = t[:500]
ax.scatter(*pick.T, s=5, color=ORANGE, depthshade=False)
ax.set(xlim=(-0.4, 0.4), ylim=(-0.4, 0.4), zlim=(-0.4, 0.4), box_aspect=(1, 1, 1))
ax.set_axis_off()
ax.set_title("500 random rotations that are nearest to 'no turn'\nfill a dodecahedron", y=0.98)

# Worst error against size, and the bound nobody can beat
rows = [(12, 13.58122, 8.51353, 7.47930), (14, 8.79198, 5.35416, 4.26646), (16, 5.52233, 3.43351, 2.47854),
        (18, 3.41514, 2.14882, 1.47703), (20, 2.18565, 1.34341, 0.90932), (22, 1.36103, 0.85110, 0.56185),
        (24, 0.86393, 0.53435, 0.34990), (26, 0.53785, 0.33598, 0.21888), (28, 0.33692, 0.21158, 0.13727),
        (32, 0.13539, 0.08394, 0.05423)]  # printed by golden/rot.c, on the quaternion sphere
b, s3, mx, gd = np.array(rows).T
s3 = np.array([max(old, climb(lambda q: smallest_three(q, int((2**bits / 4) ** (1 / 3) + 1e-9)), rng) / 2) for bits, old in zip(b, s3)])
print("smallest three, worst turn found, 12 to 32 bits:", np.round(2 * s3, 4))
bound = np.degrees((3 * np.pi / (4 * 2**b)) ** (1 / 3))
ax = fig.add_subplot(122)
for y, c, n in ((s3, ORANGE, "smallest three"), (mx, AQUA, "max-norm, warped"), (gd, BLUE, "rooms")):
    ax.plot(b, y / bound, "-o", color=c, markersize=4)
    ax.annotate(n, (b[-1], (y / bound)[-1]), xytext=(6, -3), textcoords="offset points", color=INK)
ax.axhline(1, color=SOFT, linewidth=1.2, linestyle="--")
ax.annotate("no code can be below this", (12, 1), xytext=(0, 5), textcoords="offset points", color=SOFT)
ax.set(xlabel="bits for a rotation", ylim=(0.8, 3.3), xlim=(11.5, 38), xticks=range(12, 33, 4),
       title="Worst error, as a multiple of the bound")
save(fig, "1-rooms.png")
for i in (2, 6, 9):
    print(f"{int(b[i])} bits: worst turn error {2*s3[i]:.4f}, {2*mx[i]:.4f}, {2*gd[i]:.4f} deg; bound {2*bound[i]:.4f}; rooms are {gd[i]/bound[i]:.3f} times the bound")

# A boat in a seaway, written in 12 bits and read back
n = 600
s = np.arange(n) / 10
def about(axis, deg):
    h = np.radians(deg) / 2
    q = np.zeros((n, 4)); q[:, 0] = np.cos(h); q[:, 1 + axis] = np.sin(h); return q
sea = qmul(qmul(about(2, 40 + 25 * np.sin(s / 9)), about(1, 9 * np.sin(s * 1.1 + 1))), about(0, 22 * np.sin(s * 0.7)))
for bits in (12, 16, 20):
    m = int((2**bits / 4) ** (1 / 3) + 1e-9)
    e3 = between(sea, smallest_three(sea, m))
    er = between(sea, from_rooms(*rooms(sea, STEPS[bits]), STEPS[bits]))
    print(f"boat, {bits} bits: smallest three worst {e3.max():.2f} mean {e3.mean():.2f}; rooms worst {er.max():.2f} mean {er.mean():.2f}; promised {np.degrees(STEPS[bits]*5**.5):.2f}")

# The same for every rotation there is: where do the errors stop?
some = random_turns(1_000_000, rng)
e3 = between(some, smallest_three(some, 25))  # 4 * 25^3 = 62,500 of the 65,536 codes of 16 bits
er = between(some, from_rooms(*rooms(some, STEPS[16]), STEPS[16]))
promise = np.degrees(STEPS[16] * 5**0.5)
print(f"16 bits, a million rotations: smallest three mean {e3.mean():.3f} worst {e3.max():.2f}, over the rooms' promise of {promise:.2f}: {100*(e3 > promise).mean():.1f}%;"
      f" rooms mean {er.mean():.3f} worst {er.max():.2f}, over it: {int((er > promise).sum())}")
fig, ax = plt.subplots(figsize=(7.5, 3))
bins = np.linspace(0, 11.5, 116)
for e, c in ((e3, ORANGE), (er, BLUE)):
    h = np.histogram(e, bins)[0] / len(e) * 100
    ax.stairs(h, bins, color=c, linewidth=2)
ax.axvline(promise, color=SOFT, linestyle="--", linewidth=1.2)
ax.annotate("rooms stop here", (promise, 3.2), xytext=(6, 0), textcoords="offset points", color=INK)
ax.annotate("smallest three goes on to 11", (7.0, 0.55), color=INK)
ax.set(xlabel="error of the turn, degrees", ylabel="% of rotations", xlim=(0, 11.5), ylim=(0, None), title="16 bits, a million random rotations")
save(fig, "1-errors.png")

# Why angles make the room flat enough: distances never grow when wrapped on the sphere
a = rng.normal(size=(200_000, 3)); a = a / np.linalg.norm(a, axis=1, keepdims=True) * 0.39 * rng.random((200_000, 1)) ** (1 / 3)
c = a + rng.normal(size=a.shape) * 0.02
wrap = lambda v: np.concatenate([np.cos(np.linalg.norm(v, axis=1, keepdims=True)), v * np.sinc(np.linalg.norm(v, axis=1, keepdims=True) / np.pi)], 1)
ratio = np.radians(between(wrap(a), wrap(c)) / 2) / np.linalg.norm(a - c, axis=1)
print(f"arc on the sphere over straight distance: from {ratio.min():.4f} to {ratio.max():.6f}")

# Why 1.156: the price of the lattice, and the price of straightening the room
box = 0.40 * (2 * rng.random((16_000_000, 3)) - 1)
far = np.linalg.norm(box, axis=1)
flat = box * (np.tan(far) / far)[:, None]
volume = 0.8**3 * (flat @ FACES.T <= np.tan(np.pi / 10)).all(1).mean()
fair = 2 * np.pi**2 / 120
lattice = 5 * 5**0.5 * np.pi / 24
walls = 0.8**3 * (box @ FACES.T <= np.pi / 10).all(1).mean()
used = 2**32 * 4 * STEPS[32] ** 3 / 60
print(f"room on the sphere {fair:.5f}; in straight coordinates {volume:.5f}; with flat walls, as stored {walls:.5f}; with the lattice cells that stick out {used:.5f}")
edge = used / walls
print(f"32 bits, curved walls and the same edge: {(volume*edge/fair*lattice)**(1/3):.4f}")
print(f"lattice {lattice:.4f}; expected multiple of the bound: {(used/fair*lattice)**(1/3):.4f} as stored, {(volume/fair*lattice)**(1/3):.4f} with curved walls and many bits")
