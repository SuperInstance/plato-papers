import numpy as np, itertools, math, random
from fractions import Fraction as F
P=(1+5**.5)/2;ico=np.load("ico.npy");dod=np.load("dod.npy")
def spread(tri,n=64):
    # flat triangle, cells cut straight, areas seen from the centre
    A,B,C=[np.array(t,float) for t in tri];N=np.cross(B-A,C-A);d=abs(A@N)/np.linalg.norm(N);r=[]
    for i in range(n+1):
        for j in range(n+1-i):
            p=A+(B-A)*i/n+(C-A)*j/n;r.append(d/np.linalg.norm(p)**3)
    return max(r)/min(r)
nb=lambda v,S:S[np.argsort(-(S@v))]
v=ico[0];near=nb(v,dod)[:5];a=near[0];b=near[1:][np.argmax(near[1:]@a)]
i3=nb(v,ico);x=i3[1];y=[t for t in i3[2:6] if abs(t@x-i3[1]@v)<1e-9][0]
print("cell area, largest over smallest: icosahedron 20 faces %.3f (H3 reports 1.99)"%spread((v,x,y)))
best=min((spread((l*v,a,b)),l) for l in np.arange(.8,1.25,.005));print("  dodecahedron with pyramids, 60 faces: peaks on the sphere %.3f, best height %.3f at %.3f"%(spread((v,a,b)),*best))
m=(a+b)/2;print("  cut once more down the middle, 120 Mobius triangles: %.3f"%min(spread((l*v,k*a,m)) for l in np.arange(.9,1.1,.01) for k in np.arange(.9,1.1,.01)))
print("  flat dodecahedron (no pyramids) %.3f; cube (S2-like, straight cuts) %.3f"%((lambda c:(1/np.linalg.norm(c))**3)(nb(v,dod)[:5].mean(0)),3**1.5))
# Eisenstein: triangulations by T = |a+bw|^2, V=10T+2
print("  12, 32, 92, 272 ... = 10 T + 2 with T = 1, 3, 9, 27: each step multiplies by sqrt(-3) in the Eisenstein ring")
# ---- what exact composition costs ----
def qm(a,b):return(a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3],a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1],a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0])
random.seed(1);q=(1,0,0,0);out=[]
gens=[(1,2,0,0),(1,0,2,0),(1,0,0,2)]
for n in range(1,1001):
    q=qm(q,random.choice(gens));g=math.gcd(*q);q=tuple(c//g for c in q)
    if n in(10,100,1000):out.append((n,sum(c*c for c in q).bit_length()))
print("exact rational turns composed: (turns, bits in the denominator)",out)
# ---- the icosahedral tree: 60 turns and one special half turn, exact in Z[phi] ----
def zm(x,y):return(x[0]*y[0]+x[1]*y[1],x[0]*y[1]+x[1]*y[0]+x[1]*y[1])
def zadd(*t):return(sum(x[0] for x in t),sum(x[1] for x in t))
neg=lambda x:(-x[0],-x[1])
def Q(a,b):
    m=zm;return(zadd(m(a[0],b[0]),neg(m(a[1],b[1])),neg(m(a[2],b[2])),neg(m(a[3],b[3]))),zadd(m(a[0],b[1]),m(a[1],b[0]),m(a[2],b[3]),neg(m(a[3],b[2]))),zadd(m(a[0],b[2]),neg(m(a[1],b[3])),m(a[2],b[0]),m(a[3],b[1])),zadd(m(a[0],b[3]),m(a[1],b[2]),neg(m(a[2],b[1])),m(a[3],b[0])))
G=np.load("G.npy")
def z2(v):
    for b in range(-3,4):
        a=2*v-b*P
        if abs(a-round(a))<1e-9:return(round(a),b)
U=[tuple(z2(c) for c in g) for g in G];H=[]
for u in U:
    if tuple(neg(c) for c in u) not in H:H.append(u)
tau=((0,0),(2,1),(1,0),(1,0))
f=lambda q:np.array([c[0]+c[1]*P for c in q],float)
def cls(q):
    v=f(q);v/=np.linalg.norm(v);i=np.argmax(np.abs(v)>1e-7);v=v*np.sign(v[i]);return tuple(np.round(v,8)+0.)
L0={cls(u) for u in H};lev=[H];allc=set(L0);cnt=[60]
for k in range(1,3):
    nxt={}
    for q in lev[-1]:
        qt=Q(q,tau)
        for u in H:
            n=Q(qt,u);c=cls(n)
            if c not in allc and c not in nxt:nxt[c]=n
    allc|=set(nxt);cnt.append(len(nxt));lev.append(list(nxt.values()))
print("rotations using the half turn 0,1,2 times:",cnt,"expected",[60,3600,3600*59])
S=np.array([f(q) for q in lev[2]]);S/=np.linalg.norm(S,axis=1,keepdims=True);A=np.r_[np.array([list(c) for c in L0]),np.array([(lambda v:v/np.linalg.norm(v))(f(q)) for q in lev[1]]),S]
from scipy.spatial import cKDTree
rng=np.random.default_rng(0);t=cKDTree(np.r_[A,-A]);z=rng.normal(size=(400000,4));z/=np.linalg.norm(z,axis=1,keepdims=True);d,_=t.query(z)
R=rng.normal(size=(len(A),4));R/=np.linalg.norm(R,axis=1,keepdims=True);dr,_=cKDTree(np.r_[R,-R]).query(z)
b=math.log2(len(A));print("%d exact rotations (%.1f bits): worst gap %.2f deg on the quaternion sphere, mean %.2f; as many random ones %.2f, %.2f; best possible about %.2f"%(len(A),b,math.degrees(d.max()),math.degrees(d.mean()),math.degrees(dr.max()),math.degrees(dr.mean()),math.degrees((3.448/len(A))**(1/3))))
print("largest whole number needed to write them",max(abs(x) for q in lev[2] for c in q for x in c))
