"""Paper 6: all of it at once. A boat's log in 11 bytes a second, kept in three worlds of different size."""
import struct
from fractions import Fraction

import golden_cells as g
import numpy as np
from geometry import between, climb, from_rooms, qmul, random_turns, rooms, smallest_three
from style import BLUE, INK, SOFT, plt, save

SECONDS, PUSH = 121, 60
STEP = 0.3649 / 2047  # 40 bits for a turn: a room (6), odd or even (1), three halves (11 each)
LEVEL = 13      # 60 * 4^13 cells: 32 bits for a direction
R0, W, SIZE = np.array([1_800_000, 3_000_000, 40_000]), np.array([-12_000, -17_000, -200]), 12_000  # millimetres
own = lambda s, push: 25 * max(0, s - PUSH) ** 2 * np.array([1, 0, 0]) if push else np.zeros(3, int)  # 0.05 m/s^2


def sea(s):
    about = lambda axis, deg: np.eye(4)[0] * np.cos(np.radians(deg) / 2) + np.eye(4)[1 + axis] * np.sin(np.radians(deg) / 2)
    return qmul(qmul(about(2, 40 + 25 * np.sin(s / 9)), about(1, 9 * np.sin(s * 1.1 + 1))), about(0, 22 * np.sin(s * 0.7)))


def pack_cell(cell):
    digits = cell & (1 << 2 * LEVEL) - 1
    return (cell >> 2 * LEVEL & 63) << 2 * LEVEL | digits


def pack_turns(q):
    """Rotations as whole numbers of 40 bits."""
    room, p = rooms(q, STEP)
    p = p + 2048
    assert (p >= 0).all() and (p < 4096).all() and (p % 2 == p[:, :1] % 2).all()  # all odd or all even: say it once
    h = p // 2
    return room << 34 | p[:, 0] % 2 << 33 | h[:, 0] << 22 | h[:, 1] << 11 | h[:, 2]


def read_turns(n):
    h = np.stack([n >> 22 & 2047, n >> 11 & 2047, n & 2047], 1)
    return from_rooms(n >> 34, 2 * h + (n >> 33 & 1)[:, None] - 2048, STEP)


def relational(q, rel, size):
    turn = int(pack_turns(q[None])[0])
    rel = [int(x) for x in rel]
    far = Fraction(sum(x * x for x in rel), size * size)  # squared distance in ship lengths: a ratio, so the unit is gone
    octave = int(np.floor(512 * np.log2(float(far))))     # steps of 1/1024 octave of the distance
    return turn.to_bytes(5, "big") + struct.pack(">IH", pack_cell(g.cell(tuple(rel), LEVEL)), octave + 32768)


def octahedral(d, bits=16):
    d = d / np.abs(d).sum()
    x, y = d[:2] if d[2] >= 0 else (1 - np.abs(d[1::-1])) * np.where(d[:2] >= 0, 1, -1)
    return [int(np.clip(np.floor((v + 1) / 2 * 2**bits), 0, 2**bits - 1)) for v in (x, y)]


def octahedral_back(c, bits=16):
    x, y = ((v + 0.5) / 2**bits * 2 - 1 for v in c)
    z = 1 - abs(x) - abs(y)
    if z < 0:
        x, y = (1 - abs(y)) * np.sign(x), (1 - abs(x)) * np.sign(y)
    return np.array([x, y, z]) / np.linalg.norm([x, y, z])


def usual(rel, size):
    """The same two fields, worked out in 32-bit metres."""
    r = (np.array(rel) / 1000).astype(np.float32)
    d = np.sqrt((r * r).sum())
    return struct.pack(">HHH", *octahedral(r / d), int(np.floor(1024 * np.log2(d / np.float32(size / 1000)))) + 32768)


worlds = (1, 3, 10)
for push in (False, True):
    logs, plain = [], []
    for k in worlds:
        rel = [k * (R0 + s * W) - own(s, push) for s in range(SECONDS)]
        logs.append([relational(sea(s), rel[s], k * SIZE) for s in range(SECONDS)])
        plain.append([usual(rel[s], k * SIZE) for s in range(SECONDS)])
    same = [sum(a == b for a, b in zip(logs[0], l)) for l in logs[1:]]
    ps = [sum(a == b for a, b in zip(plain[0], l)) for l in plain[1:]]
    print(f"{'engine pushes from 60 s' if push else 'steady course':24s}: lines equal to the first world's, of {SECONDS}: ours {same}, the usual way in 32-bit metres {ps}")
    if push:
        first = [next(s for s in range(SECONDS) if l[s] != logs[0][s]) for l in logs[1:]]
        print("  first line that differs, second:", first)
print("bytes a line:", len(logs[0][0]), " a line:", logs[0][0].hex(" "))


# The reader has the log, the clock, and what the boat's own accelerometer felt. Nothing else.
BACK = np.linalg.inv(np.array([[[c[0] + c[1] * (1 + 5**0.5) / 2 for c in row] for row in t] for t in g.ROWS]))


def middle(code):
    """The direction in the middle of a cell: start from the middle and undo the cuts, last one first."""
    w = np.full(3, 1 / 3)
    for i in range(LEVEL):
        digit = code >> 2 * i & 3
        w = (1 - w) / 2 if digit == 3 else (w + np.eye(3)[digit]) / 2
    v = BACK[code >> 2 * LEVEL] @ w
    return v / np.linalg.norm(v)


def read(line):
    c, o = struct.unpack(">IH", line[5:])
    return middle(c) * 2 ** ((o - 32768 + 0.5) / 1024)  # where it is, in lengths of itself


def solve(log, upto):
    """v(t) = A + B t - a(t) / S, three equations a second, linear in A, B and 1/S."""
    s = np.arange(upto + 1)
    v = np.array([read(x) for x in log[:upto + 1]]).ravel()
    a = np.array([own(i, True) / 1000 for i in s]).ravel()
    M = np.c_[np.tile(np.eye(3), (len(s), 1)), np.kron(s[:, None], np.eye(3)), -a]
    if not a.any():
        return None
    return 1 / np.linalg.lstsq(M, v, rcond=None)[0][6]


print("size of the other one, from the log alone (truly 12, 36 and 120 m):")
for u in (60, 62, 65, 70, 80, 100, 120):
    print(f"  after {u} s:", [None if (x := solve(l, u)) is None else round(float(x), 2) for l in logs])
for l, k in zip(logs, worlds):
    v = read(l[60])
    print(f"  world {k}: at 60 s {np.linalg.norm(v):.1f} lengths off, true {np.linalg.norm(R0+60*W)/SIZE:.1f}; at 60 s in metres, known at 120 s: {np.linalg.norm(v)*solve(l,120):.0f}, true {k*np.linalg.norm(R0+60*W)/1000:.0f}")

# The two fields that are the same in every world, against the usual codes at the same size
rng = np.random.default_rng(0)
q = np.array([sea(s) for s in np.arange(0, 3000, 0.1)])
m = int((2**40 / 4) ** (1 / 3))
for name, x in (("this boat", q), ("any rotation", random_turns(5_000_000, rng))):
    er, e3 = between(x, read_turns(pack_turns(x))), between(x, smallest_three(x, m))
    print(f"attitude, 40 bits, {name}: rooms worst {er.max():.4f} mean {er.mean():.4f} deg (promised {np.degrees(STEP*5**.5):.4f}); smallest three worst {e3.max():.4f} mean {e3.mean():.4f}")
    waste = 0.00038
    print(f"   laid out carelessly, 39 bits: rooms worst {between(x, from_rooms(*rooms(x, waste), waste)).max():.4f}")
print(f"   worst found by climbing: rooms {climb(lambda q: read_turns(pack_turns(q)), rng):.4f}, smallest three {climb(lambda q: smallest_three(q, m), rng):.4f}")
m39 = int((2**39 / 4) ** (1 / 3))
print(f"   smallest three with 39 bits: this boat {between(q, smallest_three(q, m39)).max():.4f}, climbing {climb(lambda q: smallest_three(q, m39), rng):.4f}")
edge = np.eye(4)[0] * np.cos(np.radians(41.75) / 2) + np.eye(4)[1] * np.sin(np.radians(41.75) / 2)
print(f"   the farthest a room reaches along an axis fits: error {between(edge[None], read_turns(pack_turns(edge[None])))[0]:.4f}")
d = rng.normal(size=(20000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
ang = lambda a, b: np.degrees(2 * np.arcsin(np.linalg.norm(a - b) / 2))
e1 = [ang(middle(pack_cell(g.cell(tuple(int(v) for v in np.rint(x * 2**24)), LEVEL))), x) for x in d]
e2 = [ang(octahedral_back(octahedral(x)), x) for x in d]
print(f"direction, 32 bits: golden cells worst {max(e1):.5f} mean {np.mean(e1):.5f} deg; octahedral worst {max(e2):.5f} mean {np.mean(e2):.5f}")

fig = plt.figure(figsize=(11, 4.4))
ax = fig.add_axes([0.07, 0.14, 0.56, 0.72])
img = np.full((3 * 13 - 2, SECONDS, 3), 1.0)
for i, l in enumerate(logs):
    b = np.array([list(x) for x in l]).T / 255
    diff = np.array([list(x) for x in l]).T != np.array([list(x) for x in logs[0]]).T
    grey = 0.45 + 0.5 * b
    cell = np.stack([grey] * 3, -1)
    cell[diff] = np.array([0xF4, 0x72, 0x30]) / 255
    img[13 * i:13 * i + 11] = cell
ax.imshow(img, aspect="auto", interpolation="nearest"); ax.grid(False)
ax.axvline(PUSH + 0.5, color=INK, linewidth=1.2, linestyle="--")
ax.annotate("the engine pushes", (PUSH + 0.5, -0.5), xytext=(0, 4), textcoords="offset points", ha="center", color=INK)
ax.set(yticks=[5, 18, 31], yticklabels=["1x", "3x", "10x"], xlabel="seconds (each column is one line of 11 bytes)")
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("Three logs; orange: a byte unlike the first log's", y=1.07)
ax = fig.add_axes([0.71, 0.14, 0.27, 0.72])
ts = range(62, SECONDS)
for l, k, c in zip(logs, worlds, (INK, "#949494", "#c9c9c9")):
    ax.plot(ts, [solve(l, u) for u in ts], color=BLUE)
    ax.axhline(12 * k, color=SOFT, linewidth=0.8, linestyle=":")
    ax.annotate(f"{12*k} m", (120, 12 * k), xytext=(4, -3), textcoords="offset points", color=INK)
ax.set_yscale("log"); ax.minorticks_off(); ax.set(xlim=(0, 132), ylim=(5, 400), yticks=(10, 100), yticklabels=("10", "100"), xlabel="seconds")
ax.axvline(PUSH, color=INK, linewidth=1.2, linestyle="--"); ax.annotate("unknown", (30, 40), ha="center", color=SOFT)
ax.set_title("Its size, read from the log", y=1.07)
save(fig, "6-log.png")
