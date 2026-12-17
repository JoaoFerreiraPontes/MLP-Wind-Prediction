"""Sensor virtual com sinais de SCADA (potência, rotação e hora), sem medição de vento em altura."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v2"); from common import fit_mlp
from sklearn.preprocessing import StandardScaler
D = pd.read_pickle("D_loads.pkl"); D = D[D.L_rews.between(3, 25)].reset_index(drop=True)
rng = np.random.default_rng(5); D["P_scada"] = D.L_Pot*(1 + 0.03*rng.standard_normal(len(D)))
KEYS = ["L_Mamp", "L_Mtilt", "L_Thr"]; R = {}
for nm, f in {"SCADA: potência e rotação": ["P_scada", "L_rpm"], "SCADA + hora": ["P_scada", "L_rpm", "hs", "hc"],
              "SCADA + hora + vento a 100 m": ["P_scada", "L_rpm", "hs", "hc", "v100"]}.items():
    pr, idx = [], []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
        ys = StandardScaler().fit(tr[KEYS].values)
        pr.append(ys.inverse_transform(fit_mlp(tr[f].values, ys.transform(tr[KEYS].values), te[f].values))); idx.append(te.index.values)
    p = np.vstack(pr); E = D.loc[np.concatenate(idx)]
    R[nm] = {k: float(100*np.sqrt(((p[:, i]-E[k].values)**2).mean())/np.abs(E[k]).mean()) for i, k in enumerate(KEYS)}
    print(nm, {k: round(v, 1) for k, v in R[nm].items()}, flush=True)
json.dump(R, open("res_scada_sensor.json", "w"), indent=1)
