import sys
from rooms import *
RMAX = 0.38813951575558425          # max |v| over a room (corner of dodecahedron)
def lattice_ball(s):
    """all x in Z^3, all-even or all-odd, with |s*x| <= RMAX+sqrt5/2*s, sorted keys (slice-wise, low memory)"""
    Rb=RMAX+math.sqrt(5)/2*s
    M=int(math.floor(Rb/s))+1
    r=np.arange(-M,M+1); R2=(Rb/s)**2
    Y,Z=np.meshgrid(r,r,indexing='ij'); Y=Y.ravel(); Z=Z.ravel()
    parts=[]
    for X in r:
        par=((X%2)==(Y%2))&((Y%2)==(Z%2))&(X*X+Y*Y+Z*Z<=R2)
        parts.append(np.stack([np.full(par.sum(),X),Y[par],Z[par]],1))
    P=np.concatenate(parts)
    key=(P[:,0]+M)*(2*M+1)**2+(P[:,1]+M)*(2*M+1)+(P[:,2]+M)
    o=np.argsort(key); return P[o], key[o], M
def nearest_bcc(u):
    """nearest point of BCC lattice {x: all even or all odd} to u (units of s), returns int array"""
    e=2*np.round(u/2); o=2*np.floor(u/2)+1
    de=np.sum((u-e)**2,-1); do=np.sum((u-o)**2,-1)
    return np.where((de<=do)[...,None], e, o).astype(np.int64)
class RoomCode:
    def __init__(self, s):
        self.s=s; self.P,self.key,self.M=lattice_ball(s); self.K=len(self.P)
        self.total=60*self.K; self.bits=math.ceil(math.log2(self.total))
    def encode(self,q):
        q=np.asarray(q,float); q=q/np.linalg.norm(q,axis=-1,keepdims=True)
        d=np.abs(q@G.T); gi=np.argmax(d,1)        # nearest room element (either sign)
        sign=np.sign(q@G[gi].T).diagonal() if False else np.sign(np.sum(q*G[gi],-1))
        q=q*sign[:,None]                             # now q is in the room of G[gi] with its sign
        g=G[gi]
        # representative index among 60
        rep_idx=np.array([np.where(np.all(np.abs(REPS-gg)<1e-9,axis=1))[0][0] if np.any(np.all(np.abs(REPS-gg)<1e-9,axis=1)) else -1 for gg in g])
        neg=rep_idx<0
        g=np.where(neg[:,None],-g,g); q=np.where(neg[:,None],-q,q)
        rep_idx=np.array([np.where(np.all(np.abs(REPS-gg)<1e-9,axis=1))[0][0] for gg in g])
        v=log1(qmul(qconj(g),q))
        L=nearest_bcc(v/self.s)                      # integer lattice coordinates
        Lk=(L[:,0]+self.M)*(2*self.M+1)**2+(L[:,1]+self.M)*(2*self.M+1)+(L[:,2]+self.M)
        pos=np.searchsorted(self.key,Lk)
        assert np.all(self.key[np.minimum(pos,self.K-1)]==Lk), "lattice point outside ball"
        return rep_idx*self.K+pos
    def decode(self,n):
        n=np.asarray(n,np.int64); r=n//self.K; k=n%self.K
        g=REPS[r]; v=self.P[k]*self.s
        return qmul(g,exp3(v))
def turn_err(a,b): return turn_deg(a,b)
