"""v10: linha da melhor formulação analítica (expoente dinâmico calibrado por hora, com expoente de teste limitado)
na análise por escala de tempo de Cabauw C4 (Tabela 4), com as mesmas definições de v8/util.py."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from comum6 import tabela, deq
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25)
def calib_lim(tr, te, b, r, tg):
    te2 = te.copy(); a = np.clip(np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(pl.z_of(r)/pl.z_of(b)), -.5, 1.5)
    te2[b] = te[r]/(pl.z_of(r)/pl.z_of(b))**a; return pl._calib_hour(tr, te2, b, r, tg)
lv, tg = ["v40", "v80"], ["v140", "v200"]; P = {k: np.zeros((len(D), 2)) for k in ["hora", "calh_lim"]}
for tr, te in pl.folds_mes(D):
    i = te.index.values
    for j, t in enumerate(tg):
        P["hora"][i, j] = pl.analiticos(tr, te, lv, t)["hora"]; P["calh_lim"][i, j] = calib_lim(tr, te, lv[0], lv[1], t)
y = D.v200.values; j = 1; rt = refL["Mtilt"][op]; rpm = refL["rpm"][op]; T = D.t[op].reset_index(drop=True); R = {"n": len(D), "n_op": int(op.sum()),
     "tilt_media": float(rt.mean()), "tilt_abs_media": float(np.abs(rt).mean())}
for k, p in P.items():
    V = D[cols].values.copy()
    for jj, t in enumerate(tg): V[:, cols.index(t)] = p[:, jj]
    L = loads2.compute(V, zn=zn); xt = L["Mtilt"][op]; e = xt - rt; dv_hat = p[:, j] - D.v80.values; dv = y - D.v80.values
    r = {"rmse_v200": float(np.sqrt(((p[:, j]-y)**2).mean())), "R2_v200": float(1-((p[:, j]-y)**2).mean()/y.var()), "R2_dv": float(1-((dv_hat-dv)**2).mean()/dv.var()),
         "rmse_tilt_kNm": float(np.sqrt((e**2).mean())), "rmse_tilt_pct_absmean": float(100*np.sqrt((e**2).mean())/np.abs(rt).mean()),
         "vies_tilt_kNm": float(e.mean()), "R2_tilt": float(1-(e**2).mean()/rt.var())}
    df = pd.DataFrame({"t": T, "x": xt, "r": rt, "rpm": rpm})
    for nm, fr in [("hora", "1h"), ("dia", "1D"), ("semana", "7D")]:
        g = df.set_index("t").resample(fr)[["x", "r"]].mean().dropna(); ee = g.x-g.r
        r[f"R2_tilt_{nm}"] = float(1-(ee**2).mean()/g.r.var()); r[f"rmse_rel_tilt_{nm}"] = float(100*np.sqrt((ee**2).mean())/g.r.abs().mean())
    mm = df.groupby(df.t.dt.month).apply(lambda g: 100*(deq(g.x.values, g.rpm.values, 10/3)/deq(g.r.values, g.rpm.values, 10/3)-1))
    r["eq_mensal_desvios"] = [round(float(v), 1) for v in mm.values]; r["eq_anual"] = float(100*(deq(xt, rpm, 10/3)/deq(rt, rpm, 10/3)-1)); R[k] = r
    print(k, r, flush=True)
mes = D.groupby(D.t.dt.month).size().to_dict(); R["registros_por_mes"] = {int(k): int(v) for k, v in mes.items()}
json.dump(R, open("/home/claude/tcc/v10/util10.json", "w"), indent=1)
