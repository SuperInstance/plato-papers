import sys, random
import golden_addr as G
from decimal import Decimal, getcontext
getcontext().prec = 80
random.seed(7)
lines = [l.split() for l in open('directions.txt')]
dirs = [(int(a), int(b), int(c)) for _, a, b, c in lines]
# 1. scale invariance at 20 cuts
bad = 0
for d in dirs[:2000]:
    base = G.encode(d, 20)
    for k in (2, 3, 7):
        if G.encode(tuple(k*x for x in d), 20) != base: bad += 1
print('scale invariance failures (2000 dirs x k=2,3,7):', bad)
# 2. Lemma 1 sign vs 80-digit decimal
sq5 = Decimal(5).sqrt()
mis = 0
for _ in range(20000):
    a, b = random.randint(-10**12, 10**12), random.randint(-10**12, 10**12)
    exact = Decimal(a) + Decimal(b)*(1+sq5)/2
    s = (exact > 0) - (exact < 0)
    if G.zsgn((a, b)) != s: mis += 1
print('Lemma 1 sign mismatches vs decimal (20000):', mis)
# 3. decoder round trip: random addresses at several levels
def decode_round(n, count):
    ok = 0; fails = []
    for _ in range(count):
        f = random.randrange(60)
        digs = [random.randrange(4) for _ in range(n)]
        addr = n*2**59 + (f * 4**n + sum(g*4**(n-1-k) for k, g in enumerate(digs)))
        c = G.decode(addr)
        d = tuple(int(round(x * 2**40)) for x in c)
        if d == (0, 0, 0): fails.append('zero'); continue
        if G.encode(d, n) == addr: ok += 1
        else: fails.append(addr)
    return ok, len(fails)
for n in (4, 12, 20, 26, 30):
    print('round trip level', n, 'ok/fail:', decode_round(n, 300))
# 4. layout limit: largest address bits
print('address with n=26 face 59 fits in 59 bits:', (59 * 4**26 + 4**26 - 1) < 2**59)
print('address with n=27 face 59 fits in 59 bits:', (59 * 4**27 + 4**27 - 1) < 2**59)
