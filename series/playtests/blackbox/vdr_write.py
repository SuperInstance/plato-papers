"""Simulator and writer for the BBX1 log (my own build from papers 5 and 6).

Format BBX1, little-endian, 1 record per second, record k is the sample for clock time t = k s.
Header (24 bytes): magic 'BBX1' | u16 version=1 | u16 record_len=10 | u32 period_ms=1000 |
                   u32 n | f32 acc_lsb (m/s^2 per count) | f32 bearing_lsb (deg per count)
Header CRC32 (4 bytes, over the 24 header bytes)
Records (10 bytes each): u16 bearing_code | i16 logD_code (D = 2**(code/1024), D = distance in lengths of
                         the other vessel) | i16 ax | i16 ay (own accelerometer, boat axes) |
                         u8 flags (bit0 camera valid) | u8 seq (k mod 256)
Footer: CRC32 of all record bytes (4 bytes).

Simulation only. Not used by the reader. Returns bytes and a truth dict for evaluation.
"""
import struct, zlib
import numpy as np

ACC_LSB = float(np.float32(1e-4))
BEAR_LSB = float(np.float32(360.0 / 65536.0))
MAGIC = b"BBX1"


def simulate(seed, T_push, sig_bear_deg=0.1, sig_size=0.02, sig_acc=0.01,
             b_off=(0.02, -0.015), S=12.0, N=121, push_start=60,
             alpha=0.05, c=(0.8, 0.6), r0=(1200.0, 900.0), w=(-6.0, -4.0)):
    rng = np.random.default_rng(seed)
    r0 = np.array(r0); w = np.array(w)
    c = np.array(c) / np.linalg.norm(c)
    # true own acceleration, averaged over each second (k-1, k]
    acc_true = np.zeros((N, 2))
    for k in range(1, N):
        lo = max(k - 1, push_start); hi = min(k, push_start + T_push)
        acc_true[k] = alpha * c * max(0.0, hi - lo)
    v = np.cumsum(acc_true, axis=0)                 # velocity deviation at k
    a = np.zeros((N, 2))
    for k in range(1, N):
        a[k] = a[k - 1] + (v[k - 1] + v[k]) / 2     # position deviation a(k)
    t = np.arange(N, dtype=float)
    r_true = r0 + t[:, None] * w - a                # other minus own, metres
    D_true = np.linalg.norm(r_true, axis=1) / S     # distance in lengths
    bear_true = np.arctan2(r_true[:, 1], r_true[:, 0])

    bear_m = bear_true + np.radians(sig_bear_deg) * rng.standard_normal(N)
    D_m = D_true / (1.0 + sig_size * rng.standard_normal(N))  # size = S/r, 2 % noise
    acc_m = acc_true + np.array(b_off) + sig_acc * rng.standard_normal((N, 2))

    buf = bytearray()
    hdr = MAGIC + struct.pack("<HHIIff", 1, 10, 1000, N, ACC_LSB, BEAR_LSB)
    buf += hdr + struct.pack("<I", zlib.crc32(hdr))
    recs = bytearray()
    for k in range(N):
        bc = int(round(np.degrees(bear_m[k]) % 360.0 / BEAR_LSB)) % 65536
        ld = int(np.clip(round(1024 * np.log2(D_m[k])), -32768, 32767))
        ax = int(np.clip(round(acc_m[k, 0] / ACC_LSB), -32768, 32767))
        ay = int(np.clip(round(acc_m[k, 1] / ACC_LSB), -32768, 32767))
        recs += struct.pack("<HhhhBB", bc, ld, ax, ay, 1, k % 256)
    buf += recs + struct.pack("<I", zlib.crc32(bytes(recs)))
    truth = dict(S=S, r_true=r_true, D_true=D_true, a_true=a, T_push=T_push,
                 push_start=push_start, b_off=b_off)
    return bytes(buf), truth
