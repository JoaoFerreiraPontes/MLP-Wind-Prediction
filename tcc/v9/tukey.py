"""Caracteriza os registros removidos pelo critério de Tukey (3 IIQ) em Cabauw e na SONDA."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao")
import cabauw, pipeline as pl, loads2
out = {}
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
A = D.dropna(subset=cols)
for c in cols: A = A[A[c].between(0, 50)]
keep = pd.Series(True, index=A.index); lim = {}
for c in cols:
    q1, q3 = A[c].quantile([.25, .75]); i = q3 - q1; lim[c] = (round(q1-3*i, 2), round(q3+3*i, 2))
B = A.copy()
for c in cols:
    q1, q3 = B[c].quantile([.25, .75]); i = q3 - q1; B = B[B[c].between(q1-3*i, q3+3*i)]
R = A.loc[~A.index.isin(B.index)]
zn = np.array([pl.z_of(c) for c in cols]); L = loads2.compute(R[cols].values, zn=zn)
out["cabauw"] = {"n_validos": len(A), "n_removidos": len(R), "limites": lim, "v200_removidos_min_max": [float(R.v200.min()), float(R.v200.max())],
                 "v80_removidos_min_max": [float(R.v80.min()), float(R.v80.max())],
                 "frac_rews_acima_25": float((L["rews"] > 25).mean()), "rews_min": float(L["rews"].min()),
                 "datas": sorted(set(R.t.dt.strftime("%Y-%m-%d")))}
S = pd.read_csv("/home/claude/rev/son/SCR.csv"); S["t"] = pd.to_datetime(S.t) - pd.Timedelta(hours=3)
A = S[["t", "v25", "v50"]].dropna()
for c in ["v25", "v50"]: A = A[A[c].between(0, 50)]
B = A.copy(); lim = {}
for c in ["v25", "v50"]:
    q1, q3 = B[c].quantile([.25, .75]); i = q3 - q1; lim[c] = (round(q1-3*i, 2), round(q3+3*i, 2)); B = B[B[c].between(q1-3*i, q3+3*i)]
R = A.loc[~A.index.isin(B.index)]
out["sonda"] = {"n_validos": len(A), "n_removidos": len(R), "limites": lim, "v50_rem": [float(R.v50.min()), float(R.v50.max())], "v25_rem": [float(R.v25.min()), float(R.v25.max())],
                "razao_v50_v25_rem_mediana": float((R.v50/R.v25.clip(lower=.1)).median()), "datas": sorted(set(R.t.dt.strftime("%Y-%m-%d")))[:20],
                "v50_max_mantido": float(B.v50.max()), "t_min": str(S.t.min()), "t_max": str(S.t.max()), "n_total": len(S)}
print(json.dumps(out, indent=1)); json.dump(out, open("tukey.json", "w"), indent=1)
