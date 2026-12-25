"""Paper 1: how many places a room has at a given step, and the smallest step that fits a number of bits."""
import numpy as np
from geometry import FACES

F = np.array([f for i, f in enumerate(FACES) if not any(np.allclose(f, -g) for g in FACES[:i])])  # six axes
M = np.sort(np.abs(F), 1)
REACH = M[:, 2] + M[:, 1] / 2


def places(s):
    """Points of the lattice whose cells touch the flat-walled room."""
    wall = np.pi / 10 / s + REACH + 1e-12 / s
    m = int(0.40 / s) + 3
    total = 0
    for odd in (0, 1):
        x = np.arange(-m, m + 1)
        x = x[(x % 2) == odd].astype(float)
        for z in x:
            y = x[:, None]
            lo, hi = np.full((len(x), 1), -np.inf), np.full((len(x), 1), np.inf)
            keep = np.ones((len(x), 1), bool)
            for f, w in zip(F, wall):
                c = f[1] * y + f[2] * z
                if abs(f[0]) < 1e-12:
                    keep &= np.abs(c) <= w
                else:
                    a, b = (-w - c) / f[0], (w - c) / f[0]
                    lo, hi = np.maximum(lo, np.minimum(a, b)), np.minimum(hi, np.maximum(a, b))
            first, last = np.ceil((lo - odd) / 2 - 1e-9), np.floor((hi - odd) / 2 + 1e-9)
            total += int(np.where(keep, np.maximum(0, last - first + 1), 0).sum())
    return total


if __name__ == "__main__":
    print("six axes:\n", np.round(F, 6), "\nlargest + half the second largest:", np.round(REACH, 6))
    print("bits | step, rounded up | places in a room | codes used | worst turn")
    for bits in (12, 16, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 32):
        guess = (60 * 0.1737 / 4 / 2**bits) ** (1 / 3)
        lo, hi = guess * 0.9, guess * 1.6
        for _ in range(40 if bits < 27 else 24):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if 60 * places(mid) <= 2**bits else (mid, hi)
        digits = 7 if bits < 27 else 8
        s = np.ceil(hi * 10**digits + 0.05) / 10**digits
        k = places(s)
        assert 60 * k <= 2**bits
        print(f"{bits} | {s:.{digits}f} | {k} | {60*k} of {2**bits} | {np.degrees(s * 5**0.5):.4f}", flush=True)
