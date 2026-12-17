"""v5: cenário S5 (turbina sem LiDAR): potência (ruído 3%), vento de nacele ~ v100 (ruído 2%) e hora.
Saídas: perfil (40, 160, 200 m) e cargas diretas. Linhas de base: alfa por hora a partir do vento de nacele;
alfa inferido da potência (inversão da REWS) e calibrado por hora. Validação: um mês de fora."""
import sys, time, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import fit_mlp; import loads
from sklearn.preprocessing import StandardScaler
t0 = time.time(); rng = np.random.default_rng(2026)
D = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl").reset_index(drop=True)
D["vnac"] = D.v100*(1 + 0.02*rng.standard_normal(len(D)))
D["Pscada"] = D.L_Pot*(1 + 0.03*rng.standard_normal(len(D)))
# inversão da potência pela curva com vento uniforme (região abaixo da nominal)
UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads.compute(np.full((1, 5), u))["Pot"][0] for u in UG])
PRAT = PU[-1]; D["rewsP"] = np.interp(D.Pscada, PU, UG); D["abaixo"] = (D.Pscada < 0.97*PRAT) & (D.Pscada > PU[0])
# REWS de um perfil de lei de potência ancorado em 100 m, em função de alfa
AG = np.linspace(-0.12, 1.0, 225); G = np.array([loads.rews((np.array([10, 40, 100, 160, 200.0])/100)**a)[None, :][0] if False else loads.rews(((np.array([10, 40, 100, 160, 200.0])/100)**a)[None, :])[0] for a in AG])
assert np.all(np.diff(G) > 0)
D["aP"] = np.where(D.abaixo, np.interp(D.rewsP/D.vnac, G, AG), np.nan)
TG = ["v40", "v160", "v200"]; Z = {"v40": 40, "v160": 160, "v200": 200}
def baselines(tr, te):
    o = {}
    for tg in TG:
        L = np.log(Z[tg]/100)
        ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g.vnac.mean())/L)
        o.setdefault("hora", []).append(te.vnac.values*(Z[tg]/100)**te.hr.map(ah).values)
        # alfa da potência calibrado por hora (regressão do alfa observado sobre aP); acima da nominal usa alfa por hora
        aobs = np.log(tr[tg].clip(lower=.05)/tr.vnac.clip(lower=.05))/L; out = te.hr.map(ah).values.copy()
        for h in range(24):
            m = tr.abaixo & (tr.hr == h) & aobs.between(-.5, 1.5) & tr.aP.between(-.11, .95)
            cf = np.polyfit(tr.aP[m], aobs[m], 1); mm = ((te.hr == h) & te.abaixo).values
            out[mm] = np.polyval(cf, te.aP.values[mm])
        o.setdefault("potcal", []).append(te.vnac.values*(Z[tg]/100)**out)
    return {k: np.column_stack(v) for k, v in o.items()}
F = ["vnac", "Pscada", "hs", "hc"]; KL = ["L_Mflap", "L_Mamp", "L_Thr", "L_Mtilt"]
P = {"hora": [], "potcal": [], "mlph": [], "gbmh": [], "dir": []}; idx = []
from common import fit_gbm
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
    b = baselines(tr, te); P["hora"].append(b["hora"]); P["potcal"].append(b["potcal"])
    P["mlph"].append(fit_mlp(tr[F].values, tr[TG].values, te[F].values))
    P["gbmh"].append(fit_gbm(tr[F].values, tr[TG].values, te[F].values))
    tro = tr[tr.L_rews.between(3, 25)]; ys = StandardScaler().fit(tro[KL].values)
    P["dir"].append(ys.inverse_transform(fit_mlp(tro[F].values, ys.transform(tro[KL].values), te[F].values)))
    idx.append(te.index.values); print("mês", m, round(time.time()-t0), "s", flush=True)
out = {"idx": np.concatenate(idx), "tg": TG, **{k: np.vstack(v) for k, v in P.items()}}
np.save("pred_s5.npy", out, allow_pickle=True); D[["vnac", "Pscada", "rewsP", "abaixo", "aP"]].to_pickle("s5_inputs.pkl")
print("fim", round(time.time()-t0), "s")
