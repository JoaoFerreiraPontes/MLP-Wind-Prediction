import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); import cabauw, pipeline as pl, loads2; from common import fit_mlp, block_ci
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
rng = np.random.default_rng(2026); V = D[cols].values; L = loads2.compute(V, zn=zn)
D["vnac"] = loads2.profile(V, np.array([110.]), zn)[:, 0]*(1+0.02*rng.standard_normal(len(D))); D["Pscada"] = L["Pot"]*(1+0.03*rng.standard_normal(len(D)))
p1 = np.zeros(len(D)); p2 = np.zeros(len(D))
for tr, te in pl.folds_mes(D):
    i = te.index.values
    p1[i] = fit_mlp(tr[["vnac", "Pscada", "hs", "hc"]].values, tr[["v200"]].values, te[["vnac", "Pscada", "hs", "hc"]].values)[:, 0]
    p2[i] = fit_mlp(tr[["vnac", "hs", "hc"]].values, tr[["v200"]].values, te[["vnac", "hs", "hc"]].values)[:, 0]
y = D.v200.values; blk = D.t.dt.strftime("%Y-%m-%d").values; r = lambda p: np.sqrt(((p-y)**2).mean())
print("com potência", r(p1), "sem potência", r(p2), "ganho da potência %", 100*(1-r(p1)/r(p2)), [100*x for x in block_ci(p2-y, p1-y, blk)])
