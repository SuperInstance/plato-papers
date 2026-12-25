import sys
import numpy as np, planner as P
T=P.TG[P.TG<=180+1e-9]
# (1) promise at 3000 m, nominal planned at 1500 m: reverse p=29, Tobs=180
for R in [1500,3000]:
    g=np.array([R,0,-2.0,0.0]); e=np.array([1.0,0.0]); a=P.own_a('reverse',29.0,T,e)
    print('reverse p=29 promise at R',R, round(P.pred_rel(g,T,a)*100,1),'%')
# (2) whale turns 30 deg at t=90 s (steady-course assumption broken), reverse p=29, 100 encounters
rng=np.random.default_rng(3); errs=[]; proms=[]
for th in P.draw('cross',100,rng):
    R=np.hypot(th[0],th[1]); e=th[:2]/R; a=P.own_a('reverse',29.0,T,e)
    w=th[2:]; dw=np.linalg.norm(w)*(np.array([np.cos(np.radians(30)),np.sin(np.radians(30))])-w/np.linalg.norm(w))
    r=P.rel(th,T,a)+ (np.maximum(T-90,0))[:,None]*dw[None,:]
    bobs=np.arctan2(r[:,1],r[:,0])+P.SIG*rng.standard_normal(len(T))
    th_hat=P.fit(bobs,T,a); errs.append((np.hypot(*th_hat[:2])-R)/R); proms.append(P.pred_rel(th,T,a))
errs=np.array(errs); print('turning whale: median |err|',round(np.median(np.abs(errs))*100,1),'% ; promise median',round(np.median(proms)*100,1),'%')
