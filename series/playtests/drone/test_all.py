import sys
from codec2 import *
rng=np.random.default_rng(7)
corners=np.load('corners.npy'); walls=np.load('walls.npy')
def tests(n):
    R=rand_q(n,rng)
    edge=np.concatenate([corners, walls])
    eps=1e-7
    # walls/corners: exact, and nudged across every wall/corner by +-eps (both sides of each wall)
    near=edge+eps*rng.normal(size=edge.shape); near/=np.linalg.norm(near,axis=1,keepdims=True)
    return R, edge, near
if __name__=="__main__":
    b_sel=int(sys.argv[1])
    s=float(sys.argv[2])
    rc=RoomCode2(s); print("rooms: s=%.6f K=%d total=%d bits=%d bound_deg=%.4f"%(s,rc.K,rc.total,rc.bits,np.degrees(math.sqrt(5)*s)),flush=True)
    worst=0; maxidx=-1; n_tot=0; worst_wc=0; maxidx_wc=-1
    for chunk in range(10):
        R,edge,near=tests(100000)
        for name,Q in [("rand",R)]:
            I=rc.encode(Q); D=rc.decode(I)
            worst=max(worst,turn_deg(Q,D).max()); maxidx=max(maxidx,I.max()); n_tot+=len(Q)
        if chunk==0:
            for Q in [edge,near]:
                I=rc.encode(Q); D=rc.decode(I)
                worst_wc=max(worst_wc,turn_deg(Q,D).max()); maxidx_wc=max(maxidx_wc,I.max())
    print("ROOMS random n=%d worst_turn_deg=%.4f max_int=%d < 2^%d: %s"%(n_tot,worst,maxidx,rc.bits,maxidx<2**rc.bits))
    print("ROOMS walls/corners worst_turn_deg=%.4f max_int=%d"%(worst_wc,maxidx_wc),flush=True)
