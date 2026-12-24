# Which statements in the notes are true? Exact arithmetic in Q(sqrt5) where it matters.
from fractions import Fraction as F
from itertools import product, permutations, combinations
import numpy as np, networkx as nx
p=(1+5**.5)/2
even=[q for q in permutations(range(4)) if sum(q[i]>q[j] for i in range(4) for j in range(i+1,4))%2==0]
G=set()
for i in range(4):
    for s in (1,-1): v=[0]*4; v[i]=s; G.add(tuple(v))
for s in product((.5,-.5),repeat=4): G.add(s)
for s in product((1,-1),repeat=3):
    b=(s[0]*p/2,s[1]*.5,s[2]/(2*p),0.)
    for q in even: G.add(tuple(b[q[i]] for i in range(4)))
G=np.array(sorted(G)); print("binary icosahedral group:",len(G))
ico=np.array([v for a in(1,-1) for b in(p,-p) for v in((0,b,a),(b,a,0),(a,0,b))])
dod=np.array(list(product((1,-1),repeat=3))+[v for a in(1/p,-1/p) for b in(p,-p) for v in((0,a,b),(a,b,0),(b,0,a))])
ico=ico/np.linalg.norm(ico[0]);
def nn(P): d=np.linalg.norm(P[:,None]-P[None],axis=2);np.fill_diagonal(d,9);return d
di=nn(ico);dd=nn(dod)
print("icosahedron: centre to vertex 1, vertex to vertex %.4f"%di.min())
A=nx.Graph([(i,j) for i in range(12) for j in range(i) if abs(di[i,j]-di.min())<1e-9]);B=nx.Graph([(i,j) for i in range(20) for j in range(i) if abs(dd[i,j]-dd.min())<1e-9])
for n,g in(("icosahedron",A),("dodecahedron",B)): print(n,"degree",set(dict(g.degree).values()),"diameter",nx.diameter(g),"connectivity",nx.node_connectivity(g),"mean path %.3f"%nx.average_shortest_path_length(g))
# better 12-node, 5-link networks?
best=None
for S in combinations(range(1,6),2):
    g=nx.circulant_graph(12,list(S)+[6]);
    if nx.is_connected(g):
        k=(nx.diameter(g),nx.average_shortest_path_length(g),-nx.node_connectivity(g),S);best=min(best,k) if best else k
print("best circulant on 12 with 5 links: diameter %d mean %.3f connectivity %d steps %s"%(best[0],best[1],-best[2],best[3]))
# elevated dodecahedron: rigidity rank for several apex heights
faces=[]
for v in ico:
    d=dod@v;faces.append([i for i in range(20) if d[i]>d.max()-1e-9])
def rig(h):
    P=[*dod];E={(min(a,b),max(a,b)) for a,b in B.edges}
    fc=[dod[f].mean(0) for f in faces]
    for k,f in enumerate(faces):
        P.append(fc[k]/np.linalg.norm(fc[k])*(np.linalg.norm(fc[k])+h))
        E|={(i,20+k) for i in f}
    P=np.array(P);E=sorted(E);R=np.zeros((len(E),96))
    for r,(a,b) in enumerate(E): R[r,3*a:3*a+3]=P[a]-P[b];R[r,3*b:3*b+3]=P[b]-P[a]
    s=np.linalg.svd(R,compute_uv=0);return len(P),len(E),(s>1e-9*s[0]).sum(),s[s>1e-9*s[0]].min(),P
e=dd.min();R5=e/(2*np.sin(np.pi/5));eq=(e*e-R5*R5)**.5
for n,h in(("flat centre",0),("equilateral (elevated)",eq),("on the sphere",3**.5-np.linalg.norm(dod[faces[0]].mean(0)))):
    V,Ed,rk,sm,P=rig(h);print(f"{n}: V={V} E={Ed} 3V-6={3*V-6} rank={rk} smallest stiffness {sm:.4f}")
# curvature: total angle deficit is 4 pi whatever the height
V,Ed,rk,sm,P=rig(eq);T=[]
for k,f in enumerate(faces):
    for a,b in combinations(f,2):
        if B.has_edge(a,b):T.append((a,b,20+k))
ang=np.zeros(32)
for t in T:
    for i in range(3):
        a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];u,v=P[b]-P[a],P[c]-P[a];ang[a]+=np.arccos(u@v/np.linalg.norm(u)/np.linalg.norm(v))
print("faces",len(T),"angle deficit at dod vertex %.1f deg, apex %.1f deg, total/4pi %.6f"%(np.degrees(2*np.pi-ang[0]),np.degrees(2*np.pi-ang[20]),(2*np.pi-ang).sum()/4/np.pi))
# do icosahedral rotations keep Pythagorean quadruples rational?
q=G[[i for i in range(120) if abs(G[i][0]-p/2)<1e-9][0]]
def rot(q,v): w=q[0];u=q[1:];return v+2*np.cross(u,np.cross(u,v)+w*v)
print("a 72 degree turn of (1,2,2)/3 gives",rot(q,np.array([1,2,2])/3))
D=60;Q=[(a,b,c,d) for d in range(1,D) for a in range(d+1) for b in range(d+1) for c in [round((d*d-a*a-b*b)**.5) if d*d>=a*a+b*b else -1] if c>=0 and a*a+b*b+c*c==d*d and np.gcd.reduce([a,b,c,d])==1]
from math import gcd
tot=sum(2**sum(x>0 for x in q[:3]) for q in Q);fund=sum(1 for q in Q if q[0]<=q[1]<=q[2])
print(f"primitive quadruples d<{D}: whole sphere {tot}, up to sign and order {fund}, saving {tot/fund:.1f} (limit 48)")
# invariant functions: how many harmonics of degree l survive averaging over the group
import math
def chi(l,t): return 2*l+1 if t<1e-9 else math.sin((l+.5)*t)/math.sin(t/2)
th=2*np.arccos(np.clip(np.abs(G[:,0]),0,1))
inv=[round(sum(chi(l,t) for t in th)/120) for l in range(31)]
print("rotation-invariant harmonics by degree:",{l:n for l,n in enumerate(inv) if n},"of",sum(2*l+1 for l in range(31)),"kept",sum(inv))
np.save("G.npy",G);np.save("ico.npy",ico);np.save("dod.npy",dod/3**.5)
H=[]
for g in G:
    if not any(np.allclose(g,-h) for h in H):H.append(g)
N=[]
for g in G:
    if abs(g[0]-p/2)<1e-9:
        x=g[1:]/np.linalg.norm(g[1:])
        if not any(np.allclose(x,-y) for y in N):N.append(x)
assert (len(H),len(N))==(60,6)
open("G.txt","w").write("\n".join(" ".join("%.17g"%c for c in r) for r in H+N))
# one edge fewer
def rank_without(k):
    V,Ed,rk,sm,Pt=rig(3**.5-np.linalg.norm(dod[faces[0]].mean(0)));E=sorted({(min(a,b),max(a,b)) for a,b in B.edges}|{(i,20+j) for j,f in enumerate(faces) for i in f});E.pop(k)
    R=np.zeros((89,96))
    for r,(a,b) in enumerate(E):R[r,3*a:3*a+3]=Pt[a]-Pt[b];R[r,3*b:3*b+3]=Pt[b]-Pt[a]
    return np.linalg.matrix_rank(R,tol=1e-9)
print("rank with any one edge taken away:",{int(rank_without(k)) for k in range(90)})
R30=np.zeros((30,60))
for r,(a,b) in enumerate(B.edges):R30[r,3*a:3*a+3]=dod[a]-dod[b];R30[r,3*b:3*b+3]=dod[b]-dod[a]
print("bare dodecahedron: rank",np.linalg.matrix_rank(R30),"needs",54)
