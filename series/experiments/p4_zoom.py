"""Paper 4: finer never means harder, if the fine part is written as a difference."""
import numpy as np
from style import BLUE, ORANGE, plt, save

N = 3000
z, O = (0, 0), []
for _ in range(N):  # the orbit of i under z -> z^2 + i, in whole numbers
    O.append(complex(*z))
    z = (z[0] ** 2 - z[1] ** 2, 2 * z[0] * z[1] + 1)
O = np.array(O)
print("the orbit of i:", O[:6], "and it repeats:", bool((O[2:-2] == O[4:]).all()))


def view(width, n, turn=1):
    g = (np.arange(n) - n // 2) / (n // 2)
    return (g[None] + 1j * g[::-1, None]) * (width / 2) * turn


def absolute(d, dtype, steps):
    c = (1j + d).astype(dtype)
    z, k = np.zeros_like(c), np.full(d.shape, steps)
    with np.errstate(all="ignore"):
        for i in range(steps):
            z = z * z + c
            k[(np.abs(z) > 1e3) & (k == steps)] = i
            z[k < steps] = 0
    return k, len(np.unique(c))


def relative(d, dtype, steps):
    d0, Z = d.astype(dtype), O.astype(dtype)
    e, k, m = np.zeros_like(d0), np.full(d.shape, steps), np.zeros(d.shape, int)
    for i in range(steps):
        e = 2 * Z[m] * e + e * e + d0
        m += 1
        z = Z[m] + e
        k[(np.abs(z) > 1e3) & (k == steps)] = i
        home = np.abs(z) < np.abs(e)
        e, m = np.where(home, z, e), np.where(home, 0, m)
        e[k < steps] = 0
    return k


def paint(ax, k, steps, title):
    # bands of light and dark in one hue: the count itself, so equal counts are equal greys
    img = np.where(k == steps, 0, 0.35 + 0.65 * ((k - k.min()) % 8) / 7)
    ax.imshow(img, cmap="Blues_r", vmin=0, vmax=1.1, interpolation="nearest")
    ax.set(xticks=[], yticks=[]); ax.grid(False); ax.set_title(title, fontsize=10)
    for s in ax.spines.values(): s.set_visible(False)


n = 360
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
for ax, (width, how) in zip(axes, ((1e-14, "absolute, 64 bits"), (1e-20, "absolute, 64 bits"), (1e-20, "relative, 32 bits"))):
    d, steps = view(width, n), 200
    if how.startswith("abs"):
        k, places = absolute(d, np.complex128, steps)
        print(f"width {width:g}, {how}: {n*n} pixels stand on {places} different numbers")
    else:
        k = relative(d, np.complex64, steps)
        print(f"width {width:g}, {how}: {len(np.unique(k))} different counts")
    paint(ax, k, steps, f"{how}\n{width:.0e} wide")
save(fig, "4-half-the-bits.png")

mu = 4 + 4j
fig, axes = plt.subplots(1, 4, figsize=(11, 3.1))
pics = {}
for ax, j in zip(axes, (4, 22, 66, 169)):
    d = view(1.0, n, 2 * mu ** -float(j))
    steps = 120 + 2 * j
    k = relative(d, np.complex128, steps)
    k = np.where(k == steps, 10**6, k - 2 * j)
    pics[j] = k
    paint(ax, np.where(k == 10**6, 60, k), 60, f"{abs(2*mu**-float(j)):.0e} wide")
save(fig, "4-same-view.png")
for j, k in pics.items():
    print(f"after {j} zooms, width {abs(2*mu**-float(j)):.0e}: the same count, less two a zoom, as the deepest view at {100*(k==pics[169]).mean():.2f}% of pixels")

# The same thing on a chart. A bollard ring, 1.5 m across, given from the middle of the earth or from the quay
t = np.linspace(0, 2 * np.pi, 400)
ring = 0.75 * np.c_[np.cos(t), np.sin(t)]
quay = np.array([-2_752_113.0, 5_104_882.0])
far = ((quay + ring).astype(np.float32) - quay.astype(np.float32)).astype(float)
near = ring.astype(np.float32).astype(float)
print("32-bit metres from the middle of the earth: steps of", float(np.spacing(np.float32(quay[1]))), "m; worst error", round(np.abs(far - ring).max(), 3), "m; from the quay", f"{np.abs(near-ring).max():.0e} m")
fig, ax = plt.subplots(figsize=(4.2, 4))
ax.plot(*far.T, color=ORANGE, label="from the middle of the earth"); ax.plot(*near.T, color=BLUE, label="from the quay")
ax.set(aspect="equal", xlabel="metres", title="A ring 1.5 m across, in 32-bit numbers"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16))
save(fig, "4-ring.png")

# What depth does cost
print("bits to say where, for a view of width w in the plane: 2 log2(1/w)")
for w in (1e-8, 1e-20, 1e-128):
    print(f"  {w:g}: {2*np.log2(1/w):.0f} bits once, and 2 x 32 bits for each pixel's difference")
