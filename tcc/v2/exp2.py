"""v2: sensibilidade à altura de medição (cenários de instrumentação) e à duração da campanha no nível-alvo."""
import json, time, numpy as np, pandas as pd
from common import *
D = load_rn(); t0 = time.time()
Z = {"v10":10, "v40":40, "v100":100, "v160":160, "v200":200}
SC = {  # nome: (níveis medidos, alvos)
 "S1": (["v10"], ["v100","v160","v200"]),
 "S2": (["v10","v40"], ["v100","v160","v200"]),
 "S3": (["v100"], ["v160","v200"]),
 "S4": (["v40","v100"], ["v160","v200"]),
}
def feats(lv, hora):
    f = [lv[-1]] + ([f"d_{lv[0]}_{lv[1]}"] if len(lv) == 2 else [])
    return f + (["hs","hc"] if hora else [])
for lv, _ in SC.values():
    if len(lv) == 2: D[f"d_{lv[0]}_{lv[1]}"] = D[lv[1]] - D[lv[0]]

def analytic(tr, te, lv, tg):
    r = lv[-1]; zr, zt = Z[r], Z[tg]; L = np.log(zt/zr); out = {}
    out["LP α = 1/7"] = te[r].values * (zt/zr)**(1/7)
    ae = np.log(tr[tg].mean()/tr[r].mean())/L; out["LP α empírico"] = te[r].values*(zt/zr)**ae
    ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g[r].mean())/L)
    out["LP α por hora"] = te[r].values*(zt/zr)**te.hr.map(ah).values
    if len(lv) == 2:
        b = lv[0]; Lm = np.log(Z[r]/Z[b])
        am_tr = np.log(tr[r].clip(lower=.05)/tr[b].clip(lower=.05))/Lm; am_te = np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/Lm
        out["LP α dinâmico"] = te[r].values*(zt/zr)**am_te.values
        aup = np.log(tr[tg].clip(lower=.05)/tr[r].clip(lower=.05))/L
        ok = am_tr.between(-.5, 1.5) & aup.between(-.5, 1.5)
        cf = np.polyfit(am_tr[ok], aup[ok], 1)
        out["LP α dinâmico calibrado"] = te[r].values*(zt/zr)**np.polyval(cf, am_te.values)
    return out

# ---------- (1) validação deixando um mês de fora, por cenário ----------
RES = {}; CI = {}
for s, (lv, tgs) in SC.items():
    P = {tg: {} for tg in tgs}; idx = []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1)
        tr = D[(D.t < lo) | (D.t > hi)]
        for tg in tgs:
            for k, v in analytic(tr, te, lv, tg).items(): P[tg].setdefault(k, []).append(v)
        for hora in [False, True]:
            f = feats(lv, hora); nm = "MLP" + (" + hora" if hora else "")
            p = fit_mlp(tr[f].values, tr[tgs].values, te[f].values)
            for j, tg in enumerate(tgs): P[tg].setdefault(nm, []).append(p[:, j])
            if hora:
                p = fit_gbm(tr[f].values, tr[tgs].values, te[f].values)
                for j, tg in enumerate(tgs): P[tg].setdefault("GBM + hora", []).append(p[:, j])
        idx.append(te.index.values)
    idx = np.concatenate(idx); E = D.loc[idx]; blk = E.t.dt.strftime("%m-%d").values
    RES[s] = {}; CI[s] = {}
    for tg in tgs:
        y = E[tg].values; RES[s][tg] = {}
        for k in P[tg]:
            P[tg][k] = np.concatenate(P[tg][k]); RES[s][tg][k] = metrics(P[tg][k], y)
            RES[s][tg][k]["RMSE_rel"] = 100*RES[s][tg][k]["RMSE"]/y.mean()
        an = {k: v["RMSE"] for k, v in RES[s][tg].items() if k.startswith("LP")}
        best = min(an, key=an.get)
        CI[s][tg] = {"melhor_analitico": best,
                     "MLP vs melhor": block_ci(P[tg][best]-y, P[tg]["MLP"]-y, blk),
                     "MLP+hora vs melhor": block_ci(P[tg][best]-y, P[tg]["MLP + hora"]-y, blk)}
    print(s, round(time.time()-t0), "s", {tg: {k: round(v["RMSE"],3) for k, v in RES[s][tg].items()} for tg in tgs}, flush=True)

# ---------- (2) campanha curta no nível-alvo (k meses consecutivos de treino) ----------
CAMP = {}
for s in ["S2", "S4"]:
    lv, tgs = SC[s]; tg = "v200"; CAMP[s] = {}
    for k in [1, 3, 6]:
        acc = {}
        for st in range(1, 13):
            ms = [((st-1+i) % 12)+1 for i in range(k)]
            tr = D[D.mes.isin(ms)]
            # exclui 1 dia de cada lado do período de treino
            te = D[~D.mes.isin(ms)]
            lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1)
            if k < 12 and not (st + k - 1 > 12): te = te[(te.t < lo) | (te.t > hi)]
            y = te[tg].values
            out = analytic(tr, te, lv, tg)
            out["MLP"] = fit_mlp(tr[feats(lv, False)].values, tr[tgs].values, te[feats(lv, False)].values)[:, tgs.index(tg)]
            out["MLP + hora"] = fit_mlp(tr[feats(lv, True)].values, tr[tgs].values, te[feats(lv, True)].values)[:, tgs.index(tg)]
            for nm, p in out.items(): acc.setdefault(nm, []).append(float(np.sqrt(((p-y)**2).mean())))
        CAMP[s][k] = {nm: {"media": float(np.mean(v)), "min": float(np.min(v)), "max": float(np.max(v)),
                           "vitorias_MLP": None} for nm, v in acc.items()}
        best_an = [min(acc[n][i] for n in acc if n.startswith("LP")) for i in range(12)]
        for nm in ["MLP", "MLP + hora"]:
            CAMP[s][k][nm]["vitorias_MLP"] = int(sum(acc[nm][i] < best_an[i] for i in range(12)))
        print(s, k, round(time.time()-t0), "s", {n: round(v["media"],3) for n, v in CAMP[s][k].items()}, flush=True)

# ---------- (3) estatísticas descritivas por altura ----------
DESC = {c: {"media": float(D[c].mean()), "dp": float(D[c].std())} for c in Z}
night = (D.hr >= 18) | (D.hr <= 5); day = D.hr.between(9, 15)
def a(z1, z2, m): return float(np.log(D.loc[m, z2].mean()/D.loc[m, z1].mean())/np.log(Z[z2]/Z[z1]))
ALF = {f"{z1}-{z2}": {"dia": a(z1, z2, day), "noite": a(z1, z2, night), "total": a(z1, z2, D.index == D.index)}
       for z1, z2 in [("v10","v40"), ("v40","v100"), ("v100","v160"), ("v160","v200"), ("v100","v200")]}
json.dump({"lomo": RES, "ic": CI, "campanha": CAMP, "desc": DESC, "alfa_camadas": ALF}, open("res_v2.json", "w"), indent=1, ensure_ascii=False)
print("fim", round(time.time()-t0), "s")
