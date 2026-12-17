"""Viabilidade da validação indireta pela potência (SCADA sintético) no ambiente controlado."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import block_ci; import loads, bem
D = pd.read_pickle("D_loads.pkl"); P = np.load("pred_v3.npy", allow_pickle=True).item()
LV = ["v10", "v40", "v100", "v160", "v200"]; BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
OUT = {}
# (1) degenerescência: mesma REWS, cisalhamentos diferentes
z = loads.ZN; deg = {}
for a in [0.0, 0.1, 0.2, 0.3, 0.4]:
    V = (z/110.0)**a; s = 8.0/loads.rews(V[None, :])[0]; L = loads.compute((V*s)[None, :])
    deg[str(a)] = {k: float(L[k][0]) for k in ["rews", "Pot", "Thr", "Mflap", "Mamp", "Mtilt"]}
OUT["degenerescencia"] = deg; print("degenerescência", {a: (round(v["Pot"]), round(v["Thr"]), round(v["Mamp"]), round(v["Mtilt"])) for a, v in deg.items()})
# curva de potência com vento uniforme para inversão
UG = np.arange(3.0, 9.81, 0.05); PU = np.array([loads.compute(np.full((1, 5), u))["Pot"][0] for u in UG])
assert np.all(np.diff(PU) > 0)
def inv(p): return np.interp(p, PU, UG)
rng = np.random.default_rng(11); OUT["cenarios"] = {}
for s in ["S1", "S4"]:
    d = P[s]; E = D.loc[d["idx"]].reset_index(drop=True)
    reg2 = E.L_rews.between(3.5, 9.3).values; E = E[reg2].reset_index(drop=True); blk = E.t.dt.strftime("%m-%d").values
    est = {}
    for k in [BEST[s], "mlph", "emp"]:
        V = E[LV].values.copy()
        for j, t in enumerate(d["tg"]): V[:, LV.index(t)] = d[k][reg2][:, j]
        L = loads.compute(V); est[k] = {"rews": L["rews"], "Mamp": L["Mamp"]}
    ref = E.L_rews.values; j200 = d["tg"].index("v200"); e200 = {k: d[k][reg2][:, j200] - E.v200.values for k in est}
    R = {"n": int(reg2.sum()),
         "rmse_rews_true": {k: float(np.sqrt(((est[k]["rews"]-ref)**2).mean())) for k in est},
         "rmse_v200_true": {k: float(np.sqrt((e200[k]**2).mean())) for k in est},
         "rmse_amp_true": {k: float(np.sqrt(((est[k]["Mamp"]-E.L_Mamp.values)**2).mean())) for k in est},
         "corr_erro_rews_v200": {k: float(np.corrcoef(est[k]["rews"]-ref, e200[k])[0, 1]) for k in est},
         "corr_erro_rews_amp": {k: float(np.corrcoef(est[k]["rews"]-ref, est[k]["Mamp"]-E.L_Mamp.values)[0, 1]) for k in est},
         "ruido": {}}
    for sg in [0.0, 0.02, 0.05, 0.10]:
        p = E.L_Pot.values*(1 + sg*rng.standard_normal(len(E))); up = inv(p)
        r = {"rmse_inv": float(np.sqrt(((up-ref)**2).mean())), "obs": {}, "mae_obs": {}, "estimado": {}}
        for k in est:
            r["obs"][k] = float(np.sqrt(((est[k]["rews"]-up)**2).mean())); r["mae_obs"][k] = float(np.abs(est[k]["rews"]-up).mean())
            r["estimado"][k] = float(np.sqrt(max(r["obs"][k]**2 - r["rmse_inv"]**2, 0)))
        ci = block_ci(est[BEST[s]]["rews"]-up, est["mlph"]["rews"]-up, blk)
        r["red_obs"] = float(100*(1-r["obs"]["mlph"]/r["obs"][BEST[s]])); r["red_obs_ci"] = [100*ci[0], 100*ci[1]]
        R["ruido"][str(sg)] = r
    R["red_true_rews"] = float(100*(1-R["rmse_rews_true"]["mlph"]/R["rmse_rews_true"][BEST[s]]))
    OUT["cenarios"][s] = R
    print(s, json.dumps({k: R[k] for k in ["rmse_rews_true", "rmse_v200_true", "rmse_amp_true", "corr_erro_rews_v200", "corr_erro_rews_amp", "red_true_rews"]}))
    for sg, r in R["ruido"].items(): print("  ruído", sg, "inv", round(r["rmse_inv"], 3), "obs", {k: round(v, 3) for k, v in r["obs"].items()}, "est", {k: round(v, 3) for k, v in r["estimado"].items()}, "red_obs", round(r["red_obs"], 1), [round(x, 1) for x in r["red_obs_ci"]])
json.dump(OUT, open("res_scada.json", "w"), indent=1)
