import sys, numpy as np
import vdr_write as W, vdr_read as R

S_TRUE = 12.0
N = 200

def calibrated(d, window=60):
    # steady, engine-off window: true acceleration is zero, so the mean reading is the offset
    b = d["acc"][:window].mean(axis=0)
    d2 = dict(d); d2["acc"] = d["acc"] - b
    return d2, b

def run(T, b_off, seeds=range(N)):
    rows = []
    for s in seeds:
        buf, tr = W.simulate(s, T, b_off=b_off)
        d = R.decode(buf)
        d2, b = calibrated(d)
        f = R.fit(d2, use_offset=False)
        r60 = np.linalg.norm(tr["r_true"][60])
        dist = R.distance_metres(d2, f, 60, use_offset=False)
        rows.append(dict(S=f["S"], sig=f["sigS"], eS=(f["S"] - S_TRUE) / S_TRUE,
                         e60=(dist["fitted"] - r60) / r60, b=b, bt=np.array(b_off)))
    return rows

for T in [5, 10, 20, 30, 40, 60]:
    rows = run(T, (0.02, -0.015))
    eS = np.array([r["eS"] for r in rows]); sig = np.array([r["sig"] for r in rows])
    e60 = np.array([r["e60"] for r in rows]); S = np.array([r["S"] for r in rows])
    bh = np.array([r["b"] for r in rows]); bt = rows[0]["bt"]
    ok5 = np.mean(np.abs(eS) < 0.05); ok10 = np.mean(np.abs(eS) < 0.10)
    print(f"push {T:2d} s | S median {np.median(S):6.2f} | |err| median {100*np.median(np.abs(eS)):5.2f}% "
          f"p90 {100*np.percentile(np.abs(eS),90):6.2f}% | 1sig median {100*np.median(sig/S_TRUE):5.2f}% "
          f"| dist@60 |err| median {100*np.median(np.abs(e60)):5.2f}% | 2sig cover {np.mean(np.abs(eS*S_TRUE)<2*sig):.2f} "
          f"| within 5%: {ok5:.2f}, within 10%: {ok10:.2f} | offset est mean {bh.mean(axis=0).round(4)} sd {bh.std(axis=0).round(4)}")

# control with no offset at all, same calibration step (should be harmless)
rows = run(60, (0.0, 0.0), seeds=range(N))
eS = np.array([r["eS"] for r in rows])
print(f"control b=0, push 60 s, calibrated: |err| median {100*np.median(np.abs(eS)):.2f}%")
