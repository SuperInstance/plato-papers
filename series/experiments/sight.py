"""What two boats can say about each other from bearings."""
import numpy as np
from scipy.optimize import least_squares


def across(r):
    """For each look, the matrix that takes a shift of position to a change of direction (radians)."""
    n = np.linalg.norm(r, axis=1)
    u = r / n[:, None]
    return (np.eye(r.shape[1]) - u[:, :, None] * u[:, None, :]) / n[:, None, None]


def mine(p, r, t, when=0):
    """Smallest possible error of ln(distance) at one look, for one radian of noise (Cramer-Rao)."""
    A = across(r)
    P = np.stack([np.ones_like(t), t / t[-1]], 1)
    J = np.einsum("nij,nk->nijk", A, P).reshape(-1, 4)  # columns: x0, x1, y0, y1
    C = np.linalg.pinv(J.T @ J, rcond=1e-15)
    s = t[when] / t[-1]
    x, y = p[when]
    g = np.array([x, x * s, y, y * s]) / (x * x + y * y)
    return np.sqrt(g @ C @ g)


def angle(a, b):
    return np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))


def his(p, r, t):
    """How many sigmas, at best, the other has for saying that we did not hold a steady course."""
    n0 = np.linalg.norm(p[0])
    e = p[0] / n0
    f = np.array([-e[1], e[0]])
    path = lambda x: (e + x[0] * f) * n0 + (t / t[-1])[:, None] * (x[1] * e + x[2] * f) * n0
    w = (p[-1] - p[0]) / n0
    x = least_squares(lambda x: angle(path(x), r), [0, w @ e, w @ f], xtol=1e-15, ftol=1e-15, gtol=1e-15).x
    return np.sqrt((angle(path(x), r) ** 2).sum())
