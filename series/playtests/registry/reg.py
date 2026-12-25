import numpy as np
import hashlib


def relu(z):
    return np.maximum(z, 0.0)


def forward(net, X, act=relu):
    # net: list of (W, b), W shape (out, in). Last layer has no activation.
    h = X
    for k, (W, b) in enumerate(net):
        z = h @ W.T + b
        h = z if k == len(net) - 1 else act(z)
    return h


def prune(net):
    # Remove hidden neurons with an all-zero incoming row (weights and bias)
    # or with an all-zero outgoing column. Repeat until nothing changes.
    net = [(W.copy(), b.copy()) for W, b in net]
    while True:
        cut = False
        for k in range(len(net) - 1):
            W, b = net[k]
            Wn, bn = net[k + 1]
            keep = (np.abs(W).sum(1) + np.abs(b) > 0) & (np.abs(Wn).sum(0) > 0)
            if not keep.all():
                net[k] = (W[keep], b[keep])
                net[k + 1] = (Wn[:, keep], bn)
                cut = True
        if not cut:
            return net


def balance(net, sweeps=500, tol=1e-13):
    # Equi-normalisation: per hidden neuron a = sqrt(norm_out / norm_in),
    # sweep layer by layer until no factor moves.
    net = [(W.copy(), b.copy()) for W, b in net]
    for it in range(sweeps):
        worst = 0.0
        for k in range(len(net) - 1):
            W, b = net[k]
            Wn, bn = net[k + 1]
            n_in = np.sqrt((W ** 2).sum(1) + b ** 2)
            n_out = np.sqrt((Wn ** 2).sum(0))
            if (n_in == 0).any() or (n_out == 0).any():
                raise ValueError("neuron with zero incoming or outgoing norm: prune first")
            a = np.sqrt(n_out / n_in)
            net[k] = (W * a[:, None], b * a)
            net[k + 1] = (Wn / a[None, :], bn)
            worst = max(worst, np.abs(np.log(a)).max())
        if worst < tol:
            return net, it + 1
    raise RuntimeError("balancing did not converge")


def merge(net):
    # Two hidden neurons whose incoming rows (with bias) differ only by a positive factor
    # compute the same value up to that factor: fold them into one.
    # (Changed after the play test, which compared rows without first removing their scale.)
    net = [(W.copy(), b.copy()) for W, b in net]
    merged = False
    for k in range(len(net) - 1):
        W, b = net[k]
        Wn, bn = net[k + 1]
        size = np.sqrt((W ** 2).sum(1) + b ** 2)
        first, keep, cols = {}, [], []
        for i in range(W.shape[0]):
            t = tuple(np.round(np.append(W[i], b[i]) / size[i], 9) + 0.0)
            if t in first:
                j = first[t]
                cols[j] += Wn[:, i] * (size[i] / size[keep[j]])
                merged = True
            else:
                first[t] = len(keep)
                keep.append(i)
                cols.append(Wn[:, i].copy())
        if len(keep) < W.shape[0]:
            net[k] = (W[keep], b[keep])
            net[k + 1] = (np.stack(cols, 1), bn)
    return net, merged


def canonical(net):
    net = prune(net)
    while True:
        net, _ = balance(net)
        net, merged = merge(net)
        if not merged:
            break
        net = prune(net)
    out, perm = [], None
    for k, (W, b) in enumerate(net):
        if perm is not None:
            W = W[:, perm]
        if k < len(net) - 1:
            norm = np.sqrt((W ** 2).sum(1) + b ** 2)
            order = sorted(range(W.shape[0]), key=lambda i: (
                round(float(norm[i]), 9), tuple(np.round(W[i], 9) + 0.0), round(float(b[i]), 9)))
            perm = np.array(order)
            W, b = W[perm], b[perm]
        out.append((W, b))
    return out


def fingerprint(net, decimals=6):
    h = hashlib.sha256()
    for W, b in canonical(net):
        for arr in (W, b):
            a = np.round(arr, decimals) + 0.0
            h.update(str(a.shape).encode())
            h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()[:16]


def quant4(net, per_channel=False):
    # 16 levels, min-max, weights only; biases kept.
    out = []
    for W, b in net:
        if per_channel:
            lo, hi = W.min(1, keepdims=True), W.max(1, keepdims=True)
        else:
            lo, hi = W.min(), W.max()
        s = (hi - lo) / 15.0
        s = np.where(s == 0, 1.0, s)
        out.append((np.round((W - lo) / s) * s + lo, b.copy()))
    return out


def register(net, probe_X, act=relu):
    # Canonicalise, then refuse unless the canonical form reproduces the
    # outputs on probe inputs (catches tanh, unfolded BN, etc.).
    c = canonical(net)
    ref = forward(net, probe_X, act)
    got = forward(c, probe_X, act)
    err = np.abs(got - ref).max() / max(np.abs(ref).max(), 1e-12)
    if err > 1e-9:
        raise ValueError(f"canonical form changes outputs (rel err {err:.2e}); refusing")
    return c
