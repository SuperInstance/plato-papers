import numpy as np, torch, itertools
rng=np.random.default_rng(0); torch.manual_seed(0); torch.set_num_threads(2)
P=(1+5**.5)/2
def basis(X,C,kind="idw",sc=None):
    d2=((X[:,None]-C[None])**2).sum(2)
    if kind=="idw": w=1/(np.sqrt(d2)+.1)**2; return w/w.sum(1,keepdims=True)
    return np.exp(-d2/(2*sc**2))
def resid(B,Y):
    q=np.linalg.qr(B)[0]; r=Y-q@(q.T@Y); return (r**2).sum()/((Y)**2).sum()
