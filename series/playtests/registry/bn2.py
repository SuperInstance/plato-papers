import sys
exec(open('run.py').read().split('print("== base relu')[0])
from reg import *
clf = MLPClassifier((32, 32), max_iter=300, random_state=0).fit(Xtr, ytr)
base = to_net(clf); W1,b1=base[0]; W2,b2=base[1]; W3,b3=base[2]
Z1 = relu(Xtr @ W1.T + b1); mu, sd = Z1.mean(0), Z1.std(0)+1e-5
gam = np.random.default_rng(4).uniform(0.7,1.3,32); beta = np.random.default_rng(5).normal(0,0.3,32)
def bnf(W1,b1,W2,b2,W3,b3,Xs):
    h=relu(Xs@W1.T+b1); y=gam*(h-mu)/sd+beta; return relu(y@W2.T+b2)@W3.T+b3
ref=bnf(W1,b1,W2,b2,W3,b3,Xte)
a=np.exp(np.random.default_rng(9).normal(0,1.0,32))
out=bnf(W1*a[:,None],b1*a,W2/a[None,:],b2,W3,b3,Xte)
print("BN unfolded, all neurons rescaled: rel change", np.abs(out-ref).max()/np.abs(ref).max(), "acc ref", (ref.argmax(1)==yte).mean(), "acc resc", (out.argmax(1)==yte).mean())
A=gam/sd; c=beta-A*mu
W2f=W2*A[None,:]; b2f=b2+W2@c
f=[(W1,b1),(W2f,b2f),(W3,b3)]
fr=[(W1*a[:,None],b1*a),(W2f/a[None,:],b2f),(W3,b3)]
print("folded, all rescaled: rel change", np.abs(forward(fr,Xte)-ref).max()/np.abs(ref).max())
print("folded fingerprint == rescaled folded fingerprint:", fingerprint(f)==fingerprint(fr))
