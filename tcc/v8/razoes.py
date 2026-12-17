import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl; from comum6 import tabela
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True)
def tab_mr(tr, te, x, tg, nb=10, nmin=30):
    qb = np.unique(tr[x].quantile(np.linspace(0, 1, nb+1)[1:-1]).values)
    a = tr.assign(b=np.digitize(tr[x], qb), q=tr[tg]/tr[x]); g = a.groupby(["hr", "b"]).q.agg(["mean", "size"]); g = g[g["size"] >= nmin]["mean"]
    rh = a.groupby("hr").q.mean(); b = np.digitize(te[x], qb)
    return te[x].values*np.array([g.get((h, k), rh[h]) for h, k in zip(te.hr, b)])
A = np.zeros(len(D)); B = np.zeros(len(D))
for tr, te in pl.folds_mes(D):
    i = te.index.values; A[i] = tabela(tr, te, "v80", "v200"); B[i] = tab_mr(tr, te, "v80", "v200")
y = D.v200.values; print("razão das médias", np.sqrt(((A-y)**2).mean()), "média das razões", np.sqrt(((B-y)**2).mean()))
