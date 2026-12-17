"""Versão final: sensibilidade de C3 ao nível de 40 m no cálculo das cargas. Em C3 (entrada: vento a 80 m), o nível
de 40 m, medido, entrava nas cargas sem ser entrada do cenário. Aqui ele também é estimado a partir de 80 m por cada
método (alfa = 1/7, alfa por hora, linha de base tabular e MLP com hora, semente 42), com a mesma validação deixando
um mês de fora, e as cargas são recalculadas com as previsões de 140 e 200 m salvas em v103/pred_cabauw_C3C4.npz.
Saída: c3_40m.json (RMSE do momento de inclinação em % da média do valor absoluto e desvio do momento equivalente)."""
import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); sys.path.insert(0, "/home/claude/tcc/v6"); sys.path.insert(0, "/home/claude/tcc/v2")
import cabauw, pipeline as pl, loads2; from common import fit_mlp; from comum6 import tabela, deq
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
D, nq = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
PC = np.load("/home/claude/tcc/v103/pred_cabauw_C3C4.npz"); assert (PC["t"] == D.t.values.astype("datetime64[m]")).all()
f = ["v80", "hs", "hc"]; P40 = {k: np.zeros(len(D)) for k in ["fix", "hora", "tab", "mlph_s42"]}
for tr, te in pl.folds_mes(D):
    i = te.index.values
    P40["fix"][i] = te.v80.values*(40/80)**(1/7)
    P40["hora"][i] = pl.analiticos(tr, te, ["v80"], "v40")["hora"]
    P40["tab"][i] = tabela(tr, te, "v80", "v40", None, nb=10)
    P40["mlph_s42"][i] = fit_mlp(tr[f].values, tr[["v40"]].values, te[f].values, seed=42)[:, 0]
ref = loads2.compute(D[cols].values, zn=zn); op = (ref["rews"] >= 3) & (ref["rews"] <= 25); rt = ref["Mtilt"][op]; w = ref["rpm"][op]
out = {}
for k in P40:
    for var in ["40_medido", "40_estimado"]:
        V = D[cols].values.copy(); V[:, cols.index("v140")] = PC[f"C3_{k}"][:, 0]; V[:, cols.index("v200")] = PC[f"C3_{k}"][:, 1]
        if var == "40_estimado": V[:, cols.index("v40")] = P40[k]
        xt = loads2.compute(V, zn=zn)["Mtilt"][op]
        out[f"{k}|{var}"] = {"rmse_pct": float(100*np.sqrt(((xt-rt)**2).mean())/np.abs(rt).mean()), "eq_pct": float(100*(deq(xt, w, 10/3)/deq(rt, w, 10/3)-1))}
    out[f"{k}|rmse40"] = float(np.sqrt(((P40[k]-D.v40.values)**2).mean()))
json.dump(out, open("/home/claude/tcc/vfinal/c3_40m.json", "w"), indent=1); print(json.dumps(out, indent=1))
