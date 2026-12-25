"""Reader for BBX1. Uses only the bytes of the log and the format spec in vdr_write.py.

decode(buf) -> dict with per-second bearing (rad), distance in lengths D, own acceleration.
fit(d, use_offset, idx) -> scale S (m), its 1-sigma, and the fitted relative state, or None if
the data cannot fix the scale (rank deficient).

Model (paper 5, Theorem 3, with a constant accelerometer offset b in boat axes):
  y_k = r_k / S = c0 + k*c1 - beta*A_k + 0.5*g*k^2,   beta = 1/S,  g = beta*b
  A_k = double integral of the logged acceleration (with zero start), so A_k = a_k + 0.5*b*k^2.
  Without the offset term, g is set to zero (the naive reader).
Each sample is weighted by 1/D_k, because bearing and size noise scale with distance in lengths.
"""
import struct, zlib, sys, json
import numpy as np


def decode(buf):
    if buf[:4] != b"BBX1":
        raise ValueError("bad magic")
    hdr = buf[:24]
    if zlib.crc32(hdr) != struct.unpack("<I", buf[24:28])[0]:
        raise ValueError("header CRC")
    ver, rec_len, period_ms, n, acc_lsb, bear_lsb = struct.unpack("<HHIIff", hdr[4:24])
    recs = buf[28:28 + n * rec_len]
    foot = buf[28 + n * rec_len:28 + n * rec_len + 4]
    if zlib.crc32(recs) != struct.unpack("<I", foot)[0]:
        raise ValueError("record CRC")
    bear = np.zeros(n); D = np.zeros(n); acc = np.zeros((n, 2))
    for k in range(n):
        bc, ld, ax, ay, flags, seq = struct.unpack_from("<HhhhBB", recs, k * rec_len)
        bear[k] = np.radians(bc * bear_lsb)
        D[k] = 2.0 ** (ld / 1024.0)
        acc[k] = (ax * acc_lsb, ay * acc_lsb)
    return dict(n=n, period_s=period_ms / 1000.0, bear=bear, D=D, acc=acc)


def double_integrate(acc, dt=1.0):
    v = np.cumsum(acc, axis=0) * dt                 # velocity deviation at k, zero at start
    a = np.zeros_like(acc)
    for k in range(1, len(acc)):
        a[k] = a[k - 1] + (v[k - 1] + v[k]) / 2 * dt
    return a


def fit(d, use_offset=True, idx=None):
    n = d["n"]
    if idx is None:
        idx = np.arange(n)
    y = np.stack([d["D"] * np.cos(d["bear"]), d["D"] * np.sin(d["bear"])], axis=1)
    A = double_integrate(d["acc"])
    k = np.arange(n, dtype=float)
    rows, rhs = [], []
    for i in idx:
        for j in (0, 1):
            # unknowns p = [c0x, c0y, c1x, c1y, beta, gx, gy]
            row = np.zeros(7)
            row[j] = 1.0
            row[2 + j] = k[i]
            row[4] = -A[i, j]
            if use_offset:
                row[5 + j] = 0.5 * k[i] ** 2
            wgt = 1.0 / d["D"][i]
            rows.append(row * wgt); rhs.append(y[i, j] * wgt)
    X = np.array(rows); z = np.array(rhs)
    if not use_offset:
        X = X[:, [0, 1, 2, 3, 4]]
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    p, *_ = np.linalg.lstsq(X, z, rcond=None)
    res = z - X @ p
    dof = len(z) - X.shape[1]
    s2 = float(res @ res) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    beta = p[4]
    S = 1.0 / beta
    sigS = np.sqrt(cov[4, 4]) / beta ** 2
    return dict(S=S, sigS=sigS, beta=beta, c0=p[0:2], c1=p[2:4], g=p[5:7] if use_offset else None,
                cond_beta=float(np.sqrt(cov[4, 4])), resid_rms=float(np.sqrt(s2)), dof=dof)


def distance_metres(d, f, kk, use_offset=True):
    """Distance in metres at second kk: from the measured size (S * D) and from the fitted geometry."""
    A = double_integrate(d["acc"])
    yk = f["c0"] + kk * f["c1"] - f["beta"] * A[kk]
    if use_offset:
        yk = yk + 0.5 * f["g"] * kk ** 2
    return dict(raw=f["S"] * d["D"][kk], fitted=f["S"] * float(np.linalg.norm(yk)))


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, "rb") as fh:
        d = decode(fh.read())
    out = {"n": d["n"], "D_at_30s": float(d["D"][30]), "D_at_59s": float(d["D"][59]),
           "D_at_60s": float(d["D"][60]), "D_at_120s": float(d["D"][120])}
    f_pre = fit(d, use_offset=True, idx=np.arange(0, 60))
    out["scale_before_push_fit"] = "not determined (rank deficient)" if f_pre is None else "fit returned"
    f = fit(d, use_offset=True)
    out["scale_after_push_S_m"] = f["S"]; out["scale_1sigma_m"] = f["sigS"]
    out["accel_offset_est_m_s2"] = (f["g"] / f["beta"]).tolist()
    out["distance_60s_m"] = distance_metres(d, f, 60)
    print(json.dumps(out, indent=1))
