import sys
from codec import *
# precomputed map: G[i] = sign * REPS[rep]
GI_REP=np.zeros(120,int); GI_SIGN=np.zeros(120)
for i,g in enumerate(G):
    for r,rg in enumerate(REPS):
        if np.allclose(g,rg): GI_REP[i]=r; GI_SIGN[i]=1
        elif np.allclose(g,-rg): GI_REP[i]=r; GI_SIGN[i]=-1
class RoomCode2(RoomCode):
    def encode(self,q):
        q=np.asarray(q,float); q=q/np.linalg.norm(q,axis=-1,keepdims=True)
        out=np.empty(len(q),np.int64)
        for a in range(0,len(q),200000):
            qq=q[a:a+200000]
            gi=np.argmax(np.abs(qq@G.T),1)
            sgn=np.sign(np.sum(qq*G[gi],-1))          # q ~ -q: flip so q is in room of +G[gi]
            qq=qq*sgn[:,None]
            rep=GI_REP[gi]; g=REPS[rep]*GI_SIGN[gi][:,None]   # g = +-REPS[rep], flip q with it
            fl=GI_SIGN[gi]
            qq=qq*fl[:,None]
            g=REPS[rep]
            v=log1(qmul(qconj(g),qq))
            L=nearest_bcc(v/self.s)
            Lk=(L[:,0]+self.M)*(2*self.M+1)**2+(L[:,1]+self.M)*(2*self.M+1)+(L[:,2]+self.M)
            pos=np.searchsorted(self.key,Lk)
            assert np.all(self.key[np.minimum(pos,self.K-1)]==Lk), "outside ball"
            out[a:a+200000]=rep*self.K+pos
        return out
# smallest three, b bits per stored component, 2 bits index: total 2+3b
class SmallestThree:
    def __init__(self,b): self.b=b; self.bits=2+3*b; self.L=2**b-1
    def encode(self,q):
        q=np.asarray(q,float); q=q/np.linalg.norm(q,axis=-1,keepdims=True)
        m=np.argmax(np.abs(q),1); sg=np.sign(q[np.arange(len(q)),m]); q=q*sg[:,None]
        idx=np.array([[j for j in range(4) if j!=mm] for mm in m])
        a=q[np.arange(len(q))[:,None],idx]
        n=np.clip(np.round((a+1/np.sqrt(2))/np.sqrt(2)*self.L),0,self.L).astype(np.int64)
        return (m.astype(np.int64)<<(3*self.b))|(n[:,0]<<(2*self.b))|(n[:,1]<<self.b)|n[:,2]
    def decode(self,I):
        I=np.asarray(I,np.int64); m=I>>(3*self.b); n=np.stack([(I>>(2*self.b))&self.L,(I>>self.b)&self.L,I&self.L],1)
        a=n/self.L*np.sqrt(2)-1/np.sqrt(2)
        d=np.sqrt(np.maximum(0,1-np.sum(a*a,1)))
        out=np.zeros((len(I),4))
        for r in range(len(I)):
            idx=[j for j in range(4) if j!=m[r]]
            out[r,idx]=a[r]; out[r,m[r]]=d[r]
        return out
