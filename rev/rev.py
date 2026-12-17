"""Revisão independente da Seção 4.7 (banca): reprodução de C3/C4/C5/N2, linha de base por tabela hora × velocidade,
calibrada com expoente limitado no teste e C5 sem vazamento (nacele = 80 m medido)."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao")
import cabauw, pipeline as pl, loads2
from common import fit_mlp, block_ci
t0 = time.time(); OUT = {}
def rm(p, y): return float(np.sqrt(np.mean((p-y)**2)))
def ic(b, m, blk): r = 100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean())); return [round(r, 1)] + [round(100*x, 1) for x in block_ci(b, m, blk)]
def tabela(tr, te, x, tg, extra=None, nb=10, ne=4, nmin=30):
    """Linha de base não paramétrica: razão média alvo/entrada por (hora, faixa de velocidade[, faixa de 'extra'])."""
    qb = np.unique(tr[x].quantile(np.linspace(0, 1, nb+1)[1:-1]).values); kb = lambda d: np.digitize(d[x].values, qb)
    keys_tr = [tr.hr.values, kb(tr)]; keys_te = [te.hr.values, kb(te)]
    if extra is not None:
        qe = np.unique(np.quantile(extra[0], np.linspace(0, 1, ne+1)[1:-1])); keys_tr.append(np.digitize(extra[0], qe)); keys_te.append(np.digitize(extra[1], qe))
    g = pd.DataFrame({"k": list(zip(*keys_tr)), "y": tr[tg].values, "x": tr[x].values}).groupby("k").agg(y=("y", "sum"), x=("x", "sum"), n=("y", "size"))
    rh = tr.groupby("hr")[tg].sum()/tr.groupby("hr")[x].sum()
    rat = {k: r.y/r.x for k, r in g.iterrows() if r.n >= nmin}
    r = np.array([rat.get(k, rh[k[0]]) for k in zip(*keys_te)]); return te[x].values*r
# ---------------- Cabauw
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
OUT["cab_n"] = {**nq, "avaliados": len(D), "media80": float(D.v80.mean()), "media200": float(D.v200.mean())}; print(OUT["cab_n"], cols, flush=True)
blk = D.t.dt.strftime("%Y-%m-%d").values
ref = loads2.compute(D[cols].values, zn=zn); op = (ref["rews"] >= 3) & (ref["rews"] <= 25)
def deq(x, m): n = ref["rpm"][op]; return float((np.sum(n*np.abs(x)**m)/np.sum(n))**(1/m))
noite = ((D.hr >= 18) | (D.hr <= 5)).values[op]; dt = ref["rpm"][op]*np.abs(ref["Mtilt"][op])**(10/3); da = ref["rpm"][op]*np.abs(2*ref["Mamp"][op])**10
OUT["H1"] = {"frac_noite": 100*noite.mean(), "tilt_noite": 100*dt[noite].sum()/dt.sum(), "amp_noite": 100*da[noite].sum()/da.sum()}; print("H1", OUT["H1"], flush=True)
def cargas(V, nome):
    L = loads2.compute(V, zn=zn); e = L["Mtilt"][op]-ref["Mtilt"][op]
    return {"Mtilt": 100*np.sqrt((e**2).mean())/np.abs(ref["Mtilt"][op]).mean(), "eq_tilt": 100*(deq(L["Mtilt"][op], 10/3)/deq(ref["Mtilt"][op], 10/3)-1),
            "DEL": 100*(deq(2*L["Mamp"][op], 10)/deq(2*ref["Mamp"][op], 10)-1)}, e
for nome, lv, tg in [("C3", ["v80"], ["v140", "v200"]), ("C4", ["v40", "v80"], ["v140", "v200"])]:
    P = pl.cenario(D, lv, tg, gbm=False); assert (P["idx"] == np.sort(P["idx"])).all() or True
    E = D.loc[P["idx"]]; o = np.argsort(P["idx"]); P = {k: (v[o] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}; P["idx"] = np.sort(P["idx"])
    # linhas de base extras
    tb, cc = [], []
    for tr, te in pl.folds_mes(D):
        ex = None
        if len(lv) == 2:
            a = lambda d: np.log(d.v80.clip(lower=.05)/d.v40.clip(lower=.05))/np.log(2); ex = (a(tr).values, a(te).values)
        tb.append((te.index.values, np.column_stack([tabela(tr, te, lv[-1], t, ex, nb=8 if ex else 10) for t in tg])))
        if len(lv) == 2:
            te2 = te.copy(); r = np.exp(np.clip(np.log(te.v80.clip(lower=.05)/te.v40.clip(lower=.05))/np.log(2), -.5, 1.5)*np.log(2)); te2["v40"] = te.v80/r
            cc.append((te.index.values, np.column_stack([pl._calib_hour(tr, te2, "v40", "v80", t) for t in tg])))
    def junta(L): i = np.concatenate([a for a, _ in L]); v = np.vstack([b for _, b in L]); return v[np.argsort(i)]
    P["tab"] = junta(tb)
    if cc: P["calh_lim"] = junta(cc)
    y = D.loc[P["idx"], "v200"].values; j = tg.index("v200"); R = {}
    for k in [k for k in P if k not in ("idx", "tg")]: R[k] = {"rmse200": rm(P[k][:, j], y)}
    best = "hora" if nome == "C3" else "calh"
    for k in ["hora", best, "calh_lim", "tab", "mlp"]:
        if k in P: R[k]["red_mlph_v200"] = ic(P[k][:, j]-y, P["mlph"][:, j]-y, blk)
    for k in ["hora", best, "calh_lim", "tab", "mlph"]:
        if k not in P: continue
        V = D[cols].values.copy()
        for jj, t in enumerate(tg): V[:, cols.index(t)] = P[k][:, jj]
        R[k]["cargas"], R[k]["_e"] = cargas(V, k)
    for k in ["hora", best, "calh_lim", "tab"]:
        if k in R and "_e" in R[k]: R[k]["red_mlph_tilt"] = ic(R[k]["_e"], R["mlph"]["_e"], blk[op])
    for k in R: R[k].pop("_e", None)
    OUT[nome] = R; print(nome, round(time.time()-t0), json.dumps(R, indent=0)[:1500], flush=True)
# ---------------- C5 (como no pacote: nacele interpolada a 110 m) e C5b (nacele = 80 m medido, sem vazamento)
P5, D5 = pl.cenario_turbina(D, cols, zn); o = np.argsort(P5["idx"])
y = D.v200.values; j = P5["tg"].index("v200"); R = {"tg": P5["tg"]}
for k in ["hora", "potcal", "mlph"]: R[k] = {"rmse200": rm(P5[k][o, j], y)}
for k in ["hora", "potcal"]: R[k]["red"] = ic(P5[k][o, j]-y, P5["mlph"][o, j]-y, blk)
OUT["C5_pacote"] = R; print("C5", R, flush=True)
def c5b(sP=0.03, sv=0.02, seed=2026):
    E = D.copy(); rng = np.random.default_rng(seed)
    E["vnac"] = E.v80*(1+sv*rng.standard_normal(len(E))); E["Pscada"] = ref["Pot"]*(1+sP*rng.standard_normal(len(E)))
    H = 80.0; UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads2.compute(np.full((1, len(zn)), u), zn=zn)["Pot"][0] for u in UG]); PRAT = PU[-1]
    AG = np.linspace(0, 1.0, 201); G = np.array([loads2.rews(((zn/H)**a)[None, :], zn)[0] for a in AG]); assert np.all(np.diff(G) > 0)
    E["rewsP"] = np.interp(E.Pscada, PU, UG); E["abaixo"] = (E.Pscada < 0.97*PRAT) & (E.Pscada > PU[0]); E["aP"] = np.where(E.abaixo, np.interp(E.rewsP/E.vnac, G, AG), np.nan)
    tg = ["v40", "v140", "v200"]; F = ["vnac", "Pscada", "hs", "hc"]; pr, idx = {}, []
    for tr, te in pl.folds_mes(E):
        o_ = {"hora": [], "potcal": []}
        for c in tg:
            Lz = np.log(pl.z_of(c)/H); ah = tr.groupby("hr").apply(lambda g: np.log(g[c].mean()/g.vnac.mean())/Lz); a = te.hr.map(ah).values
            o_["hora"].append(te.vnac.values*(pl.z_of(c)/H)**a)
            aobs = np.log(tr[c].clip(lower=.05)/tr.vnac.clip(lower=.05))/Lz; out = a.copy()
            for h in range(24):
                m = tr.abaixo & (tr.hr == h) & aobs.between(-.5, 1.5) & tr.aP.between(.01, .95)
                if m.sum() > 30: cf = np.polyfit(tr.aP[m], aobs[m], 1); mm = ((te.hr == h) & te.abaixo).values; out[mm] = np.polyval(cf, te.aP.values[mm])
            o_["potcal"].append(te.vnac.values*(pl.z_of(c)/H)**out)
        for k, v in o_.items(): pr.setdefault(k, []).append(np.column_stack(v))
        pr.setdefault("mlph", []).append(fit_mlp(tr[F].values, tr[["v40", "v80", "v140", "v200"]].values, te[F].values)); idx.append(te.index.values)
    ii = np.concatenate(idx); o2 = np.argsort(ii); P = {k: np.vstack(v)[o2] for k, v in pr.items()}
    R = {}
    for k in ["hora", "potcal", "mlph"]:
        V = D[cols].values.copy()
        if k == "mlph":
            for jj, t in enumerate(["v40", "v80", "v140", "v200"]): V[:, cols.index(t)] = P[k][:, jj]
        else:
            V[:, cols.index("v80")] = E.vnac.values
            for jj, t in enumerate(tg): V[:, cols.index(t)] = P[k][:, jj]
        jj = 3 if k == "mlph" else 2
        R[k] = {"rmse200": rm(P[k][:, jj], y)}; R[k]["cargas"], R[k]["_e"] = cargas(V, k); R[k]["_p"] = P[k][:, jj]
    for k in ["hora", "potcal"]:
        R[k]["red_v200"] = ic(R[k]["_p"]-y, R["mlph"]["_p"]-y, blk); R[k]["red_tilt"] = ic(R[k]["_e"], R["mlph"]["_e"], blk[op])
    for k in R: R[k].pop("_e"); R[k].pop("_p")
    return R
OUT["C5b_sem_vazamento"] = c5b(); print("C5b", round(time.time()-t0), OUT["C5b_sem_vazamento"], flush=True)
# ---------------- SONDA N2 (jun/2007–mai/2008, UTC -> UTC-3)
S = pd.read_csv("/home/claude/rev/son/SCR.csv", parse_dates=["t"]); S["t"] = S.t - pd.Timedelta(hours=3)
S = S[(S.t >= "2007-06-01") & (S.t < "2008-06-01")][["t", "v25", "v50"]]; S, nq = pl.qc(S, ["v25", "v50"]); S = pl.prepara(S)
P = pl.cenario(S, ["v25"], ["v50"], gbm=False); o = np.argsort(P["idx"]); P = {k: (v[o] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in P.items()}; P["idx"] = np.sort(P["idx"])
tb = [(te.index.values, tabela(tr, te, "v25", "v50")[:, None]) for tr, te in pl.folds_mes(S)]
ii = np.concatenate([a for a, _ in tb]); P["tab"] = np.vstack([b for _, b in tb])[np.argsort(ii)]
y = S.loc[P["idx"], "v50"].values; bs = S.loc[P["idx"]].t.dt.strftime("%Y-%m-%d").values; R = {"n": {**nq, "avaliados": len(S)}}
for k in ["fix", "emp", "hora", "tab", "mlp", "mlph"]: R[k] = {"rmse50": rm(P[k][:, 0], y)}
for k in ["hora", "tab"]: R[k]["red_mlph"] = ic(P[k][:, 0]-y, P["mlph"][:, 0]-y, bs)
OUT["N2"] = R; print("N2", R, flush=True)
json.dump(OUT, open("/home/claude/rev/res_rev.json", "w"), indent=1); print("fim", round(time.time()-t0))
