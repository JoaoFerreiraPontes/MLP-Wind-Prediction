import json, numpy as np, pandas as pd
from common import *
import importlib.util
D = load_rn()
src = open("exp3.py").read(); exec(src[src.index("def calib_hour"):src.index("OUT = {}")])
R = {}
for s, (b, r, zb, zr) in {"S2": ("v10", "v40", 10, 40), "S4": ("v40", "v100", 40, 100)}.items():
    R[s] = {}
    for k in [1, 3, 6]:
        acc = []
        for st in range(1, 13):
            ms = [((st-1+i) % 12)+1 for i in range(k)]
            tr = D[D.mes.isin(ms)]; te = D[~D.mes.isin(ms)]
            lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1)
            if not (st + k - 1 > 12): te = te[(te.t < lo) | (te.t > hi)]
            p = calib_hour(tr, te, b, r, "v200", zb, zr, 200)
            acc.append(float(np.sqrt(((p-te.v200.values)**2).mean())))
        R[s][k] = {"media": float(np.mean(acc)), "lista": acc}
    print(s, {k: round(v["media"], 3) for k, v in R[s].items()})
json.dump(R, open("res_v4.json", "w"), indent=1)
