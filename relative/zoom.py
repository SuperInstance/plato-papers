"""Deep zoom: one place written exactly, everything else as a relationship to it."""
import numpy as np
from fractions import Fraction
# c0 = i is exact, and its orbit is i, -1+i, -i, -1+i, ... for ever: whole numbers only.
def orbit(n):
    z=(0,0);o=[]
    for _ in range(n): o.append(z);x,y=z;z=(x*x-y*y,2*x*y+1)
    return np.array([complex(*w) for w in o])
N=3000;O=orbit(N)
def view(width,n=121,turn=1):
    g=(np.arange(n)-n//2)/(n//2);return (g[None]+1j*g[:,None])*width/2*turn
def absolute(d,dt,it):
    c=(1j+d).astype(dt);z=np.zeros_like(c);k=np.full(c.shape,it)
    with np.errstate(all="ignore"):
        for i in range(it):
            z=z*z+c;out=(np.abs(z)>1e3)&(k==it);k[out]=i;z[k<it]=0
    return k
def relative(d,dt,it):
    # d(n+1) = 2 Z(n) d(n) + d(n)^2 + d0; start again on the orbit when the point comes home
    d0=d.astype(dt);e=np.zeros_like(d0);k=np.full(d.shape,it);m=np.zeros(d.shape,int);Z=O.astype(dt)
    for i in range(it):
        e=2*Z[m]*e+e*e+d0;m+=1;z=Z[m]+e;out=(np.abs(z)>1e3)&(k==it);k[out]=i
        back=(np.abs(z)<np.abs(e));e=np.where(back,z,e);m=np.where(back,0,m);e[k<it]=0
    return k
def exact(width,n,it,bits):
    S=1<<bits;out=np.full((n,n),it);w=Fraction(width)/2/(n//2)
    for r in range(n):
        for s in range(n):
            cx=int(Fraction(s-n//2)*w*S);cy=S+int(Fraction(r-n//2)*w*S);x=y=0
            for i in range(it):
                x,y=((x*x-y*y)>>bits)+cx,((2*x*y)>>bits)+cy
                if x*x+y*y>(10**6)<<(2*bits):out[r,s]=i;break
    return out
print("width | exact in how many of 21x21 points: absolute float64, relative float64, relative float32")
for e in(3,8,14,20,30):
    W=Fraction(1,10**e);it=60+4*e;x=exact(W,21,it,40+8*e);d=view(1.0,21)*float(W)
    s=lambda k:"%.0f%%"%(100*(k==x).mean())
    print(f"1e-{e:<3d}|",s(absolute(d,np.complex128,it)),s(relative(d,np.complex128,it)),s(relative(d,np.complex64,it)))
# the picture does not change: zooming by the multiplier only adds two to every count
mu=4*(-1+1j)*(-1j);print("multiplier of the orbit",mu,"size %.4f, turn %.0f degrees"%(abs(mu),np.degrees(np.angle(mu))))
for e in(2,4,8,16,32,64,128):
    d=view(10.**-e);it=80+4*e;a=relative(d,np.complex128,it);b=relative(d/mu,np.complex128,it+2);inside=(a<it)|(b<it+2)
    print(f"width 1e-{e}: after one more zoom of {abs(mu):.2f} and a turn, counts are exactly two more at {100*(b-a==2)[inside].mean():.2f}% of points")
# the same thing for places on a golden lattice: one zoom is (a, b) -> (b, a + b)
a,b=3,-1;x=a+b*(1+5**.5)/2
for _ in range(60):a,b=b,a+b
print("60 zooms by phi, whole numbers: %d + %d phi, off by %.1e relative"%(a,b,abs((a+b*(1+5**.5)/2)/(x*((1+5**.5)/2)**60)-1)))
# two marks 1/2^k apart, near 1, in absolute float32
print("marks 1/2^k apart, near 1, as float32 sees them:",", ".join(f"k={k}: {float(np.float32(1+2.0**-k)-np.float32(1))*2.0**k:.0f}" for k in (20,23,24,30)))
