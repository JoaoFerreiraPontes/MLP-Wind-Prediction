"""v6, Mato Grande: (A) linha de base em tabela e calibrada com expoente limitado em S1–S4, com cargas e IC dos agregados;
(B) S5 com anemômetro no cubo (110 m): hora, tabela, MLP com e sem potência, cargas, sensor direto, campanha e ruído."""
import sys, json, time, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v3", "/home/claude/tcc/v5", "/home/claude/tcc/v6"]: sys.path.insert(0, p)
from common import fit_mlp, block_ci; import loads, loads2; from comum6 import *
t0 = time.time(); R = {}
D = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl").reset_index(drop=True); P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item()
LV = ["v10", "v40", "v100", "v160", "v200"]; ZN = np.array([10, 40, 100, 160, 200.]); Z = {c: float(c[1:]) for c in LV}
op = D.L_rews.between(3, 25).values; rpm = D.L_rpm.values[op]; ref = {q: D["L_"+q].values[op] for q in ["Mamp", "Mtilt"]}
blk = D.t.dt.strftime("%m-%d").values; blo = blk[op]
def folds(E):
    for m in range(1, 13):
        te = E[E.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); yield E[(E.t < lo) | (E.t > hi)], te
def carga(V):
    L = loads.compute(V[op]); o = {q: float(100*np.sqrt(((L[q]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for q in ["Mamp", "Mtilt"]}
    o["eq_tilt"] = eq_ci(L["Mtilt"], ref["Mtilt"], rpm, blo, 10/3); o["DEL_amp"] = eq_ci(2*L["Mamp"], 2*ref["Mamp"], rpm, blo, 10); return o, L
def ic(b, m, bl): return [float(100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean())))] + [100*x for x in block_ci(b, m, bl)]
def calib_lim(tr, te, b, r, tg):
    zb, zr, zt = Z[b], Z[r], Z[tg]; Lm, L = np.log(zr/zb), np.log(zt/zr); am = lambda d: np.log(d[r].clip(lower=.05)/d[b].clip(lower=.05))/Lm
    aup = np.log(tr[tg].clip(lower=.05)/tr[r].clip(lower=.05))/L; amt = am(tr); ok = amt.between(-.5, 1.5) & aup.between(-.5, 1.5)
    a_te = np.clip(am(te).values, -.5, 1.5); out = np.empty(len(te))
    for h in range(24):
        m = ok & (tr.hr == h); cf = np.polyfit(amt[m], aup[m], 1); mm = (te.hr == h).values; out[mm] = np.polyval(cf, a_te[mm])
    return te[r].values*(zt/zr)**out
# ---------------- (A) S1–S4
CEN = {"S1": (["v10"], None), "S2": (["v10", "v40"], ("v10", "v40")), "S3": (["v100"], None), "S4": (["v40", "v100"], ("v40", "v100"))}
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
for s, (lv, ex) in CEN.items():
    Q = P3[s]; tg = Q["tg"]; idx = Q["idx"]; o = np.argsort(idx)
    pr = {k: Q[k][o] for k in [BEST[s], "mlph"]}; x = lv[-1]
    tb = np.zeros((len(D), len(tg))); cl = np.zeros((len(D), len(tg)))
    for tr, te in folds(D):
        e = None
        if ex: a = lambda d: np.log(d[ex[1]].clip(lower=.05)/d[ex[0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        i = te.index.values
        for j, t in enumerate(tg):
            tb[i, j] = tabela(tr, te, x, t, e, nb=8 if ex else 10) if Z[t] > Z[x] or t != x else te[t].values
            if ex and Z[t] > Z[x]: cl[i, j] = calib_lim(tr, te, ex[0], ex[1], t)
    pr["tab"] = tb
    if ex: pr["calh_lim"] = cl
    j2 = tg.index("v200"); y = D.v200.values; out = {}; LL = {}
    for k, p in pr.items():
        V = D[LV].values.copy()
        for j, t in enumerate(tg): V[:, LV.index(t)] = p[:, j]
        out[k], LL[k] = carga(V); out[k]["rmse200"] = rm(p[:, j2], y)
    for k in pr:
        if k == "mlph": continue
        out[k]["red_v200"] = ic(pr[k][:, j2]-y, pr["mlph"][:, j2]-y, blk); out[k]["red_tilt"] = ic(LL[k]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blo)
    R[s] = out; print(s, round(time.time()-t0), {k: (round(v["rmse200"], 3), round(v["Mtilt"], 1), [round(x, 1) for x in v["eq_tilt"]], [round(x, 1) for x in v.get("red_v200", [])], [round(x, 1) for x in v.get("red_tilt", [])]) for k, v in out.items()}, flush=True)
json.dump(R, open("/home/claude/tcc/v6/res_rn6.json", "w"), indent=1)
# ---------------- (B) S5 com anemômetro no cubo
UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads.compute(np.full((1, 5), u))["Pot"][0] for u in UG]); PRAT = PU[-1]
v110 = loads2.profile(D[LV].values, np.array([110.]), ZN)[:, 0]
def monta(sP, sv, seed=2026):
    E = D.copy(); rng = np.random.default_rng(seed)
    E["vnac"] = v110*(1+sv*rng.standard_normal(len(E))); E["Pscada"] = E.L_Pot*(1+sP*rng.standard_normal(len(E)))
    E["rewsP"] = np.interp(E.Pscada, PU, UG); E["razP"] = E.rewsP/E.vnac.clip(lower=.5); return E
TG = ["v40", "v100", "v160", "v200"]; F = ["vnac", "Pscada", "hs", "hc"]; F0 = ["vnac", "hs", "hc"]
def s5(sP, sv, completo=True):
    E = monta(sP, sv); pr = {k: np.zeros((len(E), 4)) for k in ["hora", "tab", "mlph", "mlph_semP"]}; dr = np.zeros((len(E), 2))
    for tr, te in folds(E):
        i = te.index.values
        for j, t in enumerate(TG):
            Lz = np.log(Z[t]/110); ah = tr.groupby("hr").apply(lambda g: np.log(g[t].mean()/g.vnac.mean())/Lz); pr["hora"][i, j] = te.vnac.values*(Z[t]/110)**te.hr.map(ah).values
            pr["tab"][i, j] = tabela(tr, te, "vnac", t, (tr.razP.values, te.razP.values), nb=8)
        pr["mlph"][i] = fit_mlp(tr[F].values, tr[TG].values, te[F].values)
        pr["mlph_semP"][i] = fit_mlp(tr[F0].values, tr[TG].values, te[F0].values)
        if completo:
            ko = tr.L_rews.between(3, 25); Y = tr.loc[ko, ["L_Mamp", "L_Mtilt"]].values; mu, sd = Y.mean(0), Y.std(0)
            dr[i] = fit_mlp(tr.loc[ko, F].values, (Y-mu)/sd, te[F].values)*sd+mu
    y = E.v200.values; out = {}; LL = {}
    for k, p in pr.items():
        V = E[LV].values.copy()
        for j, t in enumerate(TG): V[:, LV.index(t)] = p[:, j]
        out[k], LL[k] = carga(V); out[k]["rmse200"] = rm(p[:, 3], y); out[k]["rmse100"] = rm(p[:, 1], E.v100.values)
    for k in ["hora", "tab", "mlph_semP"]:
        out[k]["red_v200"] = ic(pr[k][:, 3]-y, pr["mlph"][:, 3]-y, blk); out[k]["red_tilt"] = ic(LL[k]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blo)
    if completo:
        d = dr[op]; out["dir"] = {q: float(100*np.sqrt(((d[:, i]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for i, q in enumerate(["Mamp", "Mtilt"])}
        out["dir"]["eq_tilt"] = eq_ci(d[:, 1], ref["Mtilt"], rpm, blo, 10/3)
    return out, E
o, E = s5(0.03, 0.02); R["S5h"] = o
print("S5h", round(time.time()-t0), {k: (round(v.get("rmse200", 0), 3), round(v["Mtilt"], 1), [round(x, 1) for x in v["eq_tilt"]], [round(x, 1) for x in v.get("red_v200", [])], [round(x, 1) for x in v.get("red_tilt", [])]) for k, v in o.items()}, flush=True)
json.dump(R, open("/home/claude/tcc/v6/res_rn6.json", "w"), indent=1)
# campanha (alvo 200 m): hora, tabela e MLP com hora
camp = {}
for k in [1, 3, 6]:
    acc = {"hora": [], "tab": [], "mlph": []}
    for st in range(1, 13):
        ms = [((st-1+i) % 12)+1 for i in range(k)]; tr = E[E.mes.isin(ms)]; te = E[~E.mes.isin(ms)]
        lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1)
        if st + k - 1 <= 12: te = te[(te.t < lo) | (te.t > hi)]
        y = te.v200.values; ah = tr.groupby("hr").apply(lambda g: np.log(g.v200.mean()/g.vnac.mean())/np.log(200/110))
        acc["hora"].append(rm(te.vnac.values*(200/110)**te.hr.map(ah).values, y))
        acc["tab"].append(rm(tabela(tr, te, "vnac", "v200", (tr.razP.values, te.razP.values), nb=8), y))
        acc["mlph"].append(rm(fit_mlp(tr[F].values, tr[["v200"]].values, te[F].values)[:, 0], y))
    camp[k] = {n: float(np.mean(v)) for n, v in acc.items()}; print("campanha", k, camp[k], flush=True)
R["S5h_campanha"] = camp; json.dump(R, open("/home/claude/tcc/v6/res_rn6.json", "w"), indent=1)
o, _ = s5(0.10, 0.05, completo=False); R["S5h_ruido10_5"] = o
print("ruído", round(time.time()-t0), {k: (round(v.get("rmse200", 0), 3), round(v["Mtilt"], 1), [round(x, 1) for x in v.get("red_v200", [])]) for k, v in o.items()}, flush=True)
json.dump(R, open("/home/claude/tcc/v6/res_rn6.json", "w"), indent=1); print("fim", round(time.time()-t0))
