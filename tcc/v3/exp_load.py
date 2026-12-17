"""Sensor virtual de carga: MLP treinada para prever diretamente as cargas BEM (deixando um mês de fora)."""
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import *; import loads
from sklearn.preprocessing import StandardScaler
D = pd.read_pickle("D.pkl"); t0 = time.time()
LV = ["v10", "v40", "v100", "v160", "v200"]
REF = loads.compute(D[LV].values); KEYS = ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]
for k, v in REF.items(): D["L_" + k] = v
D.to_pickle("D_loads.pkl"); print("cargas de referência", round(time.time()-t0), "s", flush=True)
D["d4"] = D.v100 - D.v40
CF = {"S4": ["v100", "d4", "hs", "hc"], "S3": ["v100", "hs", "hc"]}
OUT = {}
for s, f in CF.items():
    pr, idx = [], []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]; tr = tr[tr.L_rews.between(3, 25)]
        ys = StandardScaler().fit(tr[["L_"+k for k in KEYS]].values)
        p = fit_mlp(tr[f].values, ys.transform(tr[["L_"+k for k in KEYS]].values), te[f].values)
        pr.append(ys.inverse_transform(p)); idx.append(te.index.values)
    OUT[s] = {"idx": np.concatenate(idx), "pred": np.vstack(pr)}
    print(s, round(time.time()-t0), "s", flush=True)
np.save("pred_load.npy", OUT, allow_pickle=True); print("fim")
