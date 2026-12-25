import sys, subprocess, numpy as np
import vdr_write as W, vdr_read as R

S_TRUE = 12.0
N_SEEDS = 200

def one(seed, T, b_off, use_offset):
    buf, tr = W.simulate(seed, T, b_off=b_off)
    d = R.decode(buf)                      # bytes only from here on
    f = R.fit(d, use_offset=use_offset)
    if f is None:
        return None
    dist = R.distance_metres(d, f, 60, use_offset=use_offset)
    r60 = np.linalg.norm(tr["r_true"][60])
    return dict(S=f["S"], sig=f["sigS"], eS=(f["S"] - S_TRUE) / S_TRUE,
                e_d60=(dist["fitted"] - r60) / r60, e_raw60=(dist["raw"] - r60) / r60)

def summarize(T, b_off, use_offset):
    res = [one(s, T, b_off, use_offset) for s in range(N_SEEDS)]
    if res[0] is None:
        return "scale not determined (rank deficient)"
    eS = np.array([r["eS"] for r in res]); sig = np.array([r["sig"] for r in res])
    S = np.array([r["S"] for r in res])
    e60 = np.array([r["e_d60"] for r in res])
    cover = np.mean(np.abs(eS * S_TRUE) < 2 * sig)
    return (f"S median {np.median(S):7.2f} m | |err| median {100*np.median(np.abs(eS)):6.2f}% "
            f"p90 {100*np.percentile(np.abs(eS),90):6.2f}% | 1sig median {np.median(sig):.3f} m "
            f"| dist@60 median |err| {100*np.median(np.abs(e60)):6.2f}% | 2sig coverage {cover:.2f}")

print("Own accel offset b = (0.02, -0.015) m/s^2, sigma_acc 0.01, bearing 0.1 deg, size 2 %")
for T in [0, 5, 10, 20, 30, 40, 60]:
    print(f"push {T:3d} s | with offset term : {summarize(T, (0.02, -0.015), True)}")
    print(f"push {T:3d} s | naive (no term)  : {summarize(T, (0.02, -0.015), False)}")
print("Control: no accelerometer offset, naive model")
for T in [20, 60]:
    print(f"push {T:3d} s | b=0, naive        : {summarize(T, (0.0, 0.0), False)}")

# before-push check: fit only seconds 0..59 with offset term
buf, tr = W.simulate(1, 60, b_off=(0.02, -0.015))
d = R.decode(buf)
print("before push only (0..59 s), offset term:", "rank deficient" if R.fit(d, True, np.arange(60)) is None else "fit")
print("before push only (0..59 s), naive:", "rank deficient" if R.fit(d, False, np.arange(60)) is None else "fit")
print("measured lengths at 30, 59, 60 s (seed 1):", d["D"][30].round(2), d["D"][59].round(2), d["D"][60].round(2))
print("true lengths at 30, 59, 60 s:", (np.linalg.norm(tr["r_true"][[30, 59, 60]], axis=1) / S_TRUE).round(2))
open("seed1_T60.bbx", "wb").write(buf)
out = subprocess.run([sys.executable, "-I", "vdr_read.py", "seed1_T60.bbx"],
                     capture_output=True, text=True)
print(out.stdout, out.stderr)
print("log bytes:", len(buf), "for 121 records")
