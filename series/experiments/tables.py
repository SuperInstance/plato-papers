"""The tables that readers asked for: sizes, limits and worked examples for using papers 1, 2, 4 and 8."""
import numpy as np
from geometry import SIXTY, climb, smallest_three
from golden_cells import ROWS, cell
from p8_best_push import N, residual

rng = np.random.default_rng(0)
print("paper 1: bits, worst turn found for smallest three (deg); the steps for rooms are printed by rooms_count.py")
for bits in (12, 16, 20, 21, 22, 23, 24, 25, 26, 28, 32):
    m = int((2**bits / 4) ** (1 / 3) + 1e-9)
    print(f"  {bits} | {climb(lambda q: smallest_three(q, m), rng):.3f}")
q = np.array([0.8, 0.1, -0.5, 0.0])
q[3] = (1 - q @ q) ** 0.5
room = np.abs(SIXTY @ q).argmax()
print("  farthest a rotation is from the middle of its room (radians):", round(float(np.arccos(((1 + 5**0.5) / 2) ** 2 / 8**0.5)), 6))

print("paper 2: faces in order, one worked direction")
d = (3, -1, 2)
for level in range(5):
    c = cell(d, level)
    print(f"  direction {d}, {level} cuts: address {c} = level {c >> 59}, face {(c & (1 << 59) - 1) >> 2 * level}, digits {[c >> 2 * i & 3 for i in reversed(range(level))]}")
for d in ((3, -1, 2), (1, 2, 3), (-5, 7, 11)):
    c = cell(d, 20)
    print(f"  {d}, 20 cuts: {c}, face {(c & (1 << 59) - 1) >> 40}, digits {''.join(str(c >> 2 * i & 3) for i in reversed(range(20)))}")
print("  weights of face 0, as (a, b) for a + b phi, three rows:", [[tuple(x) for x in r] for r in ROWS[0]])

print("paper 4: farthest a 32-bit offset may be from the reference for a given worst error (metres)")
for e in (1e-9, 1e-6, 1e-3, 1e-2):
    k = np.floor(np.log2(e * 2.0**25))  # below 2^k the spacing is 2^(k-24), and rounding errs by half of that at most
    x = np.nextafter(np.float32(2.0**k), np.float32(0))
    print(f"  {e:g} m: below 2^{int(k)} = {2.0**k:g} m (half a spacing there: {abs(float(np.spacing(x)))/2:.3g} m)")

print("paper 8: what is left of the best control, root mean square, for A = T = 1; and of two plain ones")
t = (np.arange(N) + 0.5) / N
best = {1: [], 2: [0.5], 3: [0.3193, 0.6807], 4: [0.2228, 0.5, 0.7772], 5: [0.1645, 0.3816, 0.6184, 0.8355]}
for m, knots in best.items():
    M = residual(m, 2)
    u = np.where(np.searchsorted(knots, t) % 2, -1.0, 1.0)
    f = lambda u: np.sqrt(((M @ u) ** 2).mean())
    print(f"  k=2 m={m}: reverse at {knots}: {f(u):.6f}; hold {f(np.ones(N)):.6f}; first half only {f(1.0*(t < 0.5)):.6f}")
