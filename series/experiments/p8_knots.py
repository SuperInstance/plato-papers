"""Paper 8, the conjecture tested without a grid: the moments of reversal are the unknowns, in 30-digit arithmetic.

Each case gets one and two reversals more than the conjecture allows. If more were better, they would be used.
python p8_knots.py [first m] [last m]   (needs mpmath; minutes for m up to 5)
"""
import random
import sys

import mpmath as mp
import numpy as np
from scipy.optimize import minimize

mp.mp.dps = 30


def leg(j, x):
    a, b = mp.mpf(1), x
    if j == 0:
        return a
    for i in range(1, j):
        a, b = b, ((2 * i + 1) * x * b - i * a) / (i + 1)
    return b


def gauss(n):
    out = []
    for z in np.polynomial.legendre.leggauss(n)[0]:
        x = mp.findroot(lambda x: leg(n, x), mp.mpf(z))
        d = n * (x * leg(n, x) - leg(n - 1, x)) / (x * x - 1)
        out.append((x, 2 / ((1 - x * x) * d * d)))
    return out


NODES = gauss(12)  # exact for the polynomials between two reversals


def left(knots, m, k):
    """Mean square of what remains of the k-fold integral of a +-1 control, once degree m is removed."""
    knots = sorted(knots)
    jumps = [(mp.mpf(0), mp.mpf(1))] + [(x, (-1) ** (i + 1) * mp.mpf(2)) for i, x in enumerate(knots)]
    ends = [mp.mpf(0)] + knots + [mp.mpf(1)]
    total, parts = mp.mpf(0), [mp.mpf(0)] * (m + 1)
    for lo, hi in zip(ends, ends[1:]):
        for z, w in NODES if hi > lo else ():
            t, w = (lo + hi) / 2 + (hi - lo) / 2 * z, w * (hi - lo) / 2
            a = sum(q * (t - s) ** k for s, q in jumps if t > s) / mp.factorial(k)
            total += w * a * a
            for j in range(m + 1):
                parts[j] += w * a * leg(j, 2 * t - 1)
    return total - sum((2 * j + 1) * p * p for j, p in enumerate(parts))


def best(count, m, k, unit, starts, rng):
    top = (-1, [])
    for _ in range(starts):
        x = np.sort([rng.random() for _ in range(count)])
        f = lambda y: -float(left([mp.mpf(float(v)) for v in np.clip(y, 0, 1)], m, k) / unit)
        s = minimize(f, x, method="Powell", options={"xtol": 1e-7, "ftol": 1e-13, "maxiter": 80})
        top = max(top, (-s.fun, sorted(np.clip(s.x, 0, 1).tolist())), key=lambda v: v[0])
    return top


def used(knots):
    """Reversals that do something: not at an end, and not two at the same moment."""
    k = [x for x in knots if 1e-3 < x < 1 - 1e-3]
    i = 0
    while i + 1 < len(k):
        if k[i + 1] - k[i] < 1e-3:
            del k[i:i + 2]
        else:
            i += 1
    return k


if __name__ == "__main__":
    first, last = (int(x) for x in (sys.argv[1:] + ["1", "5"][len(sys.argv) - 1:]))
    rng = random.Random(1)
    print("m k | allowed by the conjecture | rms left, against the allowed number: one more, two more | reversals then in use")
    for m in range(first, last + 1):
        for k in range(1, m + 1):
            r = m + 1 - k
            unit = left([mp.mpf(i + 1) / (r + 1) for i in range(r)], m, k)
            tops = [best(r + extra, m, k, unit, 6, rng) for extra in (0, 1, 2)]
            base = tops[0][0]
            print(f"{m} {k} | {r} at {np.round(tops[0][1], 4)} | {(tops[1][0]/base)**.5:.8f} {(tops[2][0]/base)**.5:.8f} | {len(used(tops[1][1]))} {len(used(tops[2][1]))}", flush=True)
