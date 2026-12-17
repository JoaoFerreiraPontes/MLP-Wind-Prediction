"""v10.3, Mato Grande: (1) MLP com 5 sementes em S3 e S4; (2) regressão linear com as mesmas entradas da MLP (S1–S4);
(3) previsões não físicas; (4) autocorrelação dos erros (justificativa dos blocos do bootstrap); (5) perturbações controladas do perfil (H3)."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
from common import fit_mlp, block_ci; from comum6 import tabela; import loads2
from sklearn.linear_model import LinearRegression
t0 = time.time(); R = {}
P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); D = pd.read_pickle("/home/claude/tcc/v3/D.pkl")
bd = D.t.dt.strftime("%m-%d").values; y = D.v200.values
CEN = {"S1": ["v10"], "S2": ["v10", "v40"], "S3": ["v100"], "S4": ["v40", "v100"]}
def split(m):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); return D[(D.t < lo) | (D.t > hi)], te
rm = lambda q: float(np.sqrt(((q-y)**2).mean()))
for s, lv in CEN.items():
    Q = P3[s]; o = np.argsort(Q["idx"]); tg = Q["tg"]; j = tg.index("v200")
    fh = [lv[-1]] + ([f"d_{s}"] if len(lv) == 2 else []) + ["hs", "hc"]
    lin = np.zeros(len(D)); tb = np.zeros(len(D)); seeds = {k: np.zeros(len(D)) for k in [1, 2, 3, 4]} if s in ("S3", "S4") else {}
    for m in range(1, 13):
        tr, te = split(m); i = te.index.values
        e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        tb[i] = tabela(tr, te, lv[-1], "v200", e, nb=8 if e else 10)
        lin[i] = LinearRegression().fit(tr[fh].values, tr[tg].values).predict(te[fh].values)[:, j]
        for k in seeds: seeds[k][i] = fit_mlp(tr[fh].values, tr[tg].values, te[fh].values, seed=k)[:, j]
    mlp = Q["mlph"][o, j]; best = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}[s]; an = Q[best][o, j]
    r = {"rmse": {"tab": rm(tb), "lin": rm(lin), "mlph": rm(mlp), best: rm(an)},
         "lin_vs_tab": [100*(1-rm(lin)/rm(tb))] + [100*x for x in block_ci(tb-y, lin-y, bd)],
         "mlp_vs_lin": [100*(1-rm(mlp)/rm(lin))] + [100*x for x in block_ci(lin-y, mlp-y, bd)],
         "min_pred": {k: float(np.min(Q[k][o])) for k in ["fix", "hora", "calh", "mlph", "gbmh"] if Q.get(k) is not None and np.ndim(Q[k]) == 2},
         "n_neg": {k: int((Q[k] < 0).sum()) for k in ["fix", "hora", "calh", "mlph", "gbmh"] if Q.get(k) is not None and np.ndim(Q[k]) == 2}}
    if seeds:
        g = [100*(1-rm(mlp)/rm(tb))] + [100*(1-rm(seeds[k])/rm(tb)) for k in seeds]
        r["sementes_red_tab"] = {"valores": g, "media": float(np.mean(g)), "dp": float(np.std(g, ddof=1)), "min": float(min(g)), "max": float(max(g))}
        ga = [100*(1-rm(mlp)/rm(an))] + [100*(1-rm(seeds[k])/rm(an)) for k in seeds]; r["sementes_red_analitica"] = {"media": float(np.mean(ga)), "min": float(min(ga)), "max": float(max(ga))}
    if s == "S4":
        e = pd.Series(mlp - y, index=D.t); d = (tb-y)**2 - (mlp-y)**2; ds = pd.Series(d, index=D.t).resample("1D").mean()
        lag = {"1h": 12, "6h": 72, "1d": 288, "3d": 864, "7d": 2016}
        r["acf_erro_mlp"] = {k: float(e.autocorr(v)) for k, v in lag.items()}
        r["acf_dif_perda_diaria"] = {f"{k}d": float(ds.autocorr(k)) for k in [1, 2, 3, 5, 7, 14]}
    R[s] = r; print(s, round(time.time()-t0), json.dumps(r)[:700], flush=True)
# perturbações controladas: erro relativo só nos níveis acima do cubo (160 e 200 m)
rng = np.random.default_rng(7); smp = np.sort(rng.choice(len(D), 20000, replace=False)); V0 = D[["v10", "v40", "v100", "v160", "v200"]].values[smp]
L0 = loads2.compute(V0); op = (L0["rews"] >= 3) & (L0["rews"] <= 25); w = L0["rpm"][op]
deq = lambda x, p: (np.sum(w*np.abs(x)**p)/np.sum(w))**(1/p)
pert = {}
for e in [-0.10, -0.05, -0.02, 0.02, 0.05, 0.10]:
    V = V0.copy(); V[:, 3:] *= (1+e); L = loads2.compute(V)
    pert[f"{100*e:+.0f}%"] = {"Mtilt_medio_%": float(100*(np.abs(L["Mtilt"][op]).mean()/np.abs(L0["Mtilt"][op]).mean()-1)), "Meq_%": float(100*(deq(L["Mtilt"][op], 10/3)/deq(L0["Mtilt"][op], 10/3)-1)),
                              "termo_dano_%": float(100*((deq(L["Mtilt"][op], 10/3)/deq(L0["Mtilt"][op], 10/3))**(10/3)-1)), "REWS_%": float(100*(L["rews"][op].mean()/L0["rews"][op].mean()-1))}
R["perturbacao_160_200"] = pert; print(pert, flush=True)
json.dump(R, open("/home/claude/tcc/v103/mg103.json", "w"), indent=1); print("fim", round(time.time()-t0))
