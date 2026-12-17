"""v2: cenário S4 (torre no cubo, 40+100 m) com predições fora da amostra, linha de base analítica com hora,
impacto no rotor e exportação para C. Também linha de base 'α dinâmico calibrado por hora' para S2."""
import json, time, subprocess, numpy as np, pandas as pd
from common import *
D = load_rn(); t0 = time.time()
D["d4"] = D.v100 - D.v40; D["d2"] = D.v40 - D.v10
def calib_hour(tr, te, b, r, tg, zb, zr, zt):
    Lm, L = np.log(zr/zb), np.log(zt/zr)
    am = lambda d: np.log(d[r].clip(lower=.05)/d[b].clip(lower=.05))/Lm
    aup = np.log(tr[tg].clip(lower=.05)/tr[r].clip(lower=.05))/L; amt = am(tr)
    ok = amt.between(-.5, 1.5) & aup.between(-.5, 1.5)
    cf = {h: np.polyfit(amt[ok & (tr.hr == h)], aup[ok & (tr.hr == h)], 1) for h in range(24)}
    a_te = am(te).values; out = np.empty(len(te))
    for h in range(24):
        m = (te.hr == h).values; out[m] = np.polyval(cf[h], a_te[m])
    return te[r].values*(zt/zr)**out
OUT = {}
# --- S2: só linha de base adicional (10+40 -> 100,160,200) ---
for nm, (b, r, zb, zr, tgs) in {"S2": ("v10", "v40", 10, 40, [("v100",100),("v160",160),("v200",200)]),
                                 "S4": ("v40", "v100", 40, 100, [("v160",160),("v200",200)])}.items():
    P = {tg: [] for tg, _ in tgs}; idx = []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1)
        tr = D[(D.t < lo) | (D.t > hi)]
        for tg, zt in tgs: P[tg].append(calib_hour(tr, te, b, r, tg, zb, zr, zt))
        idx.append(te.index.values)
    idx = np.concatenate(idx); E = D.loc[idx]
    OUT[nm] = {tg: metrics(np.concatenate(P[tg]), E[tg].values) for tg, _ in tgs}
    print(nm, {k: round(v["RMSE"], 3) for k, v in OUT[nm].items()}, flush=True)

# --- S4 completo para impacto ---
f0, fh = ["v100", "d4"], ["v100", "d4", "hs", "hc"]; TG = ["v160", "v200"]
PR = {}; idx = []
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1)
    tr = D[(D.t < lo) | (D.t > hi)]; o = {}
    for tg, zt in [("v160",160), ("v200",200)]:
        L = np.log(zt/100)
        ae = np.log(tr[tg].mean()/tr.v100.mean())/L
        ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g.v100.mean())/L)
        ad = np.log(te.v100.clip(lower=.05)/te.v40.clip(lower=.05))/np.log(2.5)
        o.setdefault("LP α = 1/7", []).append(te.v100.values*(zt/100)**(1/7))
        o.setdefault("LP α empírico", []).append(te.v100.values*(zt/100)**ae)
        o.setdefault("LP α por hora", []).append(te.v100.values*(zt/100)**te.hr.map(ah).values)
        o.setdefault("LP α dinâmico", []).append(te.v100.values*(zt/100)**ad.values)
        o.setdefault("LP α dinâmico calibrado por hora", []).append(calib_hour(tr, te, "v40", "v100", tg, 40, 100, zt))
    for k, v in o.items(): PR.setdefault(k, []).append(np.column_stack(v))
    PR.setdefault("MLP", []).append(fit_mlp(tr[f0].values, tr[TG].values, te[f0].values))
    PR.setdefault("MLP + hora", []).append(fit_mlp(tr[fh].values, tr[TG].values, te[fh].values))
    PR.setdefault("GBM + hora", []).append(fit_gbm(tr[fh].values, tr[TG].values, te[fh].values))
    idx.append(te.index.values); print(" mês", m, round(time.time()-t0), "s", flush=True)
idx = np.concatenate(idx); E = D.loc[idx].reset_index(drop=True)
for k in PR: PR[k] = np.vstack(PR[k])
RS4 = {k: {tg: metrics(PR[k][:, j], E[tg].values) for j, tg in enumerate(TG)} for k in PR}
blk = E.t.dt.strftime("%m-%d").values
ci = {}
for base in ["LP α por hora", "LP α dinâmico calibrado por hora"]:
    for mdl in ["MLP + hora", "GBM + hora"]:
        ci[f"{mdl} vs {base}"] = {tg: block_ci(PR[base][:, j]-E[tg].values, PR[mdl][:, j]-E[tg].values, blk) for j, tg in enumerate(TG)}
ci["MLP + hora vs GBM + hora"] = {tg: block_ci(PR["GBM + hora"][:, j]-E[tg].values, PR["MLP + hora"][:, j]-E[tg].values, blk) for j, tg in enumerate(TG)}
monthly = {k: [float(np.sqrt(((PR[k][:, 1]-E.v200.values)[E.mes.values == m]**2).mean())) for m in range(1, 13)]
           for k in ["LP α por hora", "LP α dinâmico calibrado por hora", "MLP + hora"]}
night = ((E.hr >= 18) | (E.hr <= 5)).values; day = E.hr.between(9, 15).values
hb = {k: pd.Series(PR[k][:, 1]-E.v200.values).groupby(E.hr.values).mean().round(4).tolist()
      for k in ["LP α empírico", "LP α por hora", "LP α dinâmico", "LP α dinâmico calibrado por hora", "MLP + hora"]}
for k in RS4:
    RS4[k]["v200"]["vies_noite"] = float((PR[k][:, 1]-E.v200.values)[night].mean())
    RS4[k]["v200"]["vies_dia"] = float((PR[k][:, 1]-E.v200.values)[day].mean())

# --- impacto no rotor (D=150 m, H=105 m), níveis 10/40/100 de referência, 160/200 estimados ---
Hh, Rr = 105.0, 75.0; zn = np.array([10, 40, 100, 160, 200.0])
def profile(V, z):
    lz = np.log(zn); lv = np.log(np.clip(V, .05, None)); zz = np.log(np.clip(z, zn[0], zn[-1]))
    out = np.empty((V.shape[0], len(z)))
    for k in range(len(zn)-1):
        m = (zz >= lz[k]) & (zz <= lz[k+1]) if k == 0 else (zz > lz[k]) & (zz <= lz[k+1])
        w = (zz[m]-lz[k])/(lz[k+1]-lz[k]); out[:, m] = np.exp(lv[:, [k]]*(1-w)+lv[:, [k+1]]*w)
    return out
nz = 60; zs = Hh-Rr+(np.arange(nz)+.5)*2*Rr/nz; yy = zs-Hh
Aseg = 2*np.sqrt(np.clip(Rr**2-yy**2, 0, None)); Aseg /= Aseg.sum()
rr = np.linspace(3, Rr, 40); dr = rr[1]-rr[0]; psi = np.linspace(0, 2*np.pi, 36, endpoint=False); zg = Hh+np.outer(np.cos(psi), rr)
def impacts(V):
    rews = (profile(V, zs)**3 @ Aseg)**(1/3); amp = np.empty(len(V)); mean = np.empty(len(V))
    for i in range(0, len(V), 4000):
        P = profile(V[i:i+4000], zg.ravel()).reshape(-1, len(psi), len(rr)); M = (P**2*rr).sum(2)*dr
        amp[i:i+4000] = (M.max(1)-M.min(1))/2; mean[i:i+4000] = M.mean(1)
    return rews, amp/mean, amp
op = E.v100.between(3, 11).values
base = np.c_[E.v10, E.v40, E.v100]
ref = np.c_[base, E.v160, E.v200][op]; rews_ref, a_ref, A_ref = impacts(ref)
IMP = {"_referencia": {"n": int(op.sum()), "amp1P_media_pct": float(100*a_ref.mean()),
       "amp1P_noite_pct": float(100*a_ref[night[op]].mean()), "amp1P_dia_pct": float(100*a_ref[day[op]].mean())}}
for k in PR:
    Vp = np.c_[base, PR[k]][op]; rw, a, Am = impacts(Vp)
    IMP[k] = {"REWS_RMSE": float(np.sqrt(((rw-rews_ref)**2).mean())), "REWS3_erro_pct": float(100*((rw**3).mean()/(rews_ref**3).mean()-1)),
              "amp1P_RMSE_pp": float(100*np.sqrt(((a-a_ref)**2).mean())), "amp1P_vies_pp": float(100*(a-a_ref).mean()),
              "DEL_m10_erro_pct": float(100*(((Am**10).mean()/(A_ref**10).mean())**.1-1))}
print("impacto", {k: (round(v.get("REWS3_erro_pct", 0), 2), round(v.get("DEL_m10_erro_pct", 0), 1)) for k, v in IMP.items()}, flush=True)

# --- exportação da MLP + hora (S4) para C, treinada com o ano todo ---
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
sc = StandardScaler().fit(D[fh].values)
mm = MLPRegressor(hidden_layer_sizes=(128, 64), activation="relu", solver="adam", alpha=1e-2, learning_rate_init=1e-3, max_iter=300,
                  early_stopping=True, validation_fraction=0.1, n_iter_no_change=10, random_state=42).fit(sc.transform(D[fh].values), D[TG].values)
def carr(n, a): return f"static const float {n}[{a.size}] = {{" + ",".join(f"{x:.9g}f" for x in np.ravel(a)) + "};\n"
W, B = mm.coefs_, mm.intercepts_
src = "#include <stdio.h>\n#include <time.h>\n" + carr("MU", sc.mean_) + carr("SD", sc.scale_)
for i in range(3): src += carr(f"W{i}", W[i]) + carr(f"B{i}", B[i])
src += open("mlp_func_s4.c").read() + r"""
int main(int c,char**v){ FILE*f=fopen(v[1],"r"),*g=fopen(v[2],"w"); float x[4],y[2];
 while(fscanf(f,"%f %f %f %f",&x[0],&x[1],&x[2],&x[3])==4){ mlp(x,y); fprintf(g,"%.6f %.6f\n",y[0],y[1]); } fclose(f); fclose(g);
 clock_t t=clock(); volatile float acc=0; for(int k=0;k<1000000;k++){x[0]=5+(k%7);x[1]=1+(k%3);x[2]=.5;x[3]=.5; mlp(x,y); acc+=y[1];}
 printf("%f\n",(double)(clock()-t)/CLOCKS_PER_SEC); return 0; }
"""
import os; os.makedirs("emb", exist_ok=True); open("emb/mlp_s4.c", "w").write(src)
S = D.sample(5000, random_state=1); np.savetxt("emb/in.txt", S[fh].values, fmt="%.6f")
py = mm.predict(sc.transform(S[fh].values.astype(np.float32).astype(float)))
subprocess.run(["gcc", "-O2", "-w", "-o", "emb/mlp_s4", "emb/mlp_s4.c"], check=True)
tm = float(subprocess.run(["emb/mlp_s4", "emb/in.txt", "emb/out.txt"], capture_output=True, text=True).stdout)
cy = np.loadtxt("emb/out.txt")
macs = sum(w.size for w in W); npar = macs + sum(b.size for b in B)
EMB = {"arq": "4-128-64-2", "MACs": int(macs), "params": int(npar), "kB": npar*4/1000, "err_max": float(np.abs(cy-py).max()),
       "us_por_inferencia": tm, "n": 5000}
print("emb", EMB)
json.dump({"calib_hora": OUT, "S4": RS4, "S4_ic": ci, "S4_mensal_200": monthly, "S4_vies_hora_200": hb, "S4_impacto": IMP, "emb": EMB},
          open("res_v3.json", "w"), indent=1, ensure_ascii=False)
