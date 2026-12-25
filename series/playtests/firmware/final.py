import sys; pass
from helpers import *
from audit import audit, canon, fingerprint, quant, forward, fold
rng = np.random.default_rng(7)
T = train('relu', 0)
Td = inject_dead(T, rng)
show('A honest re-export of T x100', [audit(T, costume(T, rng), DOM) for _ in range(100)])
show('B one weight +1% x20', [audit(T, bump(costume(T, rng), rng), DOM) for _ in range(20)])
show('C batch norm inside export x20', [audit(T, costume(T, rng, bn=1.0), DOM) for _ in range(20)])
Tt = train('tanh', 0)
show('D1 tanh permuted only x5', [audit(Tt, costume(Tt, rng, rescale=False), DOM) for _ in range(5)])
show('D2 tanh rescaled x5', [audit(Tt, costume(Tt, rng), DOM) for _ in range(5)])
fu = fingerprint(canon(Tt, DOM, unsafe=True)); fr = fingerprint(canon(costume(Tt, rng), DOM, unsafe=True))
print('    misuse on tanh with the check switched off: net %s, its rescaled disguise %s' % (fu, fr))
show('E dead neurons: tested = dead-injected net, export honest x10', [audit(Td, costume(Td, rng), DOM) for _ in range(10)])
show('E2 dead neurons: tested = plain T, export = dead-injected x10', [audit(T, costume(Td, rng), DOM) for _ in range(10)])
show('F twins scale 1 and 2, outgoing sums to 1, x10',
     [audit(T, costume(split_twin(T, 0, int(rng.integers(32)), 0.35), rng), DOM) for _ in range(10)])
show('F2 twins, outgoing sums to 1.1, x10',
     [audit(T, costume(split_twin(T, 0, int(rng.integers(32)), 0.4), rng), DOM) for _ in range(10)])
TL = copyL(T)
for l in TL[:-1]:
    l['act'] = 'leaky'; l['alpha'] = 0.01
show('G leaky ReLU honest x5', [audit(TL, costume(TL, rng), DOM) for _ in range(5)])

def probe_rel(A, B, n=2000):
    X = np.random.default_rng(0).uniform(0, 1, size=(n, A[0]['W'].shape[1]))
    yA, yB = forward(fold(A), X), forward(fold(B), X)
    return float(np.max(np.abs(yA - yB)) / max(1.0, np.max(np.abs(yA))))

print('\n4-bit, one grid per layer, biases kept. Distance = output difference on probes, relative')
print('  accuracy: T float %.4f' % acc(T))
wrong = quant(costume(T, rng))
print('  wrong costume (rescaled, not balanced) 4-bit: accuracy %.3f, probe diff %.2f, exact audit: %s' % (
    acc(wrong), probe_rel(T, wrong), audit(T, wrong, DOM)[0]))
hon = [quant(canon(costume(T, rng), None)) for _ in range(20)]
bump4 = [quant(canon(bump(costume(T, rng), rng), None)) for _ in range(20)]
oth = [quant(canon(costume(train('relu', 1), rng), None)) for _ in range(20)]
dh = [probe_rel(T, E) for E in hon]; db = [probe_rel(T, E) for E in bump4]; do = [probe_rel(T, E) for E in oth]
print('  balanced-then-4-bit honest copies x20: probe diff %.4f to %.4f, accuracy %.3f to %.3f' % (
    min(dh), max(dh), min(acc(E) for E in hon), max(acc(E) for E in hon)))
print('  one weight +1%% then balanced-then-4-bit x20: probe diff %.4f to %.4f' % (min(db), max(db)))
print('  other seed, balanced-then-4-bit x20: probe diff %.4f to %.4f' % (min(do), max(do)))
same_file = sum(all(np.array_equal(a['W'], b['W']) for a, b in zip(hon[0], E)) for E in bump4)
print('  1%%-changed files identical in every 4-bit code to the honest copy: %d of 20' % same_file)
tau = max(dh)
print('  threshold tau = largest honest distance (%.4f). Accepted: honest %d/20, one-weight-1%% %d/20, other seed %d/20' % (
    tau, sum(x <= tau for x in dh), sum(x <= tau for x in db), sum(x <= tau for x in do)))
print('  exact audit of balanced 4-bit copy:', audit(T, hon[0], DOM)[0])
