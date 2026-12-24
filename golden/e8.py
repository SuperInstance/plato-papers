# The golden ring's other lattice: the 120 icosians build E8, the best 8-D packing. Does it help weights?
import numpy as np, torch
rng=np.random.default_rng(1);P=(1+5**.5)/2;G=np.load("G.npy")
# icosian -> 8 integers: each coordinate is (a+b*phi)/2; norm (x,y) -> rational part of 2*conj
def ab(v): # 2v = a+b phi
    for b in range(-3,4):
        a=2*v-b*P
        if abs(a-round(a))<1e-9: return round(a),b
E=[]
for s in(1,):
    for g in G: E.append([c for x in g for c in ab(x)])
E=np.array(E,float);E=np.r_[E,np.array([[c for x in g*P for c in ab(x)] for g in G],float)]
# trace form <x,y> = sum over coords of Tr( x y (something) ) with minimal norm equal for units and phi-units
def gram(c): # c=(p,q): bilinear T((p+q phi) x y)
    M=np.zeros((8,8))
    T=lambda a,b:2*a+b # trace of a+b phi
    for i in range(4):
        for u in range(2):
            for v in range(2):
                a,b=[(1,0),(0,1)][u],[(1,0),(0,1)][v]
                m=(a[0]*b[0]+a[1]*b[1],a[0]*b[1]+a[1]*b[0]+a[1]*b[1]);m=(m[0]*c[0]+m[1]*c[1],m[0]*c[1]+m[1]*c[0]+m[1]*c[1]);M[2*i+u,2*i+v]=T(*m)/4
    return M
for c in((3,-1),(2,-1)):
    M=gram(c);n=np.einsum('ij,jk,ik->i',E,M,E);print("weight",c,"norms of the 120 units and their phi multiples:",sorted(set(np.round(n,6))),"positive definite",np.linalg.eigvalsh(M).min()>0)
M=gram((3,-1));IP=E@M@E.T;IP=IP*2/IP[0,0];print("240 vectors, inner products",sorted(set(np.round(IP.ravel(),6))),"-> the 240 roots of E8:",len(E)==240 and [int((np.round(IP[0],6)==v).sum()) for v in(2,1,0,-1,-2)])
def e8(x): # nearest E8 point (D8 union D8+1/2)
    def d8(y):
        r=np.rint(y);odd=(r.sum(1)%2!=0);d=y-r;j=np.abs(d).argmax(1);i=np.arange(len(y));s=np.where(d[i,j]>=0,1,-1);r[i[odd],j[odd]]+=s[odd];return r
    a=d8(x);b=d8(x-.5)+.5;da=((x-a)**2).sum(1);db=((x-b)**2).sum(1);return np.where((da<=db)[:,None],a,b)
u=rng.uniform(-8,8,(2000000,8));print("E8 mean squared error per axis at unit cell volume %.5f (known 0.07168); integers 0.08333; gain %.3f dB"%(((u-e8(u))**2).mean(),10*np.log10((1/12)/((u-e8(u))**2).mean())))
# fixed-size codebooks on Gaussian weights, 2 and 3 bits a weight
def scalar(x,b,it=60):
    c=np.quantile(x,(np.arange(2**b)+.5)/2**b)
    for _ in range(it):
        k=np.abs(x[:,None]-c).argmin(1);c=np.array([x[k==j].mean() if (k==j).any() else c[j] for j in range(2**b)])
    return c
g=rng.normal(size=(200000,8))
for b in(2,3):
    c=scalar(g[:,:1].ravel()[:100000],b);q=c[np.abs(g.ravel()[:,None]-c).argmin(1)];ms=((g.ravel()-q)**2).mean()
    print(f"{b} bits: best scalar mse {ms:.4f} ({-10*np.log10(ms):.2f} dB); theory limit {2.**(-2*b):.4f} ({6.02*b:.2f} dB)")
# 2-bit E8 codebook: shells of E8+shift, nearest by lattice search then clip by scaling down
def shells(shift,R):
    import itertools
    pts=[]
    rng_=np.arange(-4,5)
    for h in(0,.5):
        ax=rng_+h;ax=ax[np.abs(ax)<=4]
        lev=[(np.zeros((1,0)),np.zeros(1))]
        cur=np.zeros((1,0));n=np.zeros(1)
        for d in range(8):
            c2=np.repeat(cur,len(ax),0);v=np.tile(ax,len(cur));nn=np.repeat(n,len(ax))+(v-shift[d])**2;k=nn<=R;cur=np.c_[c2[k],v[k]];n=nn[k]
        s=cur.sum(1);ok=np.abs(s/2-np.rint(s/2))<1e-9;pts.append(cur[ok]-shift)
    return np.concatenate(pts)
R=11.7
for shift,name in((np.full(8,.25),"quarter"),(np.r_[1.,np.zeros(7)],"deep hole"),(np.zeros(8),"none")):
    C=shells(shift,R);n=(C**2).sum(1);o=np.argsort(n,kind="stable");C=C[o][:65536]
    if len(C)<65536: print(name,len(C),"too few");continue
    from scipy.spatial import cKDTree
    t=cKDTree(C);best=(9,)
    for a in np.arange(.70,1.2,.03):
        d,_=t.query(g[:40000]/a,workers=2);best=min(best,(float((d**2).mean()*a*a/8),round(a,2)))
    print(f"2 bits: E8 ball codebook, shift {name}: mse {best[0]:.4f} ({-10*np.log10(best[0]):.2f} dB) at scale {best[1]}");np.save(f"e8_{name.replace(' ','_')}.npy",C);SC=best[1] if name=="deep hole" else globals().get("SC")

# ---- a real network: 2 bits a weight, no retraining ----
from sklearn.datasets import load_digits
r0=np.random.default_rng(0);X,y=load_digits(return_X_y=True);X=X/16;pm=r0.permutation(len(X));X,y=X[pm],y[pm]
Xt,yt,Xv,yv=X[:1300],y[:1300],X[1300:],y[1300:]
sd={k:v.numpy().astype(float) for k,v in torch.load("mlp.pt").items()}
def run(W):
    h=np.maximum(0,Xv@W[0].T+sd["0.bias"]);h=np.maximum(0,h@W[1].T+sd["2.bias"]);return ((h@W[2].T+sd["4.bias"]).argmax(1)==yv).mean()
Ws=[sd["0.weight"],sd["2.weight"],sd["4.weight"]];print("full precision",round(run(Ws),4))
from scipy.linalg import hadamard
def had(n,rg): H=hadamard(n)/n**.5;return H*rg.choice([-1,1],n)
C=np.load("e8_deep_hole.npy");Cq=np.load("e8_quarter.npy");
def q_s(w,b,rot,rg):
    L=had(w.shape[0],rg) if rot and w.shape[0]&(w.shape[0]-1)==0 else np.eye(w.shape[0]);Rr=had(w.shape[1],rg) if rot else np.eye(w.shape[1])
    z=L@w@Rr.T;sg=z.std();c=c2;v=z/sg;v=c[np.abs(v[...,None]-c).argmin(-1)]*sg;return L.T@v@Rr
def q_e(w,rg,Cb,a):
    L=had(w.shape[0],rg) if w.shape[0]&(w.shape[0]-1)==0 else np.eye(w.shape[0]);Rr=had(w.shape[1],rg);z=L@w@Rr.T;sg=z.std();v=(z/sg).reshape(-1,8)/a
    _,i=cKDTree(Cb).query(v);return L.T@((Cb[i]*a).reshape(z.shape)*sg)@Rr
c2=scalar(rng.normal(size=100000),2);u4=np.linspace(-1,1,4)
def absmax(w): d=np.abs(w).max();return (np.rint((w/d+1)/2*3)/3*2-1)*d
print("absmax 2 bit:",round(run([absmax(w) for w in Ws]),4))
for nm,f in(("Lloyd, no rotation",lambda w,r:q_s(w,2,0,r)),("Lloyd + Hadamard",lambda w,r:q_s(w,2,1,r)),("E8 ball + Hadamard",lambda w,r:q_e(w,r,C,SC))):
    a=[];e=[]
    for t in range(12):
        rg=np.random.default_rng(100+t);Q=[f(w,rg) for w in Ws];a.append(run(Q));e.append(np.mean([((q-w)**2).sum()/(w**2).sum() for q,w in zip(Q,Ws)]))
    print(f"{nm:22s} accuracy {np.mean(a):.4f} +- {np.std(a):.4f}  relative error {np.mean(e):.4f}")
