import json, numpy as np, pandas as pd
from common import *
D = load_rn(); D["d2"] = D.v40 - D.v10
src = open("exp3.py").read(); exec(src[src.index("def calib_hour"):src.index("OUT = {}")])
f = ["v40", "d2", "hs", "hc"]; TG = ["v100", "v160", "v200"]; P = {"mlp": [], "cal": []}; idx = []
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
    P["mlp"].append(fit_mlp(tr[f].values, tr[TG].values, te[f].values))
    P["cal"].append(np.column_stack([calib_hour(tr, te, "v10", "v40", tg, 10, 40, z) for tg, z in [("v100",100),("v160",160),("v200",200)]]))
    idx.append(te.index.values)
E = D.loc[np.concatenate(idx)]; blk = E.t.dt.strftime("%m-%d").values
pm, pc = np.vstack(P["mlp"]), np.vstack(P["cal"])
R = {tg: {"mlp": metrics(pm[:, j], E[tg].values)["RMSE"], "cal": metrics(pc[:, j], E[tg].values)["RMSE"],
          "ci": block_ci(pc[:, j]-E[tg].values, pm[:, j]-E[tg].values, blk)} for j, tg in enumerate(TG)}
print(R); json.dump(R, open("res_v5.json", "w"))
