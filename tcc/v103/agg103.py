"""v10.3.1: análise por escala de tempo de Cabauw (C4) com os mesmos blocos da Tabela 4 (médias em janelas de 7 dias e meses),
comparando todas as janelas com as que têm pelo menos 80% dos registros de 10 min esperados."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from comum6 import deq
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
P = np.load("/home/claude/tcc/v103/pred_cabauw_C3C4.npz"); assert (P["t"] == D.t.values.astype("datetime64[m]")).all()
refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25); rt = refL["Mtilt"][op]; rpm = refL["rpm"][op]; T = D.t[op].reset_index(drop=True)
cnt7 = D.set_index("t").resample("7D").size(); cov7 = cnt7/1008
cntm = D.groupby(D.t.dt.month).size(); covm = {m: cntm[m]/(pd.Period(f"2025-{m:02d}").days_in_month*144) for m in cntm.index}
R = {"cobertura_mensal": {int(m): round(float(v), 3) for m, v in covm.items()}, "janelas_7d": int(len(cov7)), "janelas_7d_cob80": int((cov7 >= .8).sum())}
for k in ["fix", "hora", "calh_lim", "tab", "mlph_s42"]:
    V = D[cols].values.copy(); V[:, cols.index("v140")] = P[f"C4_{k}"][:, 0]; V[:, cols.index("v200")] = P[f"C4_{k}"][:, 1]
    xt = loads2.compute(V, zn=zn)["Mtilt"][op]; df = pd.DataFrame({"t": T, "x": xt, "r": rt, "rpm": rpm})
    g = df.set_index("t").resample("7D")[["x", "r"]].mean().dropna(); r = {}
    for lab, sel in [("todas", np.ones(len(g), bool)), ("cob80", (cov7.reindex(g.index) >= .8).values)]:
        h = g[sel]; e = h.x-h.r; r[f"R2_7d_{lab}"] = float(1-(e**2).mean()/h.r.var()); r[f"erro_7d_{lab}"] = float(100*np.sqrt((e**2).mean())/h.r.abs().mean())
    mm = df.groupby(df.t.dt.month).apply(lambda q: 100*(deq(q.x.values, q.rpm.values, 10/3)/deq(q.r.values, q.rpm.values, 10/3)-1))
    ok = [m for m in mm.index if covm[m] >= .8]
    r["eq_mes_todos"] = [round(float(mm.min()), 1), round(float(mm.max()), 1)]; r["eq_mes_cob80"] = [round(float(mm[ok].min()), 1), round(float(mm[ok].max()), 1)]; r["meses_cob80"] = [int(m) for m in ok]
    R[k] = r; print(k, r, flush=True)
json.dump(R, open("/home/claude/tcc/v103/agg103.json", "w"), indent=1); print(R["cobertura_mensal"], R["janelas_7d"], R["janelas_7d_cob80"])
