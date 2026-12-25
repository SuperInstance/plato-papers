"""Weights as relationships. Needs golden/mlp.pt (python golden/splines.py makes it)."""
import numpy as np, torch
from sklearn.datasets import load_digits
r0=np.random.default_rng(0);X,y=load_digits(return_X_y=True);X=X/16;pm=r0.permutation(len(X));X,y=X[pm],y[pm];Xv,yv=X[1300:],y[1300:]
sd={k:v.numpy().astype(float) for k,v in torch.load("../golden/mlp.pt").items()}
net=[(sd[f"{i}.weight"],sd[f"{i}.bias"]) for i in(0,2,4)]
def out(n):
    h=Xv
    for k,(W,b) in enumerate(n):
        h=h@W.T+b
        if k<2:h=np.maximum(0,h)
    return h
acc=lambda n:(out(n).argmax(1)==yv).mean()
def rescale(n,a): # a[k]: one positive factor for each hidden neuron of layer k
    (W1,b1),(W2,b2),(W3,b3)=n;p,q=a
    return[(W1*p[:,None],b1*p),(W2*q[:,None]/p,b2*q),(W3/q,b3)]
def balance(n,it=200): # the one picture all rescalings share: what comes in is as large as what goes out
    for _ in range(it):
        a=[(np.linalg.norm(np.c_[n[k][0],n[k][1]],axis=1),np.linalg.norm(n[k+1][0],axis=0)) for k in(0,1)]
        n=rescale(n,[np.sqrt((o+1e-30)/(i+1e-30)) for i,o in a])
    return n
def uni(W,b,axis=None):
    s=np.abs(W).max(axis=axis,keepdims=axis is not None);L=2**(b-1)-1;return np.rint(W/s*L)/L*s
def lg(W,b,base): # sign and a whole number of steps of `base`, counted down from the largest
    s=np.abs(W).max();k=np.rint(np.log(np.maximum(np.abs(W),1e-300)/s)/np.log(base));m=2**(b-1)-1
    return np.where(-k<m,np.sign(W)*s*base**k,0)
Q=lambda n,f:[(f(W),b) for W,b in n]
print("as trained",round(acc(net),4))
rng=np.random.default_rng(5);a=[np.exp(rng.normal(0,1.5,128)) for _ in range(2)];wild=rescale(net,a)
print("same function, neurons rescaled by up to %.0fx: accuracy %.4f, outputs differ by %.1e; weights now differ by up to a factor %.0f"%(max(x.max()/x.min() for x in a),acc(wild),np.abs(out(net)-out(wild)).max(),max(np.abs(w/v).max() for (w,_),(v,_) in zip(wild,net))))
bn,bw=balance(net),balance(wild);print("balanced versions of both agree to %.1e"%max(np.abs(u-v).max() for (u,_),(v,_) in zip(bn,bw)))
phi=(1+5**.5)/2
print("bits | absolute grid: as trained, rescaled | per row: as trained, rescaled | balanced first: either one | ratios (phi^(1/2)): as trained, rescaled, balanced")
for b in(8,6,4,3,2):
    f=lambda W:uni(W,b);r=lambda W:uni(W,b,1);best=lambda n:acc(Q(n,lambda W:lg(W,b,phi**.5 if b>2 else phi)))
    if b==2: print(b,*("%.3f"%v for v in(acc(Q(net,f)),acc(Q(wild,f)),acc(Q(net,r)),acc(Q(wild,r)),acc(Q(bn,f)),acc(Q(bw,f)),best(net),best(wild),best(bn))));continue
    print(b,*("%.3f"%v for v in(acc(Q(net,f)),acc(Q(wild,f)),acc(Q(net,r)),acc(Q(wild,r)),acc(Q(bn,f)),acc(Q(bw,f)),best(net),best(wild),best(bn))))
# what survives every rescaling of rows and columns: the cross ratio of any rectangle
W,V=net[1][0],wild[1][0];i=rng.integers(0,128,(100000,4));cr=lambda M:M[i[:,0],i[:,1]]*M[i[:,2],i[:,3]]/(M[i[:,0],i[:,3]]*M[i[:,2],i[:,1]])
print("cross ratios of 100,000 rectangles: largest relative change under rescaling %.1e"%np.abs(cr(V)/cr(W)-1).max())
print("a 128 x 128 matrix has 16384 numbers; %d are only scale, %d are relationships"%(255,16384-255))
# is a ratio grid better value than an even one, for the same number of bits, when weights are added up?
g=rng.normal(size=400000)
for b in(4,6,8):
    e=min((np.mean((g-np.clip(np.rint(g/s-.5)+.5,-2**(b-1)+.5,2**(b-1)-.5)*s)**2)) for s in np.geomspace(.005,1,200))
    l=[]
    for q in np.geomspace(1.005,3,120):
        for t in np.linspace(2,5.5,15):
            m=2**(b-1);k=np.clip(np.rint(-np.log(np.abs(g)/t+1e-300)/np.log(q)),0,m-1);l.append(np.mean((np.abs(g)-t*q**-k)**2))
    print(f"{b} bits, Gaussian: mean squared error even grid {e:.2e}, ratio grid {min(l):.2e} ({min(l)/e:.1f} times)")
