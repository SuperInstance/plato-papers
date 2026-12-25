"""What a pilot can know from a flat view and a steady clock, and what takes a push of the engine."""
import numpy as np
rng=np.random.default_rng(0)
def rank(own,T=60,n=61):
    # unknown: where the other one is and how it moves, 4 numbers; seen: bearings only
    t=np.linspace(0,T,n);p=np.array([900.,1500.]);v=np.array([-7.,-3.]);O=np.array([own(s) for s in t])
    r=p+np.outer(t,v)-O;R2=(r**2).sum(1);J=np.c_[-r[:,1]/R2,r[:,0]/R2];J=np.c_[J,J*t[:,None]]*[1000,1000,10,10]
    s=np.linalg.svd(J,compute_uv=0);return s/s[0]
steady=lambda s:np.array([0,6.*s]);turned=lambda s:np.array([0,6.*s]) if s<30 else np.array([4.*(s-30),180+3.*(s-30)]);faster=lambda s:np.array([0,6.*s+.05*s*s])
for n,o in(("steady course",steady),("one turn",turned),("thrust along the course",faster)):print(f"{n:24s} singular values",np.array2string(rank(o),precision=6,suppress_small=True))
# two worlds that look the same: ten times as far, ten times as fast
t=np.linspace(0,60,61);see=lambda k,own:np.degrees(np.arctan2(*(k*(np.array([900,1500.])+np.outer(t,[-7,-9.]))-own).T))
print("bearings, seen from a still boat, of a boat and of one 10x farther, larger and faster differ by at most %.1e degrees"%np.abs(see(1,0)-see(10,0)).max())
# time to contact: size over its rate of growth. No distance, no size, no speed.
print("collision course, true time left; estimate from apparent size alone (0.02 mrad noise, 10 looks a second, last 4 s)")
for D,v,S in((800,10,12),(8000,100,120),(80,1,1.2)):
    est=[]
    for tl in(40,20,10):
        e=[]
        for _ in range(400):
            s=np.arange(-4,0.01,.1);th=S/(v*(tl-s))+rng.normal(0,2e-5,len(s));k=np.polyfit(s,1/th,1);e.append(-k[1]/k[0])
        est.append("%d s: %.1f +- %.1f"%(tl,np.mean(e),np.std(e)))
    print(f"  {S:5} m wide, {D:5} m off at {v:3} m/s:","; ".join(est))
# the seaman's rule: a bearing that stands still while the size grows
def passes(miss,tl=60,v=10,S=12):
    s=np.arange(0,20.1,1.);x=np.full_like(s,miss);y=v*(tl-s);b=np.arctan2(x,y);r=np.hypot(x,y);
    # nearest passage as a multiple of the ship's own apparent size, from ratios only: miss/S = b'·tau/theta-ish
    th=S/r;bd=np.polyfit(s,b,2);tau=tl-s;db=np.polyval(np.polyder(bd),s[-1]);thd=np.polyval(np.polyder(np.polyfit(s,np.log(th),2)),s[-1]);w=np.hypot(db,thd);return (abs(db)/w)*(1/th[-1])
for m in(0,12,60,240):print(f"  passes at {m} m: from ratios alone {passes(m):.2f} ship widths, truly {m/12:.2f}")
