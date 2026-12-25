"""Paper 8, section on both limits: |acceleration| <= 1 and |speed across| <= V, the other's motion of degree 2."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

n = 160
t = (np.arange(n) + 0.5) / n
D = np.tril(np.ones((n, n))) / n
S = D @ D - D / (2 * n)


def left(m):
    Q = np.linalg.qr(np.vander(t, m + 1))[0]
    return S - Q @ (Q.T @ S)


def climb(M, V, rest, starts, rng):
    """Largest |M u| with u the push. Each step solves a linear problem, so it can only improve."""
    # unknowns: u (n) and the speed at the start
    A = csr_matrix(np.c_[D, np.ones(n)])
    A = vstack([A, -A])
    bounds = [(-1, 1)] * n + [(0, 0) if rest else (-V, V)]
    K = M.T @ M
    best = (0, None)
    for s in range(starts):
        u = np.sign(np.sin(2 * np.pi * (rng.random() * 2 + 0.3) * t + 6.3 * rng.random()))
        old = 0
        for _ in range(60):
            r = linprog(-np.r_[K @ u, 0], A_ub=A, b_ub=np.full(2 * n, V), bounds=bounds, method="highs")
            u = r.x[:n]
            v = np.linalg.norm(M @ u) / n**0.5
            if v < old * (1 + 1e-9):
                break
            old = v
        if v > best[0]:
            best = (v, D @ u + r.x[n], u)
    return best


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    M = left(2)
    rows = []
    print("push limit 1, time 1. speed limit V | best from rest | reverse at half, cut off at V | share | turning points of the best | free start speed: best")
    for V in (1, 0.5, 0.4, 0.3, 0.2, 0.1, 0.05, 0.02):
        v, speed, u = climb(M, V, True, 8, rng)
        w, free, _ = climb(M, V, False, 8, rng)
        # push until the cap, coast, brake and reverse at half
        p, x = np.zeros(n), 0.0
        for i in range(n):
            want = V if t[i] < 0.5 else -V
            p[i] = np.clip((want - x) * n, -1, 1)
            x += p[i] / n
        simple = np.linalg.norm(M @ p) / n**0.5
        flips = t[np.flatnonzero(np.diff(np.sign(np.where(np.abs(u) < 1e-6, 0, u))[np.abs(u) > 1e-6]))]
        cross = t[np.flatnonzero(np.diff(np.sign(speed)))]
        print(f"  {V:5} | {v:.6f} | {simple:.6f} | {100*simple/v:.0f}% | speed changes sign at {np.round(cross, 2)} | {w:.6f}, at {np.round(t[np.flatnonzero(np.diff(np.sign(free)))], 2)}", flush=True)
