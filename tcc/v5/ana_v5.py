"""Análise v5: cargas (incl. momento de inclinação equivalente, p = 10/3) para S1–S5, IC, sensor virtual S5,
concentração noturna do dano e campanha curta em S5."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import metrics, block_ci, fit_mlp; import loads
D = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl").reset_index(drop=True); S5in = pd.read_pickle("s5_inputs.pkl")
D = D.join(S5in)
P = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); P["S5"] = np.load("pred_s5.npy", allow_pickle=True).item()
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh", "S5": "potcal"}
LV = ["v10", "v40", "v100", "v160", "v200"]; Q = ["Mflap", "Mamp", "Thr", "Mtilt"]
def deq(x, rpm, m): return float((np.sum(rpm*np.abs(x)**m)/np.sum(rpm))**(1/m))
R = {"vel": {}, "ic_vel": {}, "carga": {}, "ic_carga": {}, "sensor": {}}
for s, d in P.items():
    E = D.loc[d["idx"]].reset_index(drop=True); op = E.L_rews.between(3, 25).values; Eo = E[op].reset_index(drop=True)
    blk = Eo.t.dt.strftime("%m-%d").values; ref = {q: Eo["L_"+q].values for q in Q}; rpm = Eo.L_rpm.values
    meths = [k for k in d if k not in ("idx", "tg", "dir")]
    R["vel"][s] = {k: {t: metrics(d[k][:, j], E[t].values) | {"RMSE_rel": 100*metrics(d[k][:, j], E[t].values)["RMSE"]/E[t].mean()} for j, t in enumerate(d["tg"])} for k in meths}
    j2 = d["tg"].index("v200"); y = E.v200.values; bb = d[BEST[s]][:, j2]-y; mm = d["mlph"][:, j2]-y
    R["ic_vel"][s] = {"red": float(100*(1-np.sqrt((mm**2).mean())/np.sqrt((bb**2).mean()))), "ic": [100*x for x in block_ci(bb, mm, E.t.dt.strftime("%m-%d").values)],
                      "gbm": [100*x for x in block_ci(d["gbmh"][:, j2]-y, mm, E.t.dt.strftime("%m-%d").values)]}
    R["carga"][s] = {"_ref": {q: float(np.abs(ref[q]).mean()) for q in Q}}; L = {}
    for k in meths:
        V = E[LV].values.copy()
        for j, t in enumerate(d["tg"]): V[:, LV.index(t)] = d[k][:, j]
        L[k] = loads.compute(V[op])
        R["carga"][s][k] = {q: float(100*np.sqrt(((L[k][q]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for q in Q}
        R["carga"][s][k]["DEL_amp"] = float(100*(deq(2*L[k]["Mamp"], rpm, 10)/deq(2*ref["Mamp"], rpm, 10)-1))
        R["carga"][s][k]["eq_tilt"] = float(100*(deq(L[k]["Mtilt"], rpm, 10/3)/deq(ref["Mtilt"], rpm, 10/3)-1))
    R["ic_carga"][s] = {q: [100*x for x in block_ci(L[BEST[s]][q]-ref[q], L["mlph"][q]-ref[q], blk)] for q in ["Mamp", "Mtilt"]}
    R["ic_carga"][s]["red"] = {q: float(100*(1-np.sqrt(((L["mlph"][q]-ref[q])**2).mean())/np.sqrt(((L[BEST[s]][q]-ref[q])**2).mean()))) for q in ["Mamp", "Mtilt"]}
    if s == "S5":
        p = d["dir"][op]
        R["sensor"]["S5_direto"] = {q: float(100*np.sqrt(((p[:, i]-ref[q])**2).mean())/np.abs(ref[q]).mean()) for i, q in enumerate(Q)}
        R["sensor"]["S5_direto"]["DEL_amp"] = float(100*(deq(2*np.clip(p[:, 1], 0, None), rpm, 10)/deq(2*ref["Mamp"], rpm, 10)-1))
        R["sensor"]["S5_direto"]["eq_tilt"] = float(100*(deq(p[:, 3], rpm, 10/3)/deq(ref["Mtilt"], rpm, 10/3)-1))
    print(s, {k: (round(R["carga"][s][k]["Mtilt"], 1), round(R["carga"][s][k]["eq_tilt"], 1), round(R["carga"][s][k]["DEL_amp"], 1)) for k in meths}, flush=True)
# concentração do dano (referência)
Do = D[D.L_rews.between(3, 25)]; night = ((Do.hr >= 18) | (Do.hr <= 5)).values; a_up = np.log(Do.v200/Do.v100)/np.log(2)
def share(x, m, mask): d = Do.L_rpm.values*np.abs(x)**m; return float(100*d[mask].sum()/d.sum())
top = (a_up >= a_up.quantile(.8)).values
R["conc"] = {"frac_noite": float(100*night.mean()), "amp_noite": share(2*Do.L_Mamp.values, 10, night), "tilt_noite": share(Do.L_Mtilt.values, 10/3, night),
             "amp_top20": share(2*Do.L_Mamp.values, 10, top), "tilt_top20": share(Do.L_Mtilt.values, 10/3, top),
             "alfa_up_noite_p90": float(a_up[night].quantile(.9)), "alfa_up_dia_p90": float(a_up[~night].quantile(.9))}
print("conc", R["conc"])
# campanha curta em S5 (alvo 200 m): MLP com hora contra alfa da potência calibrado por hora
src = open("exp_s5.py").read(); exec(src[src.index("TG = [\"v40\""):src.index("F = [\"vnac\"")])
F = ["vnac", "Pscada", "hs", "hc"]; camp = {}
for k in [1, 3, 6]:
    acc = {"potcal": [], "mlph": []}
    for st in range(1, 13):
        ms = [((st-1+i) % 12)+1 for i in range(k)]; tr = D[D.mes.isin(ms)]; te = D[~D.mes.isin(ms)]
        lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1)
        if st + k - 1 <= 12: te = te[(te.t < lo) | (te.t > hi)]
        b = baselines(tr, te)["potcal"][:, 2]; p = fit_mlp(tr[F].values, tr[["v200"]].values, te[F].values)[:, 0]
        acc["potcal"].append(float(np.sqrt(((b-te.v200.values)**2).mean()))); acc["mlph"].append(float(np.sqrt(((p-te.v200.values)**2).mean())))
    camp[k] = {n: float(np.mean(v)) for n, v in acc.items()}; print("campanha S5", k, camp[k], flush=True)
R["campanha_S5"] = camp
json.dump(R, open("res_v5.json", "w"), indent=1, ensure_ascii=False)
