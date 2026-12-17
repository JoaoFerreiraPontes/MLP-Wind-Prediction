"""ICs com blocos diários x semanais: Cabauw C3, C4 e SONDA N2 (MLP com hora refeita; tabela e analíticas)."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl; from common import fit_mlp, block_ci; from comum6 import tabela
def ci2(b, m, d, w): return {"diario": [100*x for x in block_ci(b, m, d)], "semanal": [100*x for x in block_ci(b, m, w)]}
R = {}
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, _ = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True)
bd = D.t.dt.strftime("%Y-%m-%d").values; bw = (D.t.dt.isocalendar().year.astype(str) + "-" + D.t.dt.isocalendar().week.astype(str)).values; y = D.v200.values
for nome, lv in [("C3", ["v80"]), ("C4", ["v40", "v80"])]:
    E = D.copy(); f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]
    if len(lv) == 2: E["_dv"] = E[lv[1]] - E[lv[0]]
    m = np.zeros(len(E)); h = np.zeros(len(E)); tb = np.zeros(len(E))
    for tr, te in pl.folds_mes(E):
        i = te.index.values; e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        m[i] = fit_mlp(tr[f].values, tr[["v200"]].values, te[f].values)[:, 0]; h[i] = pl.analiticos(tr, te, lv, "v200")["hora"]
        tb[i] = tabela(tr, te, lv[-1], "v200", e, nb=8 if e else 10)
    R[nome] = {"rmse_mlph_1alvo": float(np.sqrt(((m-y)**2).mean())), "hora": ci2(h-y, m-y, bd, bw), "tabela": ci2(tb-y, m-y, bd, bw)}; print(nome, R[nome], flush=True)
S = pd.read_csv("/home/claude/rev/son/SCR.csv", parse_dates=["t"]); S["t"] = S.t - pd.Timedelta(hours=3)
S = S[(S.t >= "2007-06-01") & (S.t < "2008-06-01")][["t", "v25", "v50"]]; S, _ = pl.qc(S, ["v25", "v50"]); S = pl.prepara(S)
bd = S.t.dt.strftime("%Y-%m-%d").values; bw = (S.t.dt.isocalendar().year.astype(str) + "-" + S.t.dt.isocalendar().week.astype(str)).values; y = S.v50.values
m = np.zeros(len(S)); h = np.zeros(len(S)); tb = np.zeros(len(S))
for tr, te in pl.folds_mes(S):
    i = te.index.values; f = ["v25", "hs", "hc"]
    m[i] = fit_mlp(tr[f].values, tr[["v50"]].values, te[f].values)[:, 0]; h[i] = pl.analiticos(tr, te, ["v25"], "v50")["hora"]; tb[i] = tabela(tr, te, "v25", "v50")
R["N2"] = {"hora": ci2(h-y, m-y, bd, bw), "tabela": ci2(tb-y, m-y, bd, bw)}; print("N2", R["N2"], flush=True)
json.dump(R, open("/home/claude/tcc/v7/wk_cab.json", "w"), indent=1)
