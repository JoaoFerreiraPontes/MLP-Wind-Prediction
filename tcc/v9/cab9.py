"""v9, Cabauw: (1) IC diários e semanais com a MESMA MLP multissaída do Cap. 4, incluindo o expoente calibrado limitado;
(2) sensor virtual direto em C4; (3) fração noturna com elevação solar; (4) sensibilidade ao critério de Tukey (C4).
Uso: python3 cab9.py [principal|semtukey]"""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6")
import cabauw, pipeline as pl, loads2; from common import fit_mlp, block_ci; from comum6 import tabela, deq, eq_ci
MODO = sys.argv[1]; t0 = time.time(); R = {"modo": MODO}
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
if MODO == "principal": D, nq = pl.qc(D, cols)
else:
    n0 = len(D); D = D.dropna(subset=cols)
    for c in cols: D = D[D[c].between(0, 50)]
    D = D.reset_index(drop=True); nq = {"bruto": n0, "apos_qc": len(D)}
D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols]); R["n"] = len(D)
bd = D.t.dt.strftime("%Y-%m-%d").values; iso = D.t.dt.isocalendar(); bw = (iso.year.astype(str) + "-" + iso.week.astype(str)).values
refL = loads2.compute(D[cols].values, zn=zn); op = (refL["rews"] >= 3) & (refL["rews"] <= 25)
rpm = refL["rpm"][op]; ref = {q: refL[q][op] for q in ["Mamp", "Mtilt"]}; bdo, bwo = bd[op], bw[op]
def ic2(b, m, b1, b2): return {"red": float(100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean()))), "dia": [100*x for x in block_ci(b, m, b1)], "sem": [100*x for x in block_ci(b, m, b2)]}
def calib_lim(tr, te, b, r, tg):
    te2 = te.copy(); a = np.clip(np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(pl.z_of(r)/pl.z_of(b)), -.5, 1.5)
    te2[b] = te[r]/(pl.z_of(r)/pl.z_of(b))**a; return pl._calib_hour(tr, te2, b, r, tg)
def roda(nome, lv, tg, direto=False):
    E = D.copy(); f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]
    if len(lv) == 2: E["_dv"] = E[lv[1]] - E[lv[0]]
    P = {k: np.zeros((len(E), len(tg))) for k in ["fix", "hora", "tab", "mlph"] + (["calh", "calh_lim"] if len(lv) == 2 else [])}
    dr = np.zeros(len(E)); Lop = pd.Series(op)
    for tr, te in pl.folds_mes(E):
        i = te.index.values; e = None
        if len(lv) == 2: a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        for j, t in enumerate(tg):
            an = pl.analiticos(tr, te, lv, t); P["hora"][i, j] = an["hora"]
            P["fix"][i, j] = te[lv[-1]].values*(pl.z_of(t)/pl.z_of(lv[-1]))**(1/7)
            P["tab"][i, j] = tabela(tr, te, lv[-1], t, e, nb=8 if e else 10)
            if e is not None: P["calh"][i, j] = an["calh"]; P["calh_lim"][i, j] = calib_lim(tr, te, lv[0], lv[1], t)
        P["mlph"][i] = fit_mlp(tr[f].values, tr[tg].values, te[f].values)
        if direto:
            ko = op[tr.index.values]; Y = refL["Mtilt"][tr.index.values][ko]; mu, sd = Y.mean(), Y.std()
            dr[i] = fit_mlp(tr[f].values[ko], ((Y-mu)/sd)[:, None], te[f].values)[:, 0]*sd + mu
    j = tg.index("v200"); y = E.v200.values; out = {}; LT = {}
    for k, p in P.items():
        V = E[cols].values.copy()
        for jj, t in enumerate(tg): V[:, cols.index(t)] = p[:, jj]
        L = loads2.compute(V, zn=zn); LT[k] = L["Mtilt"][op]
        out[k] = {"rmse200": float(np.sqrt(((p[:, j]-y)**2).mean())), "Mtilt": float(100*np.sqrt(((LT[k]-ref["Mtilt"])**2).mean())/np.abs(ref["Mtilt"]).mean()),
                  "eq_tilt": eq_ci(LT[k], ref["Mtilt"], rpm, bdo, 10/3)}
    for k in P:
        if k == "mlph": continue
        out[k]["red_v200"] = ic2(P[k][:, j]-y, P["mlph"][:, j]-y, bd, bw)
        out[k]["red_tilt"] = ic2(LT[k]-ref["Mtilt"], LT["mlph"]-ref["Mtilt"], bdo, bwo)
    if direto:
        d = dr[op]; out["direto"] = {"Mtilt": float(100*np.sqrt(((d-ref["Mtilt"])**2).mean())/np.abs(ref["Mtilt"]).mean()), "eq_tilt": eq_ci(d, ref["Mtilt"], rpm, bdo, 10/3),
                                     "red_tilt_vs_duas_etapas": ic2(LT["mlph"]-ref["Mtilt"], d-ref["Mtilt"], bdo, bwo)}
    R[nome] = out; print(nome, round(time.time()-t0), json.dumps({k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in out.items()}), flush=True)
if MODO == "principal":
    # fração noturna: janela fixa 18–5 h e sol abaixo do horizonte (hora solar; lat. 51,97 N)
    doy = D.t.dt.dayofyear.values; h = (D.t.dt.hour + D.t.dt.minute/60).values; lat = np.radians(51.97)
    dec = np.radians(23.44)*np.sin(2*np.pi*(284+doy)/365); H = np.radians(15*(h-12))
    el = np.degrees(np.arcsin(np.sin(lat)*np.sin(dec) + np.cos(lat)*np.cos(dec)*np.cos(H)))[op]
    fixa = ((h >= 18) | (h < 6))[op]; sol = el < 0
    wt = rpm*np.abs(ref["Mtilt"])**(10/3); wa = rpm*np.abs(ref["Mamp"])**10
    R["noite"] = {k: {"tempo": float(m.mean()), "mancal": float(wt[m].sum()/wt.sum()), "dano1P": float(wa[m].sum()/wa.sum())} for k, m in [("fixa_18_5", fixa), ("sol_abaixo", sol)]}
    print("noite", R["noite"], flush=True)
    roda("C3", ["v80"], ["v140", "v200"]); roda("C4", ["v40", "v80"], ["v140", "v200"], direto=True)
else:
    roda("C4", ["v40", "v80"], ["v140", "v200"])
json.dump(R, open(f"/home/claude/tcc/v9/cab9_{MODO}.json", "w"), indent=1, default=float)
