import sys, time
from collections import Counter
import numpy as np
from audit import audit, canon, fingerprint, forward, fold, quant, canon_distance, CannotTell
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split

DOM = (0.0, 1.0)
D = load_digits()
Xtr, Xte, ytr, yte = train_test_split(D.data / 16.0, D.target, train_size=1300, test_size=497, random_state=0)


def copyL(layers):
    return [{**l, 'W': np.array(l['W'], float).copy(), 'b': np.array(l['b'], float).copy()} for l in layers]


def train(act, seed):
    m = MLPClassifier(hidden_layer_sizes=(32, 32), activation=act, max_iter=500, random_state=seed).fit(Xtr, ytr)
    n = len(m.coefs_)
    return [{'W': W.T.copy(), 'b': b.copy(), 'act': (act if k < n - 1 else 'linear')}
            for k, (W, b) in enumerate(zip(m.coefs_, m.intercepts_))]


def acc(L):
    return float(np.mean(np.argmax(forward(fold(L), Xte), 1) == yte))


def costume(layers, rng, rescale=True, perm=True, bn=0.0):
    L = copyL(layers)
    nh = len(L) - 1
    if rescale:
        for k in range(nh):
            s = np.exp(1.5 * rng.standard_normal(L[k]['W'].shape[0]))
            L[k]['W'] = s[:, None] * L[k]['W']; L[k]['b'] = s * L[k]['b']; L[k + 1]['W'] = L[k + 1]['W'] / s[None, :]
    if perm:
        for k in range(nh):
            p = rng.permutation(L[k]['W'].shape[0])
            L[k]['W'] = L[k]['W'][p]; L[k]['b'] = L[k]['b'][p]; L[k + 1]['W'] = L[k + 1]['W'][:, p]
    for k in range(nh):
        if rng.random() < bn:
            n = L[k]['W'].shape[0]
            g = np.exp(0.5 * rng.standard_normal(n)); bt = rng.standard_normal(n)
            mu = rng.standard_normal(n); var = np.exp(rng.standard_normal(n))
            A = g / np.sqrt(var + 1e-5); c = bt - A * mu
            Wn = L[k + 1]['W'] / A[None, :]
            L[k + 1]['b'] = L[k + 1]['b'] - Wn @ c; L[k + 1]['W'] = Wn
            L[k]['bn_post'] = dict(gamma=g, beta=bt, mean=mu, var=var, eps=1e-5)
    return L


def bump(layers, rng):
    L = copyL(layers)
    k = int(rng.integers(len(L)))
    W = L[k]['W']
    W[int(rng.integers(W.shape[0])), int(rng.integers(W.shape[1]))] *= 1.01
    return L


def inject_dead(layers, rng):
    L = copyL(layers)
    d = L[0]['W'].shape[1]; n2 = L[1]['W'].shape[0]
    L[0]['W'] = np.vstack([L[0]['W'], rng.normal(0, 0.1, (1, d)), rng.normal(0, 0.1, (1, d))])
    L[0]['b'] = np.concatenate([L[0]['b'], [-1000.0], [0.5]])   # first: dead on [0,1]; second: unused
    L[1]['W'] = np.hstack([L[1]['W'], rng.normal(0, 1, (n2, 1)), np.zeros((n2, 1))])
    return L


def split_twin(layers, k, i, colB):
    L = copyL(layers)
    w = L[k]['W'][i].copy(); bb = L[k]['b'][i]; v = L[k + 1]['W'][:, i].copy()
    L[k]['W'] = np.vstack([L[k]['W'], 2 * w[None, :]]); L[k]['b'] = np.append(L[k]['b'], 2 * bb)
    L[k + 1]['W'][:, i] = 0.3 * v
    L[k + 1]['W'] = np.hstack([L[k + 1]['W'], (colB * v)[:, None]])
    return L


def show(name, res):
    c = Counter(v for v, _ in res)
    print(f'{name}: {dict(c)}')
    print('    e.g.:', res[0][1][:200])


