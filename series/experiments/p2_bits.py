"""Paper 2, section 6: all cuts at once, against one cut after another.

Whole numbers everywhere, so that nothing here depends on rounding.
"""

import random
from math import isqrt

from golden_cells import ROWS, add, cell, mul, negative


def floor_of(x):
    """The whole part of a fraction (a + b phi) / n with n > 0, given as (a, b, n)."""
    a, b, n = x
    # (2a + b + b sqrt 5) / 2n
    root = isqrt(5 * b * b) if b >= 0 else -isqrt(5 * b * b) - (b != 0)
    return (2 * a + b + root) // (2 * n)


def shares(direction, level):
    for face, three in enumerate(ROWS):
        w = [tuple(sum(c[k] * d for c, d in zip(row, direction)) for k in (0, 1)) for row in three]
        if not any(map(negative, w)):
            break
    s = add(add(w[0], w[1]), w[2])
    # 1 / (a + b phi) = (a + b - b phi) / (a^2 + ab - b^2)
    other, norm = (s[0] + s[1], -s[1]), s[0] ** 2 + s[0] * s[1] - s[1] ** 2
    if norm < 0:
        other, norm = (-other[0], -other[1]), -norm
    return face, [floor_of((*(c << level for c in mul(x, other)), norm)) for x in w]


def at_once(face, a, level):
    mask = (1 << level) - 1
    high, low = ~(a[0] ^ a[1]) & mask, ~(a[0] ^ a[2]) & mask
    path = face
    for k in reversed(range(level)):  # shuffle the two together
        path = path << 2 | (high >> k & 1) << 1 | low >> k & 1
    return level << 59 | path


def back(path, level):
    """From the digits to the three whole numbers."""
    a, turned = [0, 0, 0], 0
    for k in reversed(range(level)):
        digit = path >> 2 * k & 3
        for i in range(3):
            a[i] = a[i] << 1 | ((digit == i) ^ turned)
        turned ^= digit == 3
    return a, turned


def main():
    dice = random.Random(6)
    print("random directions")
    sums = {}
    for n in range(20_000):
        level = dice.randrange(1, 27)
        d = [dice.randint(-(1 << 40), 1 << 40) for _ in range(3)]
        face, a = shares(d, level)
        key = cell(d, level)
        assert at_once(face, a, level) == key, d
        assert back(key, level)[0] == a
        gap = (1 << level) - sum(a)
        sums[gap] = sums.get(gap, 0) + 1
    print(f"  20000 of 20000 the same; 2^n minus the sum of the three: {sorted(sums.items())}")

    print("directions of whole numbers from -6 to 6, 20 cuts")
    span = range(-6, 7)
    clear = wrong = edge = edge_wrong = 0
    for d in ((x, y, z) for x in span for y in span for z in span if x or y or z):
        face, a = shares(d, 20)
        same = at_once(face, a, 20) == cell(d, 20)
        if (1 << 20) - sum(a) == 0 or on_edge(d, 20):
            edge += 1
            edge_wrong += not same
        else:
            clear += 1
            wrong += not same
    print(f"  on no edge: {clear}, different: {wrong}")
    print(f"  on an edge: {edge}, different: {edge_wrong}")


def on_edge(d, level):
    """Whether some share times 2^level is whole."""
    face, a = shares(d, level)
    three = ROWS[face]
    w = [tuple(sum(c[k] * x for c, x in zip(row, d)) for k in (0, 1)) for row in three]
    s = add(add(w[0], w[1]), w[2])
    return any((x[0] << level, x[1] << level) == (n * s[0], n * s[1]) for x, n in zip(w, a))


if __name__ == "__main__":
    main()
