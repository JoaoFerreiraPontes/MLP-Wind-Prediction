"""v6, verificação: Cabauw (C3, C4, C5 com anemômetro no cubo) e SONDA (N2), com linha de base em tabela,
calibrada com expoente limitado, IC dos agregados, MLP sem potência (C5) e campanhas com meses cronológicos."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from common import fit_mlp, fit_gbm, block_ci; from comum6 import *
t0 = time.time(); R = {}; PARTE = sys.argv[1]
def ic(b, m, bl): return [float(100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean())))] + [100*x for x in block_ci(b, m, bl)]
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
blk = D.t.dt.strftime("%Y-%m-%d").values; refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25)
rpm = refL["rpm"][op]; ref = {q: refL[q][op] for q in ["Mamp", "Mtilt"]}; blo = blk[op]
R["n"] = {**nq, "avaliados": len(D), "operacao": int(op.sum())}
def carga(V):
    L = loads2.compute(V, zn=zn); L = {q: L[q][op] for q in ["Mamp", "Mtilt"]}
    o = {q: float(100*np.sqrt(((L[q]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for q in ["Mamp", "Mtilt"]}
    o["eq_tilt"] = eq_ci(L["Mtilt"], ref["Mtilt"], rpm, blo, 10/3); o["DEL_amp"] = eq_ci(2*L["Mamp"], 2*ref["Mamp"], rpm, blo, 10); return o, L
def calib_lim(tr, te, b, r, tg):
    te2 = te.copy(); a = np.clip(np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(pl.z_of(r)/pl.z_of(b)), -.5, 1.5)
    te2[b] = te[r]/(pl.z_of(r)/pl.z_of(b))**a; return pl._calib_hour(tr, te2, b, r, tg)
def roda(nome, lv, tg, best):
    P = pl.cenario(D, lv, tg); o = np.argsort(P["idx"]); P = {k: (v[o] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}
    tb = np.zeros((len(D), len(tg))); cl = np.zeros((len(D), len(tg)))
    for tr, te in pl.folds_mes(D):
        i = te.index.values; e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        for j, t in enumerate(tg):
            tb[i, j] = tabela(tr, te, lv[-1], t, e, nb=8 if e else 10)
            if e is not None: cl[i, j] = calib_lim(tr, te, lv[0], lv[1], t)
    P["tab"] = tb
    if len(lv) == 2: P["calh_lim"] = cl
    j = tg.index("v200"); y = D.v200.values; out = {}; LL = {}
    for k in [k for k in P if k not in ("idx", "tg")]:
        out[k] = {"rmse200": rm(P[k][:, j], y), "rmse200_rel": 100*rm(P[k][:, j], y)/y.mean()}
        if k in ("hora", "calh", "calh_lim", "tab", "mlph", "gbmh", "emp", "fix"):
            V = D[cols].values.copy()
            for jj, t in enumerate(tg): V[:, cols.index(t)] = P[k][:, jj]
            c, LL[k] = carga(V); out[k].update(c)
    for k in out:
        if k != "mlph": out[k]["red_v200"] = ic(P[k][:, j]-y, P["mlph"][:, j]-y, blk)
        if k in LL and k != "mlph": out[k]["red_tilt"] = ic(LL[k]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blo)
    R[nome] = out; print(nome, round(time.time()-t0), {k: (round(v["rmse200"], 3), round(v.get("Mtilt", 0), 1), [round(x, 1) for x in v.get("eq_tilt", [])], [round(x, 1) for x in v.get("red_v200", [])], [round(x, 1) for x in v.get("red_tilt", [])]) for k, v in out.items()}, flush=True)
if PARTE == "A3": roda("C3", ["v80"], ["v140", "v200"], "hora")
if PARTE == "A4": roda("C4", ["v40", "v80"], ["v140", "v200"], "calh")
if PARTE in ("A3", "A4"): json.dump(R, open(f"/home/claude/tcc/v6/res_cab6_{PARTE}.json", "w"), indent=1, default=float); sys.exit()
json.dump(R, open(f"/home/claude/tcc/v6/res_cab6_{PARTE}.json", "w"), indent=1, default=float)
# C5: aerogerador virtual, nacele = perfil medido interpolado a 110 m
rng = np.random.default_rng(2026); E = D.copy(); V = D[cols].values
E["vnac"] = loads2.profile(V, np.array([110.]), zn)[:, 0]*(1+0.02*rng.standard_normal(len(E))); E["Pscada"] = refL["Pot"]*(1+0.03*rng.standard_normal(len(E)))
UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads2.compute(np.full((1, len(zn)), u), zn=zn)["Pot"][0] for u in UG])
E["rewsP"] = np.interp(E.Pscada, PU, UG); E["razP"] = E.rewsP/E.vnac.clip(lower=.5)
TG = ["v40", "v80", "v140", "v200"]; F = ["vnac", "Pscada", "hs", "hc"]; F0 = ["vnac", "hs", "hc"]
pr = {k: np.zeros((len(E), 4)) for k in ["hora", "tab", "mlph", "mlph_semP"]}
for tr, te in pl.folds_mes(E):
    i = te.index.values
    for j, t in enumerate(TG):
        Lz = np.log(pl.z_of(t)/110); ah = tr.groupby("hr").apply(lambda g: np.log(g[t].mean()/g.vnac.mean())/Lz); pr["hora"][i, j] = te.vnac.values*(pl.z_of(t)/110)**te.hr.map(ah).values
        pr["tab"][i, j] = tabela(tr, te, "vnac", t, (tr.razP.values, te.razP.values), nb=8)
    pr["mlph"][i] = fit_mlp(tr[F].values, tr[TG].values, te[F].values); pr["mlph_semP"][i] = fit_mlp(tr[F0].values, tr[TG].values, te[F0].values)
y = D.v200.values; out = {}; LL = {}
for k, p in pr.items():
    V2 = D[cols].values.copy()
    for j, t in enumerate(TG): V2[:, cols.index(t)] = p[:, j]
    out[k], LL[k] = carga(V2); out[k]["rmse200"] = rm(p[:, 3], y); out[k]["rmse200_rel"] = 100*out[k]["rmse200"]/y.mean()
for k in ["hora", "tab", "mlph_semP"]:
    out[k]["red_v200"] = ic(pr[k][:, 3]-y, pr["mlph"][:, 3]-y, blk); out[k]["red_tilt"] = ic(LL[k]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blo)
R["C5"] = out; print("C5", round(time.time()-t0), {k: (round(v["rmse200"], 3), round(v["Mtilt"], 1), [round(x, 1) for x in v["eq_tilt"]], [round(x, 1) for x in v.get("red_v200", [])], [round(x, 1) for x in v.get("red_tilt", [])]) for k, v in out.items()}, flush=True)
json.dump(R, open(f"/home/claude/tcc/v6/res_cab6_{PARTE}.json", "w"), indent=1, default=float)
# campanhas com meses cronológicos
def campanha(E, lv, alvo, ks=(1, 3, 6)):
    E = E.copy(); E["ym"] = E.t.dt.to_period("M"); meses = sorted(E.ym.unique()); f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]
    if len(lv) == 2: E["_dv"] = E[lv[1]] - E[lv[0]]
    out = {}
    for k in ks:
        acc = {}
        for i0 in range(len(meses)):
            ms = [meses[(i0+i) % len(meses)] for i in range(k)]; tr = E[E.ym.isin(ms)]; te = E[~E.ym.isin(ms)]
            if i0 + k <= len(meses): lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1); te = te[(te.t < lo) | (te.t > hi)]
            else: continue   # janela não contígua no tempo: descartada
            yy = te[alvo].values; an = pl.analiticos(tr, te, lv, alvo); e = None
            if len(lv) == 2:
                a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
                acc.setdefault("calh_lim", []).append(rm(calib_lim(tr, te, lv[0], lv[1], alvo), yy))
            acc.setdefault("hora", []).append(rm(an["hora"], yy)); acc.setdefault("tab", []).append(rm(tabela(tr, te, lv[-1], alvo, e, nb=8 if e else 10), yy))
            acc.setdefault("mlph", []).append(rm(fit_mlp(tr[f].values, tr[[alvo]].values, te[f].values)[:, 0], yy))
        out[k] = {n: float(np.mean(v)) for n, v in acc.items()} | {"n_inicios": len(acc["hora"])}
        print("campanha", lv, k, out[k], flush=True)
    return out
R["camp_C3"] = campanha(D, ["v80"], "v200"); R["camp_C4"] = campanha(D, ["v40", "v80"], "v200")
json.dump(R, open(f"/home/claude/tcc/v6/res_cab6_{PARTE}.json", "w"), indent=1, default=float)
# SONDA N2
S = pd.read_csv("/home/claude/rev/son/SCR.csv", parse_dates=["t"]); S["t"] = S.t - pd.Timedelta(hours=3)
S = S[(S.t >= "2007-06-01") & (S.t < "2008-06-01")][["t", "v25", "v50"]]; S, nqs = pl.qc(S, ["v25", "v50"]); S = pl.prepara(S)
P = pl.cenario(S, ["v25"], ["v50"]); o = np.argsort(P["idx"]); P = {k: (v[o] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}
tb = np.zeros(len(S))
for tr, te in pl.folds_mes(S): tb[te.index.values] = tabela(tr, te, "v25", "v50")
P["tab"] = tb[:, None]; y = S.v50.values; bs = S.t.dt.strftime("%Y-%m-%d").values; out = {"n": {**nqs, "avaliados": len(S)}, "media25": float(S.v25.mean()), "media50": float(S.v50.mean())}
for k in [k for k in P if k not in ("idx", "tg")]:
    out[k] = {"rmse50": rm(P[k][:, 0], y), "rel": 100*rm(P[k][:, 0], y)/y.mean(), "v3": float(100*((P[k][:, 0]**3).mean()/(y**3).mean()-1))}
    if k != "mlph": out[k]["red"] = ic(P[k][:, 0]-y, P["mlph"][:, 0]-y, bs)
R["N2"] = out; print("N2", out, flush=True)
R["camp_N2"] = campanha(S, ["v25"], "v50")
json.dump(R, open(f"/home/claude/tcc/v6/res_cab6_{PARTE}.json", "w"), indent=1, default=float); print("fim", round(time.time()-t0))
