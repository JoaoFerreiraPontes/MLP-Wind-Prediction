"""v9: robustez à escolha de hiperparâmetros. Refaz S2 e S4 (Mato Grande) com a configuração intermediária e com a pior
da busca em grade e compara com a linha de base tabular e o expoente calibrado (mesma validação)."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
from common import fit_mlp, block_ci; from comum6 import tabela; import pipeline as pl
t0 = time.time(); P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); D = pd.read_pickle("/home/claude/tcc/v3/D.pkl")
bd = D.t.dt.strftime("%m-%d").values; y = D.v200.values; R = {}
CFG = {"selecionada (128, 64), 1e-2": None, "intermediária (64, 32), 1e-2": ((64, 32), 1e-2), "pior (32, 16), 1e-3": ((32, 16), 1e-3)}
for s, lv in [("S2", ["v10", "v40"]), ("S4", ["v40", "v100"])]:
    Q = P3[s]; o = np.argsort(Q["idx"]); tg = Q["tg"]; j = tg.index("v200"); fh = [lv[1], f"d_{s}", "hs", "hc"]
    b = Q["calh"][o, j]; tb = np.zeros(len(D)); out = {}
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
        a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); tb[te.index.values] = tabela(tr, te, lv[1], "v200", (a(tr).values, a(te).values), nb=8)
    for nome, c in CFG.items():
        if c is None: p = Q["mlph"][o, j]
        else:
            p = np.zeros(len(D))
            for m in range(1, 13):
                te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
                p[te.index.values] = fit_mlp(tr[fh].values, tr[tg].values, te[fh].values, hidden=c[0], alpha=c[1])[:, j]
        rm = lambda q: float(np.sqrt(((q-y)**2).mean()))
        out[nome] = {"rmse200": rm(p), "red_tab": [100*(1-rm(p)/rm(tb))] + [100*x for x in block_ci(tb-y, p-y, bd)],
                     "red_calh": [100*(1-rm(p)/rm(b))] + [100*x for x in block_ci(b-y, p-y, bd)]}
        print(s, nome, round(time.time()-t0), out[nome], flush=True)
    out["tab_rmse"] = float(np.sqrt(((tb-y)**2).mean())); out["calh_rmse"] = float(np.sqrt(((b-y)**2).mean())); R[s] = out
json.dump(R, open("/home/claude/tcc/v9/hp9.json", "w"), indent=1)
