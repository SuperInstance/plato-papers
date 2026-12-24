import numpy as np, torch, itertools
rng=np.random.default_rng(0); torch.manual_seed(0); torch.set_num_threads(2)
P=(1+5**.5)/2
def basis(X,C,kind="idw",sc=None):
    d2=((X[:,None]-C[None])**2).sum(2)
    if kind=="idw": w=1/(np.sqrt(d2)+.1)**2; return w/w.sum(1,keepdims=True)
    return np.exp(-d2/(2*sc**2))
def resid(B,Y):
    q=np.linalg.qr(B)[0]; r=Y-q@(q.T@Y); return (r**2).sum()/((Y)**2).sum()
print("A. How much of a TRAINED weight matrix can a k-point spline hold? (digits, 64-128-128-10)")
from sklearn.datasets import load_digits
X,y=load_digits(return_X_y=True);X=X/16;pm=rng.permutation(len(X));X,y=X[pm],y[pm]
Xt,yt,Xv,yv=[torch.tensor(a,dtype=torch.float32 if a.ndim>1 else torch.long) for a in(X[:1300],y[:1300],X[1300:],y[1300:])]
def mlp(): return torch.nn.Sequential(torch.nn.Linear(64,128),torch.nn.ReLU(),torch.nn.Linear(128,128),torch.nn.ReLU(),torch.nn.Linear(128,10))
def fit(m,ep=400,lr=3e-3):
    o=torch.optim.Adam(m.parameters(),lr,weight_decay=0)
    for _ in range(ep): o.zero_grad();torch.nn.functional.cross_entropy(m(Xt),yt).backward();o.step()
    return m
acc=lambda m:(m(Xv).argmax(1)==yv).float().mean().item()
m=fit(mlp());print("  accuracy %.4f"%acc(m));torch.save(m.state_dict(),"mlp.pt")
W=m[2].weight.detach().numpy().astype(float)
def grid2(n,m_):
    a,b=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,m_),indexing="ij");return np.c_[a.ravel(),b.ravel()]
def eis(k):
    pts=sorted(((a-b/2,b*3**.5/2) for a in range(-20,21) for b in range(-20,21)),key=lambda t:t[0]**2+t[1]**2)[:k];pts=np.array(pts);return pts/np.abs(pts).max()
def fold3(k3,C3): # put the 2-D index on a patch of a sphere, use 3-D points
    g=grid2(128,128);z=np.c_[g,np.sqrt(np.maximum(0,2.2-(g**2).sum(1)))];z/=np.linalg.norm(z,axis=1,keepdims=True);return basis(z,C3)
ico=np.load("ico.npy");dod=np.load("dod.npy")
for name,B in(("eisenstein 16",basis(grid2(128,128),eis(16))),("random points 16",basis(grid2(128,128),rng.uniform(-1,1,(16,2)))),("icosahedron+centre 13",fold3(13,np.r_[ico,np.zeros((1,3))])),("ico+dodeca 32",fold3(32,np.r_[ico,dod])),("random subspace 32",rng.normal(size=(128*128,32)))):
    k=np.linalg.matrix_rank(B);print(f"  {name:24s} holds {100*(1-resid(B,W.ravel())):.3f}% of the energy; k/N is {100*k/128**2:.3f}%")
s=np.linalg.svd(W,compute_uv=0);print("  for comparison rank 4 (1024 numbers) holds %.1f%%, rank 16 %.1f%%"%(100*(s[:4]**2).sum()/(s**2).sum(),100*(s[:16]**2).sum()/(s**2).sum()))
print("B. Smooth functions in a 3-D ball, equal number of points, best Gaussian width each, mean of 200 functions")
def inball(L,k):
    L=L[np.argsort((L**2).sum(1),kind="stable")];return L
def lat(kind,k):
    r=np.arange(-9,10);Z=np.array(list(itertools.product(r,r,r)),float)
    if kind=="cubic":L=Z
    if kind=="bcc":L=np.r_[Z,Z+.5]
    if kind=="fcc":L=Z[(Z.sum(1)%2)==0]
    best=None
    for sh in rng.uniform(-.5,.5,(60,3)):
        l=L+sh;l=l[np.argsort((l**2).sum(1))][:k];l=l/np.linalg.norm(l,axis=1).max();yield l
def quasi(k): # cut and project Z^6 -> R^3 with a round window
    A=np.array([[1,P,0],[-1,P,0],[0,1,P],[0,-1,P],[P,0,1],[P,0,-1]])/np.sqrt(2+P)/np.sqrt(2)*1.0
    Ap=np.array([[P,-1,0],[-P,-1,0],[0,P,-1],[0,-P,-1],[-1,0,P],[-1,0,-P]])/np.sqrt(2+P)/np.sqrt(2)
    N=np.array(list(itertools.product(range(-3,4),repeat=6)));x=N@A;y=N@Ap
    for sh in rng.uniform(-.3,.3,(20,3)):
        keep=(((y-sh)**2).sum(1)<1.0);l=x[keep]+rng.uniform(-.5,.5,3);l=l[np.argsort((l**2).sum(1))][:k];yield l/np.linalg.norm(l,axis=1).max()
T=rng.normal(size=(9000,3));T=T/np.linalg.norm(T,axis=1,keepdims=True)*rng.uniform(0,1,(9000,1))**(1/3)*.85;T=T[:3000]
def funcs(bw,n=200):
    K=rng.normal(size=(n,40,3));K=K/np.linalg.norm(K,axis=2,keepdims=True)*bw;ph=rng.uniform(0,2*np.pi,(n,40));a=rng.normal(size=(n,40))
    return np.stack([(a[i]*np.cos(T@K[i].T+ph[i])).sum(1) for i in range(n)],1)
for bw in(4,):
  for k in(13,64,125,300):
    Y=funcs(bw);row=[]
    for name,gen in(("cubic",lat("cubic",k)),("fcc",lat("fcc",k)),("bcc",lat("bcc",k)),("quasicrystal",quasi(k)),("random",(lambda:(((lambda r:r/np.linalg.norm(r,axis=1,keepdims=True)*rng.uniform(0,1,(k,1))**(1/3))(rng.normal(size=(k,3)))) for _ in range(20)))()),("icosa shell",iter([np.r_[ico,np.zeros((1,3))]*.9]) if k==13 else iter([]))):
        v=[]
        for i,C in enumerate(gen):
            if i>=20:break
            v.append(min(resid(basis(T,C,"g",s_*k**(-1/3)),Y) for s_ in(1.0,1.4,2.0,2.8,4.0)))
        if v:row.append(f"{name} {100*np.sqrt(np.mean(v)):.2f}%")
    print(f"  k={k}: rms error "+", ".join(row))
print("C. A function of 6 variables seen through a 6-to-3 projection")
A=np.array([[1,P,0],[-1,P,0],[0,1,P],[0,-1,P],[P,0,1],[P,0,-1]])/np.sqrt(2+P)/np.sqrt(2)
X6=rng.normal(size=(20000,6));w=rng.normal(size=(200,6));w/=np.linalg.norm(w,axis=1,keepdims=True)
# best any function of the projection can do for cos(w.x): the part of w outside the 3-space is lost
Q=np.linalg.qr(A)[0];inside=((w@Q)**2).sum(1)
lost=[]
for a in inside:
    v=1-a;tot=(1-np.exp(-1))**2/2*0+ .5*(1+np.exp(-2))-np.exp(-1);mean2=np.exp(-v)*.5*(1+np.exp(-2*a))-np.exp(-1);lost.append(1-mean2/tot)
print("  variance that no 3-D spline can recover: mean %.0f%%"%(100*np.mean(lost)))
print("D. 120-fold folding: error left after keeping only what is the same under all 60 turns")
th=np.load("G.npy");
def rotm(q):
    w,x,y,z=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
R=[rotm(q) for q in th]
U=T/np.linalg.norm(T,axis=1,keepdims=True);K=rng.normal(size=(40,3));ph=rng.uniform(0,6.28,40);f=lambda x:np.cos(x@K.T*1.5+ph).sum(1)
g=f(U);av=np.mean([f(U@r.T) for r in R],0);print("  a generic smooth function on the sphere: %.0f%% of its variance is lost"%(100*((g-av)**2).mean()/g.var()))
