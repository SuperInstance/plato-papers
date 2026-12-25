import numpy as np, itertools, math
phi = (1+5**0.5)/2
# binary icosahedral group: 120 unit quaternions (w,x,y,z)
G = []
for s in itertools.product([1,-1], repeat=4):
    G.append([x*0.5 for x in s]) if False else None
for i in range(4):
    for sg in [1,-1]:
        v=[0,0,0,0]; v[i]=sg; G.append(v)
for s in itertools.product([0.5,-0.5], repeat=4): G.append(list(s))
base=[0,1,phi,1/phi]
evenperms=[p for p in itertools.permutations(range(4)) if sum(1 for a in range(4) for b in range(a+1,4) if p[a]>p[b])%2==0]
for p in evenperms:
    for sg in itertools.product([1,-1], repeat=3):
        vals=[0.0]*4; k=0
        for pos in range(4):
            idx=p[pos]
            if base[idx]==0: continue
            vals[pos]=base[idx]*(sg[k] if k<3 else 1); k+=1
        G.append([x/2 for x in vals])
G=np.array(G); G=G[np.unique(np.round(G,9),axis=0,return_index=True)[1]]
assert len(G)==120, len(G)
assert np.allclose(np.linalg.norm(G,axis=1),1)
# representatives of the 60 rotations: first nonzero component positive
def canon_rep(g):
    for c in g:
        if abs(c)>1e-9: return g if c>0 else -g
REPS=np.array([g for g in G if canon_rep(g) is not None and np.allclose(canon_rep(g),g)])
assert len(REPS)==60
def qmul(a,b):
    w1,x1,y1,z1=np.moveaxis(a,-1,0); w2,x2,y2,z2=np.moveaxis(b,-1,0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2,
                     w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2],-1)
def qconj(a): return a*np.array([1,-1,-1,-1])
def log1(q):  # q = (w,v) with w>0 near 1 -> v in R^3 with exp(v)=q
    w=q[...,0]; u=q[...,1:]; n=np.linalg.norm(u,axis=-1)
    th=np.arctan2(n,w)
    f=np.where(n>1e-15, th/np.maximum(n,1e-300), 1.0)
    return u*f[...,None]
def exp3(v):
    n=np.linalg.norm(v,axis=-1)
    f=np.where(n>1e-15, np.sin(n)/np.maximum(n,1e-300), 1.0)
    return np.concatenate([np.cos(n)[...,None], v*f[...,None]],-1)
def turn_deg(a,b):
    d=np.abs(np.sum(a*b,-1)); return np.degrees(2*np.arccos(np.clip(d,0,1)))
def rand_q(n,rng):
    q=rng.normal(size=(n,4)); return q/np.linalg.norm(q,axis=1,keepdims=True)
