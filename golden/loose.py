import math
import random

import numpy as np
import torch

from common import basis, resid, rng

W=torch.load("mlp.pt")["2.weight"].numpy().astype(float);ico=np.load("ico.npy");dod=np.load("dod.npy")
g=lambda n:np.stack(np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n),indexing="ij"),-1).reshape(-1,2)
one=np.ones((W.size,1));print("mean alone holds %.3f%% of the weights' energy"%(100*(1-resid(one,W.ravel()))))
Z=W.ravel()-W.mean()
def eis(k):
    pts=sorted(((a-b/2,b*3**.5/2) for a in range(-20,21) for b in range(-20,21)),key=lambda t:t[0]**2+t[1]**2)[:k];pts=np.array(pts);return pts/np.abs(pts).max()
v=[];
B=basis(g(128),eis(16));B=np.c_[B,one]
h=1-resid(B,Z);sh=[]
for i in range(20):
    p,q=rng.permutation(128),rng.permutation(128);sh.append(1-resid(B,(W[p][:,q]).ravel()-W.mean()))
print("without the mean: eisenstein 16 holds %.3f%%, the same weights with rows and columns shuffled %.3f%% +- %.3f, share expected of any 15 directions %.3f%%"%(100*h,100*np.mean(sh),100*np.std(sh),100*15/W.size))
# 13 points against 27, the comparison the notes make
T=rng.normal(size=(3000,3));T=T/np.linalg.norm(T,axis=1,keepdims=True)*rng.uniform(0,1,(3000,1))**(1/3)
def Y(bw,n=300):
    K=rng.normal(size=(n,40,3));K=K/np.linalg.norm(K,axis=2,keepdims=True)*bw;ph=rng.uniform(0,2*np.pi,(n,40));a=rng.normal(size=(n,40));return np.stack([(a[i]*np.cos(T@K[i].T+ph[i])).sum(1) for i in range(n)],1)
c27=np.array([(a,b,c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1)],float);cub=np.r_[np.array([(1,1,0),(1,-1,0),(-1,1,0),(-1,-1,0)]),np.array([(1,0,1),(1,0,-1),(-1,0,1),(-1,0,-1)]),np.array([(0,1,1),(0,1,-1),(0,-1,1),(0,-1,-1)])]/2**.5
o=np.zeros((1,3))
for bw in(1,2,3):
    y=Y(bw);f=lambda C:min(resid(basis(T,C*r,"g",s),y) for r in(.5,.6,.7,.8,.9,1) for s in(.4,.6,.9,1.3,2,3))**.5*100
    print(f"wiggliness {bw}: icosahedron+centre (13) {f(np.r_[ico,o]):.2f}%, cuboctahedron+centre (13) {f(np.r_[cub,o]):.2f}%, 3x3x3 (27) {f(c27):.2f}%, icosahedron+dodecahedron+centre (33) {f(np.r_[ico,dod,o]):.2f}%")
# floats that are pulled back to length one
random.seed(3)
def qm(a,b):return np.array([a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3],a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1],a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]],a.dtype)
gens=[np.array(v,np.longdouble)/np.sqrt(np.longdouble(5)) for v in((1,2,0,0),(1,0,2,0),(1,0,0,2))]
for n in(10**3,10**5):
    q=np.array([1,0,0,0],np.float32);e=np.array([1,0,0,0],np.longdouble)
    for _ in range(n):
        s=random.choice(gens);q=qm(q,s.astype(np.float32));q/=np.linalg.norm(q);e=qm(e,s);e/=np.sqrt((e*e).sum())
    d=float(np.sqrt(((e-q)**2).sum()));print("float32, %d turns, length put right each time: off by %.5f degrees"%(n,math.degrees(4*math.asin(d/2))))
