import numpy as np
from fractions import Fraction

f32 = np.float32
f64 = np.float64

# ---------- (a) staircase: circle 200 nm across at x = 0.17 m, float32 metres ----------
th = np.linspace(0, 2 * np.pi, 3600, endpoint=False)
Rc = 100e-9
X = 0.17 + Rc * np.cos(th)
Y = Rc * np.sin(th)
print("A. float32 absolute metres")
print("  ulp at 0.17 m (nm):", float(np.spacing(f32(0.17))) * 1e9)
ex = np.abs(X.astype(f32).astype(f64) - X) * 1e9
ey = np.abs(Y.astype(f32).astype(f64) - Y) * 1e9
print("  worst x error (nm):", ex.max(), " worst y error (nm):", ey.max())
print("  distinct x values after f32:", len(np.unique(X.astype(f32))))

# ---------- (b) tile rule: local offset from reference, float32 ----------
print("B. tile-relative: reference kept in float64, offsets in float32")
print("  paper-rule D = 1nm / 2^-24 (m):", 1e-9 / 2.0 ** -24)
print("  binade rule 2^-5 (m):", 2.0 ** -5)
for D in [1e-4, 1e-3, 5e-3, 0.0156, 0.0157, 0.0167, 0.0168, 0.0200, 0.0312, 0.0313, 0.0625, 0.1, 0.5, 1.0]:
    Rt = 0.17 - D
    local = X - Rt
    loc32 = local.astype(f32).astype(f64)
    e_local = np.abs(loc32 - local).max() * 1e9
    print(f"  D={D:<8g} worst local error nm = {e_local:.4f}")

print("B-misuse. reference itself stored in float32, GPU adds it back in float32")
for D in [0.01, 0.1, 0.5]:
    Rt = 0.17 - D
    R32 = f32(Rt)
    loc32 = (X - R32.astype(f64)).astype(f32)
    rend = (R32 + loc32).astype(f32)  # float32 add, as a shader would do
    print(f"  D={D:<6g} worst error vs truth nm = {np.abs(rend.astype(f64) - X).max() * 1e9:.3f}")

# ---------- (c) Mandelbrot deep zoom about c = i, complex64, width 1e-20 ----------
W = Fraction(1, 10 ** 20)
NX = NY = 64
MAXIT = 300
N = MAXIT + 1

ref = np.zeros(N, dtype=np.complex64)
Zf = 0j
for n in range(1, N):
    Zf = Zf * Zf + 1j  # exact Gaussian integers for C = i
    ref[n] = np.complex64(Zf)
print("C. reference orbit of i, first 6:", ref[:6])

def offs(n):
    return [Fraction(2 * k - n + 1, 2 * n) * W for k in range(n)]

ox = offs(NX)
oy = offs(NY)
dre = np.array([[float(x) for x in ox] for _ in oy], dtype=f64)
dim = np.array([[float(y) for _ in ox] for y in oy], dtype=f64)
delta = (dre + 1j * dim).astype(np.complex64)

def perturb(delta, ref, maxit, rebase=True):
    d = np.zeros(delta.shape, np.complex64)
    m = np.zeros(delta.shape, np.int64)
    esc = np.full(delta.shape, -1)
    active = np.ones(delta.shape, bool)
    nreb = 0
    for it in range(1, maxit + 1):
        Z = ref[m]
        d = (2 * Z * d + d * d + delta).astype(np.complex64)
        m = m + 1
        z = (ref[m] + d).astype(np.complex64)
        newly = active & (np.abs(z) > 2)
        esc[newly] = it
        active &= ~newly
        if rebase:
            rb = active & (np.abs(z) < np.abs(d))
            nreb += int(rb.sum())
            d = np.where(rb, z, d).astype(np.complex64)
            m = np.where(rb, 0, m)
    return esc, nreb

esc_p, nreb = perturb(delta, ref, MAXIT, True)
esc_np, _ = perturb(delta, ref, MAXIT, False)
print("C. rebases performed:", nreb)

# naive complex64 absolute iteration
c_abs = (np.complex64(1j) + delta)
print("C. naive complex64 distinct c values:", len(np.unique(c_abs)))

S_P = 1200
S = 1 << S_P
def exact_esc(ixy):
    ix, iy = ixy
    cr = round(ox[ix] * S)
    ci = S + round(oy[iy] * S)
    zr = zi = 0
    lim = 4 * S * S
    for n in range(1, MAXIT + 1):
        zr, zi = ((zr * zr - zi * zi) >> S_P) + cr, ((2 * zr * zi) >> S_P) + ci
        if zr * zr + zi * zi > lim:
            return n
    return -1

pix = [(a, b) for a in range(NX) for b in range(NY)]
ex_vals = {p: exact_esc(p) for p in pix}
ex_arr = np.array([[ex_vals[(a, b)] for a in range(NX)] for b in range(NY)])
print("C. exact distinct escape counts:", len(np.unique(ex_arr)), " inside (-1):", int((ex_arr == -1).sum()))
print("C. perturbed+rebase matches exact:", int((esc_p == ex_arr).sum()), "of", NX * NY)
print("C. perturbed WITHOUT rebase matches exact:", int((esc_np == ex_arr).sum()), "of", NX * NY)
print("C. sample pixels (ix,iy): exact, perturbed, no-rebase")
for p in [(0, 0), (5, 40), (32, 32), (50, 10), (63, 63), (20, 20)]:
    print("  ", p, ex_vals[p], esc_p[p[1], p[0]], esc_np[p[1], p[0]])
