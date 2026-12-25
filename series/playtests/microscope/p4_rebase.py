import numpy as np
from fractions import Fraction
np.seterr(all="ignore")
MAXIT = 400
N = MAXIT + 1
ref = np.zeros(N, dtype=np.complex64)
Zf = 0j
for n in range(1, N):
    Zf = Zf * Zf + 1j
    ref[n] = np.complex64(Zf)

def perturb(delta, maxit, rebase):
    d = np.zeros(delta.shape, np.complex64)
    m = np.zeros(delta.shape, np.int64)
    esc = np.full(delta.shape, -1)
    active = np.ones(delta.shape, bool)
    for it in range(1, maxit + 1):
        d = (2 * ref[m] * d + d * d + delta).astype(np.complex64)
        m = m + 1
        z = (ref[m] + d).astype(np.complex64)
        newly = active & (np.abs(z) > 2)
        esc[newly] = it
        active &= ~newly
        if rebase:
            rb = active & (np.abs(z) < np.abs(d))
            d = np.where(rb, z, d).astype(np.complex64)
            m = np.where(rb, 0, m)
    return esc

S_P = 1500
S = 1 << S_P
def exact_esc(cr_f, ci_f):
    cr = round(Fraction(cr_f) * S)
    ci = S + round(Fraction(ci_f) * S)
    zr = zi = 0
    lim = 4 * S * S
    for n in range(1, MAXIT + 1):
        zr, zi = ((zr * zr - zi * zi) >> S_P) + cr, ((2 * zr * zi) >> S_P) + ci
        if zr * zr + zi * zi > lim:
            return n
    return -1

for W in [1e-2, 1e-4, 1e-6]:
    n = 24
    o = np.linspace(-W / 2, W / 2, n)
    dre, dim = np.meshgrid(o, o)
    delta = (dre + 1j * dim).astype(np.complex64)
    p_on = perturb(delta, MAXIT, True)
    p_off = perturb(delta, MAXIT, False)
    ex = np.array([[exact_esc(float(dre[j, i]), float(dim[j, i])) for i in range(n)] for j in range(n)])
    print(f"W={W:g}: exact distinct={len(np.unique(ex))} inside={int((ex==-1).sum())} "
          f"rebase match={int((p_on==ex).sum())}/{n*n} no-rebase match={int((p_off==ex).sum())}/{n*n}")
