"""Audit tool built from paper 3 (canonical form of a ReLU network) plus a probe check."""
import hashlib
import numpy as np


class CannotTell(Exception):
    pass


def _act(z, l):
    a = l['act']
    if a == 'relu':
        return np.maximum(z, 0.0)
    if a == 'leaky':
        return np.where(z > 0, z, l['alpha'] * z)
    if a == 'tanh':
        return np.tanh(z)
    raise ValueError(a)


def _affine(bn):
    A = np.asarray(bn['gamma'], float) / np.sqrt(np.asarray(bn['var'], float) + bn['eps'])
    c = np.asarray(bn['beta'], float) - A * np.asarray(bn['mean'], float)
    return A, c


def fold(layers):
    """Fold batch norm. bn_post on hidden layer k goes into layer k+1; bn_pre (A>0) into its own layer."""
    L = [{'W': np.array(l['W'], float), 'b': np.array(l['b'], float), 'act': l['act'],
          'alpha': float(l.get('alpha', 0.01))} for l in layers]
    for k, l in enumerate(layers):
        if l.get('bn_pre'):
            A, c = _affine(l['bn_pre'])
            if np.any(A <= 0):
                raise CannotTell(f'layer {k}: pre-activation batch norm with non-positive scale cannot be folded')
            L[k]['W'] = A[:, None] * L[k]['W']
            L[k]['b'] = A * L[k]['b'] + c
    for k, l in enumerate(layers):
        if l.get('bn_post'):
            if k + 1 >= len(L):
                raise CannotTell('batch norm after the output layer')
            A, c = _affine(l['bn_post'])
            Wn = L[k + 1]['W']
            L[k + 1]['W'] = Wn * A[None, :]
            L[k + 1]['b'] = L[k + 1]['b'] + Wn @ c
    return L


def forward(L, X):
    h = X
    for l in L[:-1]:
        h = _act(h @ l['W'].T + l['b'], l)
    return h @ L[-1]['W'].T + L[-1]['b']


def _bounds(L, lo, hi):
    d = L[0]['W'].shape[1]
    lo = np.broadcast_to(np.asarray(lo, float), (d,))
    hi = np.broadcast_to(np.asarray(hi, float), (d,))
    mid, rad = (lo + hi) / 2, (hi - lo) / 2
    out = []
    for l in L[:-1]:
        zm = l['W'] @ mid + l['b']
        zr = np.abs(l['W']) @ rad
        out.append((zm - zr, zm + zr))
        al, ah = _act(zm - zr, l), _act(zm + zr, l)
        mid, rad = (al + ah) / 2, (ah - al) / 2
    return out


def _remove(L, k, i, const=0.0):
    nxt = L[k + 1]
    if const:
        nxt['b'] = nxt['b'] + nxt['W'][:, i] * const
    L[k]['W'] = np.delete(L[k]['W'], i, axis=0)
    L[k]['b'] = np.delete(L[k]['b'], i)
    nxt['W'] = np.delete(nxt['W'], i, axis=1)


def _prune_once(L, domain):
    zb = _bounds(L, *domain) if domain is not None else None
    for k in range(len(L) - 1):
        l, nxt = L[k], L[k + 1]
        for i in range(l['W'].shape[0]):
            if not np.any(nxt['W'][:, i]):          # nothing leaves: no effect at all
                _remove(L, k, i); return True
            if not np.any(l['W'][i, :]):            # nothing enters: constant relu(b), fold into next bias
                b = l['b'][i]
                c = b if b > 0 else (l['alpha'] * b if l['act'] == 'leaky' else 0.0)
                _remove(L, k, i, c); return True
            if zb is not None and l['act'] == 'relu' and zb[k][1][i] <= 0:   # provably off on the declared domain
                _remove(L, k, i); return True
    return False


def _merge_once(L):
    for k in range(len(L) - 1):
        R = np.hstack([L[k]['W'], L[k]['b'][:, None]])
        nr = np.linalg.norm(R, axis=1)
        U = R / nr[:, None]
        for i in range(len(R)):
            for j in range(i + 1, len(R)):
                if np.max(np.abs(U[i] - U[j])) < 1e-9:   # positive multiples: twins
                    f = nr[j] / nr[i]
                    L[k + 1]['W'][:, i] += f * L[k + 1]['W'][:, j]
                    _remove(L, k, j)
                    return True
    return False


def _balance(L, max_rounds=20000):
    for r in range(max_rounds):
        worst = 0.0
        for k in range(len(L) - 1):
            inn = np.sum(L[k]['W'] ** 2, axis=1) + L[k]['b'] ** 2
            out = np.sum(L[k + 1]['W'] ** 2, axis=0)
            a = (out / inn) ** 0.25
            L[k]['W'] = L[k]['W'] * a[:, None]
            L[k]['b'] = L[k]['b'] * a
            L[k + 1]['W'] = L[k + 1]['W'] / a[None, :]
            worst = max(worst, float(np.max(np.abs(np.log(a)))))
        if worst < 1e-13:
            return r
    raise CannotTell(f'balancing did not converge in {max_rounds} rounds')


def _sort(L):
    for k in range(len(L) - 1):
        R = np.hstack([L[k]['W'], L[k]['b'][:, None]])
        nrm = np.sqrt(np.sum(R ** 2, axis=1))
        keys = [(round(float(nrm[i]), 9), tuple(float(x) + 0.0 for x in np.round(R[i], 6)))
                for i in range(len(R))]
        order = sorted(range(len(R)), key=lambda i: keys[i])
        L[k]['W'] = L[k]['W'][order]
        L[k]['b'] = L[k]['b'][order]
        L[k + 1]['W'] = L[k + 1]['W'][:, order]


def fingerprint(L):
    h = hashlib.sha256()
    for l in L:
        h.update(f"{l['act']}:{l['alpha'] if l['act'] == 'leaky' else ''}:{l['W'].shape}".encode())
        for arr in (l['W'], l['b'][:, None]):
            h.update((np.round(arr, 6) + 0.0).tobytes())
    return h.hexdigest()[:16]


def canon(layers, domain, unsafe=False):
    L = fold(layers)
    if not unsafe:
        for l in L[:-1]:
            if l['act'] not in ('relu', 'leaky'):
                raise CannotTell(f"activation '{l['act']}' is not positively scale-invariant: "
                                 "rescaling changes the function, so the fingerprint cannot identify the network")
    while _prune_once(L, domain) or _merge_once(L):
        pass
    _balance(L)
    _sort(L)
    return L


def audit(T, E, domain, n_probe=2000, seed=0, tol=1e-9):
    lo, hi = domain
    d = T[0]['W'].shape[1]
    if E[0]['W'].shape[1] != d or E[-1]['W'].shape[0] != T[-1]['W'].shape[0]:
        return 'different', 'input or output size differs'
    X = np.random.default_rng(seed).uniform(lo, hi, size=(n_probe, d))
    yT, yE = forward(fold(T), X), forward(fold(E), X)
    scale = max(1.0, float(np.max(np.abs(yT))))
    diff = np.max(np.abs(yT - yE), axis=1)
    rel = float(diff.max() / scale)
    if rel > tol:
        return 'different', (f'probe input {int(diff.argmax())} (in the declared domain) gives outputs that differ '
                             f'by {rel:.2e} relative: the exported network computes another function')
    try:
        cT, cE = canon(T, domain), canon(E, domain)
    except CannotTell as e:
        return 'cannot tell', f'{e}; probes agree to {rel:.1e}'
    fT, fE = fingerprint(cT), fingerprint(cE)
    if fT == fE:
        # the match may rely on pruning neurons that are provably off on the domain
        if fingerprint(canon(T, None)) == fingerprint(canon(E, None)):
            return 'same', f'canonical fingerprint {fT} matches with no pruning; probes agree to {rel:.1e}'
        return 'cannot tell', ('same function on the declared domain, but the stored weights differ in neurons '
                               'that are provably off on that domain; the file is not the tested file')
    return 'cannot tell', (f'probes agree to {rel:.1e} but canonical fingerprints differ ({fT} vs {fE}); '
                           'same function on probes, different parametrisation or a difference below the probes')


def canon_distance(T, E, domain):
    """Largest entry difference between canonical forms, relative to each layer's largest weight."""
    cT, cE = canon(T, domain), canon(E, domain)
    if [l['W'].shape for l in cT] != [l['W'].shape for l in cE]:
        return float('inf')
    worst = 0.0
    for a, b in zip(cT, cE):
        s = float(np.max(np.abs(a['W'])))
        worst = max(worst, float(np.max(np.abs(a['W'] - b['W']))) / s)
    return worst


def quant(layers, bits=4):
    """One uniform grid per layer for the weights; biases kept."""
    out = []
    for l in layers:
        W = np.array(l['W'], float)
        lo, hi = W.min(), W.max()
        step = (hi - lo) / (2 ** bits - 1)
        out.append({**l, 'W': np.round((W - lo) / step) * step + lo})
    return out
