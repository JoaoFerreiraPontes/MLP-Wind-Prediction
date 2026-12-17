"""Análise de utilidade: erro em kN·m, R², erro em médias horárias/diárias/mensais e no equivalente mensal (Cabauw C3/C4)."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from common import fit_mlp; from comum6 import tabela, deq
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25)
OUT = {}
def roda(nome, lv, tg):
    P = {k: np.zeros((len(D), len(tg))) for k in ["fix", "hora", "tab", "mlph"]}
    f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]; E = D.copy()
    if len(lv) == 2: E["_dv"] = E[lv[1]] - E[lv[0]]
    for tr, te in pl.folds_mes(E):
        i = te.index.values; e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        for j, t in enumerate(tg):
            P["fix"][i, j] = te[lv[-1]].values*(pl.z_of(t)/pl.z_of(lv[-1]))**(1/7)
            P["hora"][i, j] = pl.analiticos(tr, te, lv, t)["hora"]
            P["tab"][i, j] = tabela(tr, te, lv[-1], t, e, nb=8 if e else 10)
        P["mlph"][i] = fit_mlp(tr[f].values, tr[tg].values, te[f].values)
    R = {}; y = D.v200.values; j = tg.index("v200")
    rt = refL["Mtilt"][op]; rpm = refL["rpm"][op]; T = D.t[op].reset_index(drop=True)
    R["ref"] = {"v200_media": float(y.mean()), "v200_dp": float(y.std()), "dv_media": float((y-D[lv[-1]].values).mean()), "dv_dp": float((y-D[lv[-1]].values).std()),
                "tilt_media": float(rt.mean()), "tilt_abs_media": float(np.abs(rt).mean()), "tilt_dp": float(rt.std()), "tilt_p95": float(np.percentile(rt, 95))}
    for k, p in P.items():
        V = D[cols].values.copy()
        for jj, t in enumerate(tg): V[:, cols.index(t)] = p[:, jj]
        L = loads2.compute(V, zn=zn); xt = L["Mtilt"][op]; e = xt - rt
        dv_hat = p[:, j] - D[lv[-1]].values; dv = y - D[lv[-1]].values
        r = {"rmse_v200": float(np.sqrt(((p[:, j]-y)**2).mean())), "vies_v200": float((p[:, j]-y).mean()),
             "R2_v200": float(1-((p[:, j]-y)**2).mean()/y.var()), "R2_dv": float(1-((dv_hat-dv)**2).mean()/dv.var()),
             "rmse_tilt_kNm": float(np.sqrt((e**2).mean())), "vies_tilt_kNm": float(e.mean()), "R2_tilt": float(1-(e**2).mean()/rt.var()),
             "corr_tilt": float(np.corrcoef(xt, rt)[0, 1])}
        df = pd.DataFrame({"t": T, "x": xt, "r": rt, "rpm": rpm})
        for nm, fr in [("hora", "1h"), ("dia", "1D"), ("semana", "7D")]:
            g = df.set_index("t").resample(fr)[["x", "r"]].mean().dropna(); ee = g.x-g.r
            r[f"R2_tilt_{nm}"] = float(1-(ee**2).mean()/g.r.var()); r[f"rmse_rel_tilt_{nm}"] = float(100*np.sqrt((ee**2).mean())/g.r.abs().mean())
        mm = df.groupby(df.t.dt.month).apply(lambda g: 100*(deq(g.x.values, g.rpm.values, 10/3)/deq(g.r.values, g.rpm.values, 10/3)-1))
        r["eq_mensal_desvios"] = [round(float(v), 1) for v in mm.values]
        R[k] = r
    OUT[nome] = R; print(nome, json.dumps(R), flush=True)
roda("C3", ["v80"], ["v140", "v200"]); roda("C4", ["v40", "v80"], ["v140", "v200"])
json.dump(OUT, open("/home/claude/tcc/v8/util_cab.json", "w"), indent=1)
