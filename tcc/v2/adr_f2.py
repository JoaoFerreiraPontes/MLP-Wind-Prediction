import json, numpy as np, pandas as pd
from common import *
A = pd.read_csv("/mnt/user-data/uploads/1793036623205_data_adrar.csv"); A["t"] = pd.to_datetime(A["date"], format="%d/%m/%Y %H:%M")
A = A.drop_duplicates("t").dropna()
lim = {"WS10M": (0, 40), "WS50M": (0, 50), "T2M": (-20, 60), "PS": (80, 110)}
for c in lim: A = A[A[c].between(*lim[c])]
for c in lim:
    q1, q3 = A[c].quantile([.25, .75]); i = q3-q1; A = A[A[c].between(q1-3*i, q3+3*i)]
A["h"] = A.t.dt.hour; A["hs"] = np.sin(2*np.pi*A.h/24); A["hc"] = np.cos(2*np.pi*A.h/24)
tr, te = A[A.t.dt.year <= 2020], A[A.t.dt.year >= 2021]
ah = tr.groupby("h").apply(lambda g: np.log(g.WS50M.mean()/g.WS10M.mean())/np.log(5))
p_lp = te.WS10M.values*5**te.h.map(ah).values; y = te.WS50M.values
hp = json.load(open("../resultados.json"))["adrar"]["hp_mlp"]; hid = tuple(int(x) for x in hp["hidden"].strip("()").split(","))
p = fit_mlp(tr[["WS10M","hs","hc"]].values, tr.WS50M.values, te[["WS10M","hs","hc"]].values, hidden=hid, alpha=float(hp["alpha"]))[:, 0]
wk = te.t.dt.to_period("W").astype(str).values
r = {"rmse_lp": metrics(p_lp, y)["RMSE"], "rmse_mlp": metrics(p, y)["RMSE"], "ci": block_ci(p_lp-y, p-y, wk)}
print(r); json.dump(r, open("res_adr_f2.json", "w"))
