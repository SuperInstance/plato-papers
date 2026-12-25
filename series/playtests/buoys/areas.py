#!/usr/bin/env python3
# Cell area spread of the golden grid (midpoint 4-split of the icosahedron faces), by level.
import sys, numpy as np
from cells import corners, faces, PHI

V = np.array([[c[0] + c[1]*PHI for c in v] for v in corners()], dtype=float)  # 12 x 3
F = faces(corners())
faceverts = np.array([[V[i], V[j], V[k]] for (i, j, k) in F])  # 20 x 3 x 3

def sph_area(a, b, c):
    a = a/np.linalg.norm(a, axis=-1, keepdims=True)
    b = b/np.linalg.norm(b, axis=-1, keepdims=True)
    c = c/np.linalg.norm(c, axis=-1, keepdims=True)
    trip = np.abs(np.einsum('...i,...i', a, np.cross(b, c)))
    den = 1 + np.einsum('...i,...i', a, b) + np.einsum('...i,...i', b, c) + np.einsum('...i,...i', c, a)
    return 2*np.arctan2(trip, den)

# golden split: child corner i = (p_i, m_ij, m_ik); middle = (m_jk, m_ik, m_ij)
def split(T):
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    mAB, mBC, mCA = (A+B)/2, (B+C)/2, (C+A)/2
    kids = [np.stack([A, mAB, mCA], 1), np.stack([B, mBC, mAB], 1),
            np.stack([C, mCA, mBC], 1), np.stack([mBC, mCA, mAB], 1)]
    return np.concatenate(kids, 0)

# theorem 4 check on the icosahedron face: (R/d)^3 with R = corner distance, d = distance to face plane
p0, p1, p2 = faceverts[0]
n = np.cross(p1-p0, p2-p0); n /= np.linalg.norm(n)
d = abs(np.dot(p0, n)); R = np.linalg.norm(p0)
print("icosahedron face: d = %.5f, R = %.5f, (R/d)^3 = %.4f" % (d, R, (R/d)**3))

T = faceverts.copy()
for L in range(0, 7):
    A = sph_area(T[:, 0], T[:, 1], T[:, 2])
    tot = A.sum()
    mean = A.mean()
    print("level %d: cells %7d  sum/4pi %.6f  max/min %.4f  max/mean %.4f  min/mean %.4f  share >10%% off mean %.3f" % (
        L, len(A), tot/(4*np.pi), A.max()/A.min(), A.max()/mean, A.min()/mean,
        np.mean(np.abs(A/mean - 1) > 0.10)))
    if L < 6: T = split(T)
