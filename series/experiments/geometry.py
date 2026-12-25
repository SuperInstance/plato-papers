"""The icosahedron's sixty turns, its dodecahedral rooms, and the exact cells: small and slow, to be read."""
import itertools

import numpy as np

PHI = (1 + 5**0.5) / 2


def qmul(a, b):
    a, b = np.moveaxis(np.asarray(a, float), -1, 0), np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([
        a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
        a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]], -1)


def conj(q):
    return np.asarray(q) * [1, -1, -1, -1]


def turn(q, v):
    """Turn the vector v by q."""
    p = np.concatenate([np.zeros(np.shape(v)[:-1] + (1,)), v], -1)
    return qmul(qmul(q, p), conj(q))[..., 1:]


def between(a, b):
    """The angle of the turn from one rotation to the other, in degrees."""
    d = np.minimum(np.linalg.norm(a - b, axis=-1), np.linalg.norm(a + b, axis=-1))
    return np.degrees(4 * np.arcsin(np.clip(d / 2, 0, 1)))


def sixty():
    """One of each pair q, -q of the binary icosahedral group."""
    even = [p for p in itertools.permutations(range(4))
            if sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0]
    g = {tuple(s if i == k else 0.0 for i in range(4)) for k in range(4) for s in (1.0, -1.0)}
    g |= set(itertools.product((0.5, -0.5), repeat=4))
    for s in itertools.product((1, -1), repeat=3):
        base = (s[0] * PHI / 2, s[1] * 0.5, s[2] / (2 * PHI), 0.0)
        g |= {tuple(base[i] for i in p) for p in even}
    keep = []
    for q in sorted(g, reverse=True):
        if not any(np.allclose(q, np.negative(k)) for k in keep):
            keep.append(np.array(q))
    assert len(keep) == 60
    return np.array(keep)


SIXTY = sixty()
FACES = np.array([q[1:] / np.linalg.norm(q[1:]) for q in np.r_[SIXTY, -SIXTY] if abs(q[0] - PHI / 2) < 1e-9])
#: steps of the lattice for a whole number of bits, as in constraint-theory-core
STEPS = {12: 0.1167570272, 14: 0.0666024720, 16: 0.0386917841, 18: 0.0230574560, 20: 0.0141950737, 22: 0.0087708205,
         24: 0.0054621312, 26: 0.0034168719, 28: 0.0021426831, 32: 0.0008464463}


def rooms(q, step):
    """Write rotations: the room, and a point (x, y, z) of the body-centred lattice in it."""
    dots = np.asarray(q) @ SIXTY.T
    room = np.abs(dots).argmax(-1)
    r = qmul(conj(SIXTY[room]), q)
    r = r * np.where(r[..., :1] < 0, -1, 1)
    n = np.linalg.norm(r[..., 1:], axis=-1, keepdims=True)
    k = np.where(n > 1e-12, np.arctan2(n, r[..., :1]) / np.maximum(n, 1e-300), 1.0) / step
    t = r[..., 1:] * k
    a, b = 2 * np.rint(t / 2), 2 * np.rint((t - 1) / 2) + 1
    near = ((t - a) ** 2).sum(-1) <= ((t - b) ** 2).sum(-1)
    return room, np.where(near[..., None], a, b).astype(int)


def from_rooms(room, point, step):
    v = point * step
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return qmul(SIXTY[room], np.concatenate([np.cos(n), v * np.sinc(n / np.pi)], -1))


def smallest_three(q, steps):
    """Drop the largest component, write the others in `steps` steps, and read back."""
    q = np.asarray(q)
    big = np.abs(q).argmax(-1)[..., None]
    q = q * np.sign(np.take_along_axis(q, big, -1))
    c = np.clip(np.floor((q * 2**0.5 + 1) / 2 * steps), 0, steps - 1)
    x = ((c + 0.5) / steps * 2 - 1) / 2**0.5
    np.put_along_axis(x, big, 0, -1)
    np.put_along_axis(x, big, np.sqrt(np.maximum(0, 1 - (x**2).sum(-1, keepdims=True))), -1)
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def random_turns(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def climb(code, rng, starts=4000, steps=400):
    """The worst error we can find: begin at the worst of many rotations and walk uphill."""
    q = random_turns(starts * 100, rng)
    q = q[np.argsort(-between(q, code(q)))[:starts]]
    best = between(q, code(q))
    h = np.radians(best)[:, None] / 4
    for _ in range(steps):
        t = q + h * random_turns(starts, rng)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        e = between(t, code(t))
        up = e > best
        q, best, h = np.where(up[:, None], t, q), np.where(up, e, best), np.where(up[:, None], h, h * 0.97)
    return best.max()
