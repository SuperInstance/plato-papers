import sys, hashlib, warnings
import numpy as np
from reg import *
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
warnings.filterwarnings('ignore')

X, y = load_digits(return_X_y=True); X = X / 16.0
Xtr, ytr, Xte, yte = X[:1300], y[:1300], X[1300:], y[1300:]

def to_net(clf):
    return [(W.T.copy(), b.copy()) for W, b in zip(clf.coefs_, clf.intercepts_)]

def acc(net, act=relu):
    return (forward(net, Xte, act).argmax(1) == yte).mean()

def reexport(net, rng, scale=1.5):
    net = [(W.copy(), b.copy()) for W, b in net]
    for k in range(len(net) - 1):
        a = np.exp(rng.normal(0, scale, net[k][0].shape[0]))
        W, b = net[k]; net[k] = (W * a[:, None], b * a)
        Wn, bn = net[k + 1]; net[k + 1] = (Wn / a[None, :], bn)
    for k in range(len(net) - 1):
        p = rng.permutation(net[k][0].shape[0])
        W, b = net[k]; net[k] = (W[p], b[p])
        Wn, bn = net[k + 1]; net[k + 1] = (Wn[:, p], bn)
    return net

def inject(net, rng):
    W1, b1 = net[0][0].copy(), net[0][1].copy()
    W2, b2 = net[1][0].copy(), net[1][1].copy()
    W3, b3 = net[2][0].copy(), net[2][1].copy()
    # dead: layer-1 neuron, zero in, zero bias, nonzero out
    W1 = np.vstack([W1, np.zeros((1, W1.shape[1]))]); b1 = np.append(b1, 0.0)
    W2 = np.hstack([W2, rng.normal(0, 0.1, (W2.shape[0], 1))])
    # duplicate pair: copy neuron 3, split its out column
    W1 = np.vstack([W1, W1[3:4]]); b1 = np.append(b1, b1[3])
    W2[:, 3] /= 2; W2 = np.hstack([W2, W2[:, 3:4]])
    # unused: layer-2 neuron with nonzero in, zero out
    W2 = np.vstack([W2, rng.normal(0, 0.3, (1, W2.shape[1]))]); b2 = np.append(b2, rng.normal(0, 0.3))
    W3 = np.hstack([W3, np.zeros((W3.shape[0], 1))])
    return [(W1, b1), (W2, b2), (W3, b3)]

def raw_hash(net):
    h = hashlib.sha256()
    for W, b in net:
        h.update(W.tobytes()); h.update(b.tobytes())
    return h.hexdigest()[:12]

print("== base relu 32,32 ==")
clf = MLPClassifier((32, 32), max_iter=300, random_state=0).fit(Xtr, ytr)
base = to_net(clf)
print("float acc", acc(base), "shapes", [W.shape for W, _ in base])

rng = np.random.default_rng(1)
Mfull = inject(base, rng)
print("injected max output diff", np.abs(forward(Mfull, Xte) - forward(base, Xte)).max())
try:
    balance(Mfull)
except ValueError as e:
    print("balance without prune ->", e)
P = prune(Mfull)
print("pruned shapes", [W.shape for W, _ in P])
print("prune preserves output", np.abs(forward(P, Xte) - forward(base, Xte)).max())
print("canonical shapes", [W.shape for W, _ in canonical(Mfull)])
print("fingerprint base", fingerprint(base), "Mfull", fingerprint(Mfull))

# Claim check: balancing is a minimum of sum of squares
bal, its = balance(P)
F = lambda n: sum((W**2).sum() + (b**2).sum() for W, b in n)
rng2 = np.random.default_rng(2)
worse = 0
for _ in range(50):
    d = [rng2.normal(0, 0.01, W.shape[0]) for W, _ in bal[:-1]]
    pert = [(W * np.exp(dd)[:, None], b * np.exp(dd)) for (W, b), dd in zip(bal[:-1], d)]
    # rescale next layer to keep function (perturbation is a costume change only if undone)
    pert = pert + [bal[-1]]
    for k in range(len(bal) - 1):
        Wn, bn = pert[k + 1]; pert[k + 1] = (Wn / np.exp(d[k])[None, :], bn)
    worse += F(pert) >= F(bal) - 1e-12
print("balance iters", its, "F", F(bal), "perturbations not lower", worse, "/ 50")

print("\n== 50 re-exports of Mfull ==")
rng3 = np.random.default_rng(7)
exports = [reexport(Mfull, rng3) for _ in range(50)]
print("max output diff over exports", max(np.abs(forward(e, Xte) - forward(base, Xte)).max() for e in exports))
print("distinct raw checksums", len({raw_hash(e) for e in exports}))
fps = [fingerprint(e) for e in exports]
print("distinct registry fingerprints", len(set(fps)), set(fps), "== base:", fingerprint(base) in set(fps))

print("\n== 4-bit ==")
res = {"as stored, per-tensor": [], "as stored, per-channel": [], "registry repair, per-tensor": [], "float canonical": []}
for e in exports:
    res["as stored, per-tensor"].append(acc(quant4(e)))
    res["as stored, per-channel"].append(acc(quant4(e, per_channel=True)))
    c = canonical(e)
    res["registry repair, per-tensor"].append(acc(quant4(c)))
    res["float canonical"].append(acc(c))
for k, v in res.items():
    v = np.array(v) * 100
    print(f"{k:30s} mean {v.mean():6.2f}  min {v.min():6.2f}  max {v.max():6.2f}")
print("float Mfull", acc(Mfull), " base 4-bit per-tensor", acc(quant4(base)))

print("\n== misuse: tanh ==")
clf_t = MLPClassifier((32, 32), activation='tanh', max_iter=300, random_state=0).fit(Xtr, ytr)
nt = to_net(clf_t)
et = reexport(nt, np.random.default_rng(3))
rel = np.abs(forward(et, Xte, np.tanh) - forward(nt, Xte, np.tanh)).max() / np.abs(forward(nt, Xte, np.tanh)).max()
print("tanh re-export rel output change", rel, "acc as trained", (forward(nt, Xte, np.tanh).argmax(1) == yte).mean())
try:
    register(et, Xte[:50], act=np.tanh); print("tanh: registered (no refusal)")
except ValueError as e:
    print("tanh registry ->", e)
print("tanh fingerprint distinct from re-export:", fingerprint(nt) != fingerprint(et))

print("\n== misuse: batch norm after ReLU, unfolded ==")
Z1 = relu(Xtr @ base[0][0].T + base[0][1])
mu, sd = Z1.mean(0), Z1.std(0) + 1e-5
gam = np.random.default_rng(4).uniform(0.7, 1.3, Z1.shape[1]); beta = np.random.default_rng(5).normal(0, 0.3, Z1.shape[1])
def bn_forward(W1, b1, Wb, bb, W2, b2, W3, b3, Xs):
    h = relu(Xs @ W1.T + b1)
    y = gam * (h - mu) / sd + beta
    return forward([(W2, b2), (W3, b3)], y) if False else (relu(y @ W2.T + b2) @ W3.T + b3)
W1, b1 = base[0]; W2, b2 = base[1]; W3, b3 = base[2]
ref_bn = bn_forward(W1, b1, None, None, W2, b2, W3, b3, Xte)
# rescale neuron 5 of layer 1 by a=3 and compensate next layer, which is the disguise
a = np.ones(32); a[5] = 3.0
W1r, b1r = W1 * a[:, None], b1 * a
W2r = W2 / a[None, :]
resc = bn_forward(W1r, b1r, None, None, W2r, b2, W3, b3, Xte)
print("BN rescale changes output, rel", np.abs(resc - ref_bn).max() / np.abs(ref_bn).max())
# fold BN into layer 2: A*h + c
A = gam / sd; c = beta - A * mu
W2f = W2 * A[None, :]; b2f = b2 + W2 @ c
folded = [(W1, b1), (W2f, b2f), (W3, b3)]
print("fold exact? max diff", np.abs(forward(folded, Xte) - ref_bn).max())
W2fr = W2r * A[None, :]
print("folded net, rescaled: output change rel", np.abs(forward([(W1r, b1r), (W2fr, b2f), (W3, b3)], Xte) - ref_bn).max() / np.abs(ref_bn).max())
try:
    register(folded, Xte[:50]); print("folded BN: registered OK")
except ValueError as e:
    print("folded ->", e)
try:
    register([(W1r, b1r), (W2fr, b2f), (W3, b3)], Xte[:50]); print("rescaled folded: registered OK")
except ValueError as e:
    print("rescaled folded ->", e)
