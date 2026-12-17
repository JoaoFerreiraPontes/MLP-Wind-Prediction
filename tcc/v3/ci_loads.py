import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import block_ci; import loads
D = pd.read_pickle("D_loads.pkl"); P = np.load("pred_v3.npy", allow_pickle=True).item(); Q = np.load("pred_load.npy", allow_pickle=True).item()
LV = ["v10", "v40", "v100", "v160", "v200"]; BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
rng = np.random.default_rng(3); OUT = {}
def del_boot(amps, rpm, blk, B=1000):
    u, inv = np.unique(blk, return_inverse=True); nb = len(u)
    n = rpm*5.0; S = [(n*(2*a)**10) for a in amps]; G = [np.bincount(inv, weights=s, minlength=nb) for s in S]; N = np.bincount(inv, weights=n, minlength=nb)
    res = []
    for _ in range(B):
        i = rng.integers(0, nb, nb); d = [(g[i].sum()/N[i].sum())**.1 for g in G]; res.append([100*(x/d[0]-1) for x in d[1:]])
    res = np.array(res); return [[float(np.percentile(res[:, k], 2.5)), float(np.percentile(res[:, k], 97.5))] for k in range(res.shape[1])]
for s, d in P.items():
    E = D.loc[d["idx"]].reset_index(drop=True); op = E.L_rews.between(3, 25).values; E = E[op].reset_index(drop=True)
    blk = E.t.dt.strftime("%m-%d").values; ref = E.L_Mamp.values; rpm = E.L_rpm.values; A = {}
    for k in [BEST[s], "mlph"]:
        V = E[LV].values.copy()
        for j, t in enumerate(d["tg"]): V[:, LV.index(t)] = d[k][op][:, j]
        A[k] = loads.compute(V)["Mamp"]
    OUT[s] = {"amp_ci": block_ci(A[BEST[s]]-ref, A["mlph"]-ref, blk),
              "amp_red": float(100*(1-np.sqrt(((A["mlph"]-ref)**2).mean())/np.sqrt(((A[BEST[s]]-ref)**2).mean()))),
              "del_ci": dict(zip([BEST[s], "mlph"], del_boot([ref, A[BEST[s]], A["mlph"]], rpm, blk)))}
    if s in Q:
        q = Q[s]; E2 = D.loc[q["idx"]].reset_index(drop=True); op2 = E2.L_rews.between(3, 25).values
        pa = np.clip(q["pred"][op2][:, 1], 0, None); E2 = E2[op2]
        OUT[s]["del_ci"]["direto"] = del_boot([E2.L_Mamp.values, pa], E2.L_rpm.values, E2.t.dt.strftime("%m-%d").values)[0]
        OUT[s]["del_direto"] = float(100*(loads.del_eq(pa, E2.L_rpm.values)/loads.del_eq(E2.L_Mamp.values, E2.L_rpm.values)-1))
    print(s, json.dumps(OUT[s]), flush=True)
json.dump(OUT, open("res_ci_loads.json", "w"), indent=1)
