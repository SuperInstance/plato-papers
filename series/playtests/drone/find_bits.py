import sys
from codec import *
def K_of(s): return len(lattice_ball(s)[0])
# smallest lattice spacing s whose code fits in b bits (60*K(s) <= 2^b); K decreases as s grows
for b in [16,18,20,22,24]:
    lo,hi=0.003,0.5
    for _ in range(18):
        mid=math.sqrt(lo*hi)
        if 60*K_of(mid)<=2**b: hi=mid
        else: lo=mid
    s=hi; K=K_of(s)
    print(b, "s=%.6f K=%d need_bits=%.3f bound_turn_deg=%.4f"%(s,K,math.log2(60*K),np.degrees(math.sqrt(5)*s)), flush=True)
