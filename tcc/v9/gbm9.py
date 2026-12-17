"""v9: GBM com hora nos cenários S5 (Mato Grande) e C5 (Cabauw), com as mesmas entradas e sementes da MLP."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v9"); from comum9 import *
import cabauw, pipeline as pl; from common import fit_mlp, fit_gbm, block_ci; from comum6 import eq_ci
t0 = time.time(); R = {}
def ic(b, m, bl): return [float(100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean())))] + [100*x for x in block_ci(b, m, bl)]
# S5
D, LV, UG, PU, v110 = mato_grande(); E = monta_s5(D, UG, PU, v110); TG = ["v40", "v100", "v160", "v200"]; F = ["vnac", "Pscada", "hs", "hc"]
op = D.L_rews.between(3, 25).values; rpm = D.L_rpm.values[op]; ref = D.L_Mtilt.values[op]; blk = D.t.dt.strftime("%m-%d").values
P = {k: np.zeros((len(E), 4)) for k in ["mlph", "gbmh"]}
for tr, te in folds(E):
    i = te.index.values; P["mlph"][i] = fit_mlp(tr[F].values, tr[TG].values, te[F].values); P["gbmh"][i] = fit_gbm(tr[F].values, tr[TG].values, te[F].values)
y = E.v200.values; o = {}; LT = {}
for k, p in P.items():
    V = E[LV].values.copy()
    for j, t in enumerate(TG): V[:, LV.index(t)] = p[:, j]
    LT[k] = loads.compute(V[op])["Mtilt"]
    o[k] = {"rmse200": float(np.sqrt(((p[:, 3]-y)**2).mean())), "Mtilt": float(100*np.sqrt(((LT[k]-ref)**2).mean())/np.abs(ref).mean()), "eq_tilt": eq_ci(LT[k], ref, rpm, blk[op], 10/3)}
o["gbmh"]["mlp_vs_gbm_v200"] = ic(P["gbmh"][:, 3]-y, P["mlph"][:, 3]-y, blk); o["gbmh"]["mlp_vs_gbm_tilt"] = ic(LT["gbmh"]-ref, LT["mlph"]-ref, blk[op])
R["S5"] = o; print("S5", round(time.time()-t0), json.dumps(o), flush=True)
# C5
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
blk = D.t.dt.strftime("%Y-%m-%d").values; refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25)
rpm = refL["rpm"][op]; ref = refL["Mtilt"][op]
rng = np.random.default_rng(2026); E = D.copy(); V = D[cols].values
E["vnac"] = loads2.profile(V, np.array([110.]), zn)[:, 0]*(1+0.02*rng.standard_normal(len(E))); E["Pscada"] = refL["Pot"]*(1+0.03*rng.standard_normal(len(E)))
TG = ["v40", "v80", "v140", "v200"]
P = {k: np.zeros((len(E), 4)) for k in ["mlph", "gbmh"]}
for tr, te in pl.folds_mes(E):
    i = te.index.values; P["mlph"][i] = fit_mlp(tr[F].values, tr[TG].values, te[F].values); P["gbmh"][i] = fit_gbm(tr[F].values, tr[TG].values, te[F].values)
y = D.v200.values; o = {}; LT = {}
for k, p in P.items():
    V2 = D[cols].values.copy()
    for j, t in enumerate(TG): V2[:, cols.index(t)] = p[:, j]
    LT[k] = loads2.compute(V2, zn=zn)["Mtilt"][op]
    o[k] = {"rmse200": float(np.sqrt(((p[:, 3]-y)**2).mean())), "Mtilt": float(100*np.sqrt(((LT[k]-ref)**2).mean())/np.abs(ref).mean()), "eq_tilt": eq_ci(LT[k], ref, rpm, blk[op], 10/3)}
o["gbmh"]["mlp_vs_gbm_v200"] = ic(P["gbmh"][:, 3]-y, P["mlph"][:, 3]-y, blk); o["gbmh"]["mlp_vs_gbm_tilt"] = ic(LT["gbmh"]-ref, LT["mlph"]-ref, blk[op])
R["C5"] = o; print("C5", round(time.time()-t0), json.dumps(o), flush=True)
json.dump(R, open("/home/claude/tcc/v9/gbm9.json", "w"), indent=1)
