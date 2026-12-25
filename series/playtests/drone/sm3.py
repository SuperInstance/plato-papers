import sys
from codec2 import *
from test_all import tests, corners, walls
rng=np.random.default_rng(11)
def worst_sm3(b):
    c=SmallestThree(b)
    R,edge,near=tests(1000000)
    def err(Q): return turn_deg(Q, c.decode(c.encode(Q)))
    e=np.concatenate([err(R),err(edge),err(near)])
    W=max(e.max(),0)
    # hill-climb from the 200 worst points
    P=np.concatenate([R,edge,near])[np.argsort(-e)[:200]]
    for it in range(60):
        cand=P+0.002*rng.normal(size=P.shape); cand/=np.linalg.norm(cand,axis=1,keepdims=True)
        ec=err(cand); better=ec>err(P); P[better]=cand[better]
    W=max(W,err(P).max())
    return W, c.bits
for b in [int(x) for x in sys.argv[1:]]:
    W,bits=worst_sm3(b); print("SMALLEST3 b=%d bits=%d worst_turn_deg=%.4f"%(b,bits,W),flush=True)
