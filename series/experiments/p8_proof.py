"""Paper 8, Theorem 6 (m = k: one reversal, half way): the steps that can be checked by machine."""
import mpmath as mp
import sympy as sp
from p8_knots import left

t, x = sp.symbols("t x", positive=True)
print("last step: the ends of what is left agree in size only at half way")
for k in range(1, 6):
    legendre = [sp.expand(sp.legendre(j, 2 * t - 1)) for j in range(k + 1)]
    bend = 2 * (t - x) ** k / sp.factorial(k)  # the control turns from -1 to 1 at x; the part before is a polynomial
    fit = sum((2 * j + 1) * sp.integrate(sp.expand(bend * q), (t, x, 1)) * q for j, q in enumerate(legendre))
    start, end = -fit.subs(t, 0), (bend - fit).subs(t, 1)
    print(f"  k={k}: w(1) - (-1)^(k+1) w(0) =", sp.factor(sp.expand(end - (-1) ** (k + 1) * start)))

print("identity: w at an end, squared, over (2k+1) times the mean square of w, at the best control")
for k in range(1, 6):
    bend = lambda s: mp.mpf(2) * max(mp.mpf(0), s - mp.mpf(1) / 2) ** k / mp.factorial(k)
    q = [sp.lambdify(t, sp.legendre(j, 2 * t - 1), "mpmath") for j in range(k + 1)]
    c = [(2 * j + 1) * mp.quad(lambda s: bend(s) * p(s), [0, 0.5, 1]) for j, p in enumerate(q)]
    w1 = bend(mp.mpf(1)) - sum(a * p(mp.mpf(1)) for a, p in zip(c, q))
    print(f"  k={k}: {mp.nstr(w1**2 / ((2*k+1) * left([mp.mpf(1)/2], k, k)), 12)}")

print("controls with more reversals that cannot be bettered by small shifts one at a time: how many joint shifts better them?")
h = mp.mpf(10) ** -6


def slope(f, y, i):
    a, b = list(y), list(y)
    a[i] += h
    b[i] -= h
    return (f(a) - f(b)) / (2 * h)


for k in (1, 2, 3):
    for n in (2, 3, 4):
        f = lambda y: left(list(y), k, k) * 10**6
        guess = [mp.mpf(i + 1) / (n + 1) for i in range(n)]
        if n % 2 == 0:  # with an even number, two kinds of piece of different length
            a = mp.sqrt(n // 2 + 1)
            b = mp.sqrt(n // 2)
            plus, minus = 1 / (a * (a + b)), 1 / (b * (a + b))
            guess, at = [], mp.mpf(0)
            for i in range(n):
                at += plus if i % 2 == 0 else minus
                guess.append(at)
        try:
            y = [mp.mpf(v) for v in mp.findroot(lambda *y: [slope(f, y, i) for i in range(n)], guess, tol=1e-12, maxsteps=40)]
        except (ValueError, ZeroDivisionError):
            print(f"  k={k}, {n} reversals: no such control found from this start")
            continue
        H = mp.matrix(n, n)
        for i in range(n):
            for j in range(n):
                H[i, j] = slope(lambda z: slope(f, z, j), y, i)
        up = sum(1 for e in mp.eigsy((H + H.T) / 2, eigvals_only=True) if e > 1e-6)
        ratio = mp.sqrt(f(y) / f([mp.mpf(1) / 2]))
        print(f"  k={k}, {n} reversals at {[mp.nstr(v, 4) for v in y]}: leaves {mp.nstr(ratio, 4)} of the best; {up} directions better it")
