import sys
import planner as P
budget=float(sys.argv[1])
res={}
for fam,p,Tobs in P.candidates(budget):
    if fam=='none': continue
    T=P.TG[P.TG<=Tobs+1e-9]; w=0
    for g in P.GEOM.values():
        R=(g[0]**2+g[1]**2)**0.5; a=P.own_a(fam,p,T,g[:2]/R); w=max(w,P.pred_rel(g,T,a))
    if fam not in res or w<res[fam][0]: res[fam]=(w,p,Tobs)
for f,(w,p,Tobs) in res.items(): print(f,round(p,2),Tobs,round(w*100,2),round(P.course_deg(f,p),2))
