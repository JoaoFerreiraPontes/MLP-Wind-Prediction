"""v5b: (1) S4 com ruído de 2% nos níveis medidos (comparação justa com S5); (2) S5 coerente: o perfil estimado usa o
vento de nacele (analíticos) ou a estimativa da MLP no cubo (MLP também prevê v100); (3) sensibilidade de S5 ao ruído."""
import sys, time, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3"); sys.path.insert(0, "/home/claude/tcc/v5")
from common import fit_mlp, block_ci; import loads, pipeline as pl
t0 = time.time(); D0 = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl").reset_index(drop=True)
LV = ["v10", "v40", "v100", "v160", "v200"]; Z = {"v40": 40, "v100": 100, "v160": 160, "v200": 200}
op = D0.L_rews.between(3, 25).values; rpm = D0.L_rpm.values[op]; ref = {q: D0["L_"+q].values[op] for q in ["Mamp", "Mtilt"]}
blk = D0.t.dt.strftime("%m-%d").values
UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads.compute(np.full((1, 5), u))["Pot"][0] for u in UG]); PRAT = PU[-1]
AG = np.linspace(-0.12, 1.0, 225); G = np.array([loads.rews(((np.array([10, 40, 100, 160, 200.])/100)**a)[None, :])[0] for a in AG])
def deq(x, m): return float((np.sum(rpm*np.abs(x)**m)/np.sum(rpm))**(1/m))
def folds(D):
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); yield D[(D.t < lo) | (D.t > hi)], te
def avalia(V):
    """V: perfil estimado (N,5). Retorna RMSE relativo de Mamp/Mtilt e desvios de DEL (m=10) e eq. de inclinação (p=10/3)."""
    L = loads.compute(V[op]); o = {q: float(100*np.sqrt(((L[q]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for q in ["Mamp", "Mtilt"]}
    o["DEL_amp"] = 100*(deq(2*L["Mamp"], 10)/deq(2*ref["Mamp"], 10)-1); o["eq_tilt"] = 100*(deq(L["Mtilt"], 10/3)/deq(ref["Mtilt"], 10/3)-1)
    return o, L
R = {}
# (1) S4 com ruído de 2% em 40 e 100 m
rng = np.random.default_rng(7); D = D0.copy()
for c in ["v40", "v100"]: D[c+"n"] = D[c]*(1+0.02*rng.standard_normal(len(D)))
Dn = D.rename(columns={"v40": "v40t", "v100": "v100t"}).rename(columns={"v40n": "v40", "v100n": "v100"})
pr = {"calh": np.zeros((len(D), 2)), "mlph": np.zeros((len(D), 2))}; Dn["dv"] = Dn.v100 - Dn.v40; f = ["v100", "dv", "hs", "hc"]
for tr, te in folds(Dn):
    i = te.index.values
    for j, tg in enumerate(["v160", "v200"]): pr["calh"][i, j] = pl._calib_hour(tr, te, "v40", "v100", tg)
    pr["mlph"][i] = fit_mlp(tr[f].values, tr[["v160", "v200"]].values, te[f].values)
print("S4n", round(time.time()-t0), flush=True); R["S4_ruido2"] = {}; LL = {}
for k, p in pr.items():
    V = np.column_stack([D.v10, Dn.v40, Dn.v100, p[:, 0], p[:, 1]]); R["S4_ruido2"][k], LL[k] = avalia(V)
    R["S4_ruido2"][k]["RMSE_v200"] = float(np.sqrt(((p[:, 1]-D.v200)**2).mean()))
R["S4_ruido2"]["ic_Mtilt"] = [100*x for x in block_ci(LL["calh"]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blk[op])]
print(R["S4_ruido2"], flush=True)
# (2)-(3) S5 com perfil coerente, para três níveis de ruído (potência, vento de nacele)
def s5(sP, sv, seed):
    rng = np.random.default_rng(seed); D = D0.copy()
    D["vnac"] = D.v100*(1+sv*rng.standard_normal(len(D))); D["Pscada"] = D.L_Pot*(1+sP*rng.standard_normal(len(D)))
    D["rewsP"] = np.interp(D.Pscada, PU, UG); D["abaixo"] = (D.Pscada < 0.97*PRAT) & (D.Pscada > PU[0])
    D["aP"] = np.where(D.abaixo, np.interp(D.rewsP/D.vnac, G, AG), np.nan)
    TG = ["v40", "v160", "v200"]; pr = {k: np.zeros((len(D), 4)) for k in ["hora", "potcal", "mlph"]}; F = ["vnac", "Pscada", "hs", "hc"]
    for tr, te in folds(D):
        i = te.index.values
        for k in ["hora", "potcal"]: pr[k][i, 1] = te.vnac.values
        for tg in TG:
            j = ["v40", "v100", "v160", "v200"].index(tg); L = np.log(Z[tg]/100)
            ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g.vnac.mean())/L); a = te.hr.map(ah).values
            pr["hora"][i, j] = te.vnac.values*(Z[tg]/100)**a
            aobs = np.log(tr[tg].clip(lower=.05)/tr.vnac.clip(lower=.05))/L; out = a.copy()
            for h in range(24):
                m = tr.abaixo & (tr.hr == h) & aobs.between(-.5, 1.5) & tr.aP.between(-.11, .95)
                cf = np.polyfit(tr.aP[m], aobs[m], 1); mm = ((te.hr == h) & te.abaixo).values; out[mm] = np.polyval(cf, te.aP.values[mm])
            pr["potcal"][i, j] = te.vnac.values*(Z[tg]/100)**out
        pr["mlph"][i] = fit_mlp(tr[F].values, tr[["v40", "v100", "v160", "v200"]].values, te[F].values)
    o = {}; LL = {}
    for k, p in pr.items():
        o[k], LL[k] = avalia(np.column_stack([D.v10, p]))
        o[k]["RMSE_v200"] = float(np.sqrt(((p[:, 3]-D.v200)**2).mean())); o[k]["RMSE_v100"] = float(np.sqrt(((p[:, 1]-D.v100)**2).mean()))
    o["ic_v200"] = [100*x for x in block_ci(pr["potcal"][:, 3]-D.v200.values, pr["mlph"][:, 3]-D.v200.values, blk)]
    o["ic_Mtilt"] = [100*x for x in block_ci(LL["potcal"]["Mtilt"]-ref["Mtilt"], LL["mlph"]["Mtilt"]-ref["Mtilt"], blk[op])]
    return o
for sP, sv in [(0.03, 0.02), (0.05, 0.03), (0.10, 0.05)]:
    R[f"S5_P{int(sP*100)}_v{int(sv*100)}"] = s5(sP, sv, 2026); print(sP, sv, round(time.time()-t0), R[f"S5_P{int(sP*100)}_v{int(sv*100)}"], flush=True)
json.dump(R, open("res_v5b.json", "w"), indent=1)
print("fim", round(time.time()-t0))
