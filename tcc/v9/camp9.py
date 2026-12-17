"""v9, Mato Grande: campanhas de 1, 3 e 6 meses só com janelas contíguas (como em Cabauw e na SONDA), com o expoente
por hora, o calibrado com expoente limitado, a linha de base tabular e a MLP com hora em S2, S4 e S5; vitórias da MLP."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v9"); from comum9 import *
import pipeline as pl; from common import fit_mlp; from comum6 import tabela
t0 = time.time(); R = {}; Z = lambda c: float(c[1:])
def calib_lim(tr, te, b, r, tg):
    te2 = te.copy(); a = np.clip(np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(Z(r)/Z(b)), -.5, 1.5)
    te2[b] = te[r]/(Z(r)/Z(b))**a; return pl._calib_hour(tr, te2, b, r, tg)
def rm(p, y): return float(np.sqrt(((p-y)**2).mean()))
D, LV, UG, PU, v110 = mato_grande(); E5 = monta_s5(D, UG, PU, v110)
CEN = {"S2": (["v10", "v40"], None), "S4": (["v40", "v100"], None), "S5": (None, ["vnac", "Pscada", "hs", "hc"])}
for s, (lv, F5) in CEN.items():
    E = (E5 if s == "S5" else D).copy(); out = {}
    if lv: E["_dv"] = E[lv[1]] - E[lv[0]]; f = [lv[1], "_dv", "hs", "hc"]
    else: f = F5
    for k in (1, 3, 6):
        acc = {}
        for st in range(1, 14-k):
            ms = list(range(st, st+k)); tr = E[E.mes.isin(ms)]; te = E[~E.mes.isin(ms)]
            lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1); te = te[(te.t < lo) | (te.t > hi)]; y = te.v200.values; r = {}
            if lv:
                a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
                r["hora"] = rm(pl.analiticos(tr, te, lv, "v200")["hora"], y); r["calh_lim"] = rm(calib_lim(tr, te, lv[0], lv[1], "v200"), y)
                r["tab"] = rm(tabela(tr, te, lv[1], "v200", e, nb=8), y)
            else:
                ah = tr.groupby("hr").apply(lambda g: np.log(g.v200.mean()/g.vnac.mean())/np.log(200/110)); r["hora"] = rm(te.vnac.values*(200/110)**te.hr.map(ah).values, y)
                r["tab"] = rm(tabela(tr, te, "vnac", "v200", (tr.razP.values, te.razP.values), nb=8), y)
            r["mlph"] = rm(fit_mlp(tr[f].values, tr[["v200"]].values, te[f].values)[:, 0], y)
            r["vitoria"] = float(r["mlph"] < min(v for kk, v in r.items() if kk != "mlph"))
            for kk, v in r.items(): acc.setdefault(kk, []).append(v)
        out[k] = {n: float(np.mean(v)) for n, v in acc.items()} | {"n_inicios": len(acc["mlph"]), "vitorias": int(sum(acc["vitoria"]))}
        print(s, k, round(time.time()-t0), out[k], flush=True)
    R[s] = out; json.dump(R, open("/home/claude/tcc/v9/camp9.json", "w"), indent=1)
