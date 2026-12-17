"""Análise v3: métricas de velocidade, cargas BEM por cenário e método, sensor virtual de carga, exportação para C."""
import sys, json, subprocess, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/tcc/v2"); sys.path.insert(0, "/home/claude/tcc/v3")
from common import metrics, block_ci; import loads
D = pd.read_pickle("D_loads.pkl"); P = np.load("pred_v3.npy", allow_pickle=True).item(); Q = np.load("pred_load.npy", allow_pickle=True).item()
LV = ["v10", "v40", "v100", "v160", "v200"]; KEYS = ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
R = {"vel": {}, "ic": {}, "carga": {}, "del": {}, "hora_amp": {}, "sensor": {}}
for s, d in P.items():
    E = D.loc[d["idx"]].reset_index(drop=True); blk = E.t.dt.strftime("%m-%d").values; tg = d["tg"]
    meths = [k for k in d if k not in ("idx", "tg")]
    R["vel"][s] = {k: {t: metrics(d[k][:, j], E[t].values) | {"RMSE_rel": 100*metrics(d[k][:, j], E[t].values)["RMSE"]/E[t].mean()}
                       for j, t in enumerate(tg)} for k in meths}
    j = tg.index("v200"); y = E.v200.values
    R["ic"][s] = {"best": BEST[s], "mlph": block_ci(d[BEST[s]][:, j]-y, d["mlph"][:, j]-y, blk),
                  "mlph_gbmh": block_ci(d["gbmh"][:, j]-y, d["mlph"][:, j]-y, blk),
                  "red": 100*(1-np.sqrt(((d["mlph"][:, j]-y)**2).mean())/np.sqrt(((d[BEST[s]][:, j]-y)**2).mean()))}
    # cargas
    op = E.L_rews.between(3, 25).values; ref = {k: E["L_"+k].values[op] for k in KEYS}; rpm = E.L_rpm.values[op]
    night = ((E.hr >= 18) | (E.hr <= 5)).values[op]; day = E.hr.between(9, 15).values[op]
    dref = loads.del_eq(ref["Mamp"], rpm); R["carga"][s] = {}; R["del"][s] = {}
    R["hora_amp"][s] = {"ref": pd.Series(ref["Mamp"]).groupby(E.hr.values[op]).mean().round(1).tolist()}
    for k in meths:
        V = E[LV].values.copy()
        for jj, t in enumerate(tg): V[:, LV.index(t)] = d[k][:, jj]
        L = loads.compute(V[op])
        R["carga"][s][k] = {q: {"rmse_pct": float(100*np.sqrt(((L[q]-ref[q])**2).mean())/np.abs(ref[q]).mean()),
                                "vies_pct": float(100*(L[q]-ref[q]).mean()/np.abs(ref[q]).mean())} for q in KEYS}
        R["carga"][s][k]["Mamp"]["vies_noite"] = float((L["Mamp"]-ref["Mamp"])[night].mean())
        R["carga"][s][k]["Mamp"]["vies_dia"] = float((L["Mamp"]-ref["Mamp"])[day].mean())
        R["del"][s][k] = float(100*(loads.del_eq(L["Mamp"], rpm)/dref-1))
        R["hora_amp"][s][k] = pd.Series(L["Mamp"]).groupby(E.hr.values[op]).mean().round(1).tolist()
        if s == "S4" and k in ("mlph", "calh", "hora"):
            R["sensor"].setdefault("S4", {})[f"duas_etapas_{k}"] = R["carga"][s][k]
        if s == "S3" and k in ("mlph", "hora"):
            R["sensor"].setdefault("S3", {})[f"duas_etapas_{k}"] = R["carga"][s][k]
    R["carga"][s]["_ref"] = {q: {"media": float(np.abs(ref[q]).mean())} for q in KEYS}
    R["carga"][s]["_ref"]["Mamp"].update({"noite": float(ref["Mamp"][night].mean()), "dia": float(ref["Mamp"][day].mean()),
                                         "n": int(op.sum()), "DEL": dref})
    print(s, {k: round(R["del"][s][k], 1) for k in meths}, flush=True)
# sensor virtual direto
for s, q in Q.items():
    E = D.loc[q["idx"]].reset_index(drop=True); op = E.L_rews.between(3, 25).values
    ref = {k: E["L_"+k].values[op] for k in KEYS}; rpm = E.L_rpm.values[op]; p = q["pred"][op]
    R["sensor"][s]["direto"] = {k: {"rmse_pct": float(100*np.sqrt(((p[:, i]-ref[k])**2).mean())/np.abs(ref[k]).mean()),
                                    "vies_pct": float(100*(p[:, i]-ref[k]).mean()/np.abs(ref[k]).mean())} for i, k in enumerate(KEYS)}
    R["sensor"][s]["del_direto"] = float(100*(loads.del_eq(np.clip(p[:, 1], 0, None), rpm)/loads.del_eq(ref["Mamp"], rpm)-1))
print("sensor", json.dumps({s: {k: round(v["Mamp"]["rmse_pct"], 1) for k, v in R["sensor"][s].items() if isinstance(v, dict)} for s in R["sensor"]}))
# exportação do sensor virtual direto (S4) para C
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
D["d4"] = D.v100 - D.v40; f = ["v100", "d4", "hs", "hc"]; Yk = ["L_"+k for k in KEYS]
D = D[D.L_rews.between(3, 25)]
xs = StandardScaler().fit(D[f].values); ys = StandardScaler().fit(D[Yk].values)
mm = MLPRegressor(hidden_layer_sizes=(128, 64), activation="relu", solver="adam", alpha=1e-2, learning_rate_init=1e-3, max_iter=300,
                  early_stopping=True, validation_fraction=0.1, n_iter_no_change=10, random_state=42).fit(xs.transform(D[f].values), ys.transform(D[Yk].values))
def carr(n, a): return f"static const float {n}[{a.size}] = {{" + ",".join(f"{x:.9g}f" for x in np.ravel(a)) + "};\n"
W, B = mm.coefs_, mm.intercepts_
src = "#include <stdio.h>\n#include <time.h>\n" + carr("MU", xs.mean_) + carr("SD", xs.scale_) + carr("YMU", ys.mean_) + carr("YSD", ys.scale_)
for i in range(3): src += carr(f"W{i}", W[i]) + carr(f"B{i}", B[i])
src += open("sensor_func.c").read() + r"""
int main(int c,char**v){ FILE*f=fopen(v[1],"r"),*g=fopen(v[2],"w"); float x[4],y[5];
 while(fscanf(f,"%f %f %f %f",&x[0],&x[1],&x[2],&x[3])==4){ sensor(x,y); fprintf(g,"%.6f %.6f %.6f %.6f %.6f\n",y[0],y[1],y[2],y[3],y[4]); } fclose(f); fclose(g);
 clock_t t=clock(); volatile float acc=0; for(int k=0;k<1000000;k++){x[0]=5+(k%7);x[1]=1+(k%3);x[2]=.5f;x[3]=.5f; sensor(x,y); acc+=y[1];}
 printf("%f\n",(double)(clock()-t)/CLOCKS_PER_SEC); return 0; }
"""
os.makedirs("emb", exist_ok=True); open("emb/sensor.c", "w").write(src)
S = D.sample(5000, random_state=1); np.savetxt("emb/in.txt", S[f].values, fmt="%.6f")
py = ys.inverse_transform(mm.predict(xs.transform(np.loadtxt("emb/in.txt"))))
subprocess.run(["gcc", "-O2", "-w", "-o", "emb/sensor", "emb/sensor.c"], check=True)
tm = float(subprocess.run(["emb/sensor", "emb/in.txt", "emb/out.txt"], capture_output=True, text=True).stdout)
cy = np.loadtxt("emb/out.txt"); macs = sum(w.size for w in W); npar = macs + sum(b.size for b in B)
relerr = np.abs(cy-py)/np.abs(py).mean(0)
R["emb"] = {"arq": "4-128-64-5", "MACs": int(macs), "params": int(npar), "kB": npar*4/1000, "err_rel_max": float(relerr.max()),
            "us": tm, "n": 5000}
print("emb", R["emb"])
json.dump(R, open("res_v3.json", "w"), indent=1, ensure_ascii=False)
