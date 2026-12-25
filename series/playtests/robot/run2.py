import numpy as np, json
import run as R
from run import *
out = {}
enc = encounters()
for T in (4.0, 5.0, 6.0):
    L = int(round(100*T)) + 1; N = 30
    t = np.arange(L)*DF
    fine = clamp(np.where(t < T/2, A, -A))
    cent = (np.arange(N)+0.5)*T/N
    a_feas = np.array([fine[min(int(c/DF), L-1)] for c in cent])
    # extra feasible start: clamped paper rule, then optimise from it
    S = build_S(L, N); tri = np.tril(np.ones((L, L)), -1); Vm = DF*tri@S; Xm = DF*tri@Vm
    li = np.arange(0, L, 10); tl = li*DF; Xl = Xm[li]
    def f(a):
        xl = Xl@a
        return np.mean([np.log(crb_rel(P0N, s, xl, np.zeros_like(xl), tl)**2) for s in SCEN])
    from scipy.optimize import minimize
    cons = [{'type':'ineq','fun':lambda a: VM-Vm@a},{'type':'ineq','fun':lambda a: VM+Vm@a}]
    r = minimize(f, a_feas, method='SLSQP', bounds=[(-A,A)]*N, constraints=cons, options={'maxiter':300,'ftol':1e-10})
    ab_old, fo = optimise(T)
    ab = r.x if (r.fun < fo and np.max(np.abs(Vm@r.x)) <= VM+1e-6) else ab_old
    print('T', T, 'obj clamp-start', round(float(r.fun),4), 'obj old', round(float(fo),4), 'f(clamped paper)', round(float(f(a_feas)),4), 'peak v', round(float(np.max(np.abs(Vm@ab))),3), 'sign changes', [round((i+1)*T/N,2) for i in range(N-1) if np.sign(ab[i])!=np.sign(ab[i+1])], flush=True)
    xl, yl, tlo = looks(S@ab, 'x')
    crb, err = sim(xl, yl, tlo, enc)
    res = dict(crb_med=float(np.median(crb)), err_med=float(np.median(err)), err_p90=float(np.quantile(err,0.9)), frac_le10=float(np.mean(err<=0.10)))
    print('SIM optimized-v2', T, {k: round(v,4) for k,v in res.items()}, flush=True)
    xl2, yl2, tl2 = looks(clamp(np.where(t < T/2, A, -A)), 'x')
    crb2, err2 = sim(xl2, yl2, tl2, enc)
    print('SIM paper_clamped (same encounters)', T, {'crb_med': round(float(np.median(crb2)),4), 'err_med': round(float(np.median(err2)),4), 'err_p90': round(float(np.quantile(err2,0.9)),4), 'frac_le10': round(float(np.mean(err2<=0.10)),4)}, flush=True)
    out[T] = dict(opt_v2=res, bins=[float(x) for x in ab])
json.dump(out, open('results2.json','w'), indent=1)
