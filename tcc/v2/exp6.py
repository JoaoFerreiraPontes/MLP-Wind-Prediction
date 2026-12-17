"""Robustez a ruído de medição nas entradas (S4): ruído multiplicativo gaussiano independente em v40 e v100."""
import json, numpy as np, pandas as pd
from common import *
D0 = load_rn()
src = open("exp3.py").read(); exec(src[src.index("def calib_hour"):src.index("OUT = {}")])
R = {}
for sig in [0.0, 0.01, 0.02]:
    g = np.random.default_rng(7); D = D0.copy()
    for c in ["v40", "v100"]: D[c] = D[c]*(1+sig*g.standard_normal(len(D)))
    D["d4"] = D.v100-D.v40; fh = ["v100", "d4", "hs", "hc"]; P = {"mlp": [], "cal": [], "hora": []}; idx = []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
        P["mlp"].append(fit_mlp(tr[fh].values, tr[["v160","v200"]].values, te[fh].values)[:, 1])
        P["cal"].append(calib_hour(tr, te, "v40", "v100", "v200", 40, 100, 200))
        ah = tr.groupby("hr").apply(lambda q: np.log(q.v200.mean()/q.v100.mean())/np.log(2))
        P["hora"].append(te.v100.values*2**te.hr.map(ah).values); idx.append(te.index.values)
    y = D.loc[np.concatenate(idx), "v200"].values
    R[str(sig)] = {k: float(np.sqrt(((np.concatenate(v)-y)**2).mean())) for k, v in P.items()}
    print(sig, R[str(sig)], flush=True)
json.dump(R, open("res_v6.json", "w"))
