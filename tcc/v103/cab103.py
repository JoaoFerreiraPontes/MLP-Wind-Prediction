"""v10.3, Cabauw C3/C4: (1) previsões salvas (pacote); (2) regressão linear com as mesmas entradas da MLP;
(3) MLP com 5 sementes; (4) agregações semanais/mensais exigindo >= 80% de cobertura de registros; (5) previsões não físicas."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from common import fit_mlp, block_ci; from comum6 import tabela, deq
from sklearn.linear_model import LinearRegression
t0 = time.time(); R = {}
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
bd = D.t.dt.strftime("%Y-%m-%d").values
refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25); rpm = refL["rpm"][op]; rt = refL["Mtilt"][op]; T = D.t[op].reset_index(drop=True)
def calib_lim(tr, te, b, r, tg):
    te2 = te.copy(); a = np.clip(np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(pl.z_of(r)/pl.z_of(b)), -.5, 1.5)
    te2[b] = te[r]/(pl.z_of(r)/pl.z_of(b))**a; return pl._calib_hour(tr, te2, b, r, tg)
SEM = [42, 1, 2, 3, 4]; SAVE = {}
# cobertura: registros válidos / esperados (10 min) por semana ISO e por mês
cnt_m = D.groupby(D.t.dt.month).size(); dias = pd.Series({m: pd.Period(f"2025-{m:02d}").days_in_month for m in range(1, 13)})
cov_m = (cnt_m/(dias*144)).to_dict(); iso = D.t.dt.isocalendar(); wk = (iso.year.astype(str)+"-"+iso.week.astype(str).str.zfill(2))
cov_w = (D.groupby(wk.values).size()/1008).to_dict(); R["cobertura_mensal"] = {int(k): float(v) for k, v in cov_m.items()}
for nome, lv in [("C3", ["v80"]), ("C4", ["v40", "v80"])]:
    tg = ["v140", "v200"]; E = D.copy(); f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]
    if len(lv) == 2: E["_dv"] = E[lv[1]] - E[lv[0]]
    P = {k: np.zeros((len(E), 2)) for k in ["fix", "hora", "tab", "lin"] + [f"mlph_s{s}" for s in SEM] + (["calh_lim"] if len(lv) == 2 else [])}
    for tr, te in pl.folds_mes(E):
        i = te.index.values; e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        for j, t in enumerate(tg):
            P["hora"][i, j] = pl.analiticos(tr, te, lv, t)["hora"]; P["fix"][i, j] = te[lv[-1]].values*(pl.z_of(t)/pl.z_of(lv[-1]))**(1/7)
            P["tab"][i, j] = tabela(tr, te, lv[-1], t, e, nb=8 if e else 10)
            if e is not None: P["calh_lim"][i, j] = calib_lim(tr, te, lv[0], lv[1], t)
        P["lin"][i] = LinearRegression().fit(tr[f].values, tr[tg].values).predict(te[f].values)
        for s in SEM: P[f"mlph_s{s}"][i] = fit_mlp(tr[f].values, tr[tg].values, te[f].values, seed=s)
        print(nome, te.mes.iloc[0], round(time.time()-t0), flush=True)
    y = E.v200.values; rm = lambda p: float(np.sqrt(((p[:, 1]-y)**2).mean())); o = {"rmse200": {k: rm(p) for k, p in P.items()}}
    o["red_vs_tab"] = {k: [100*(1-rm(P[k])/rm(P["tab"]))] + [100*x for x in block_ci(P["tab"][:, 1]-y, P[k][:, 1]-y, bd)] for k in P if k.startswith("mlph") or k == "lin"}
    g = [o["red_vs_tab"][f"mlph_s{s}"][0] for s in SEM]; o["sementes_red_tab"] = {"media": float(np.mean(g)), "dp": float(np.std(g, ddof=1)), "min": float(min(g)), "max": float(max(g))}
    o["min_pred"] = {k: float(p.min()) for k, p in P.items()}; o["n_neg"] = {k: int((p < 0).sum()) for k, p in P.items()}
    if nome == "C4":
        cov_ok_w = np.array([cov_w[w] >= .8 for w in wk.values[op]]); cov_ok_m = np.array([cov_m[m] >= .8 for m in T.dt.month.values])
        agg = {}
        for k in ["fix", "hora", "calh_lim", "tab", "mlph_s42"]:
            V = E[cols].values.copy(); V[:, cols.index("v140")] = P[k][:, 0]; V[:, cols.index("v200")] = P[k][:, 1]
            xt = loads2.compute(V, zn=zn)["Mtilt"][op]; df = pd.DataFrame({"t": T, "x": xt, "r": rt, "rpm": rpm, "w": wk.values[op]})
            r = {}
            for lab, sel in [("todas", np.ones(len(df), bool)), ("cob80", cov_ok_w)]:
                g = df[sel].groupby("w")[["x", "r"]].mean(); ee = g.x-g.r
                r[f"R2_sem_{lab}"] = float(1-(ee**2).mean()/g.r.var()); r[f"erro_sem_{lab}"] = float(100*np.sqrt((ee**2).mean())/g.r.abs().mean()); r[f"n_sem_{lab}"] = int(len(g))
            for lab, sel in [("todos", np.ones(len(df), bool)), ("cob80", cov_ok_m)]:
                mm = df[sel].groupby(df[sel].t.dt.month).apply(lambda q: 100*(deq(q.x.values, q.rpm.values, 10/3)/deq(q.r.values, q.rpm.values, 10/3)-1))
                r[f"eq_mes_{lab}"] = [round(float(v), 1) for v in mm.values]; r[f"meses_{lab}"] = [int(m) for m in mm.index]
            agg[k] = r; print(k, r, flush=True)
        o["agregacao_cobertura"] = agg
    R[nome] = o; SAVE.update({f"{nome}_{k}": p.astype(np.float32) for k, p in P.items()})
    print(nome, json.dumps({k: o[k] for k in ["rmse200", "sementes_red_tab"]}), flush=True)
np.savez_compressed("/home/claude/tcc/v103/pred_cabauw_C3C4.npz", t=D.t.values.astype("datetime64[m]"), **SAVE)
json.dump(R, open("/home/claude/tcc/v103/cab103.json", "w"), indent=1, default=float); print("fim", round(time.time()-t0))
