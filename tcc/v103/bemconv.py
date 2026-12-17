"""v10.3: convergência da discretização do modelo BEM (amostra fixa de 20.000 registros do Mato Grande).
Base: 30 seções, 36 azimutes, 60 faixas na REWS, tabela com passo de 0,5 m/s. Variantes: 144 azimutes e 240 faixas;
tabela com passo de 0,25 m/s; 60 seções. Métricas: as usadas no artigo (RMSE % do momento de inclinação e desvio do
momento equivalente) para o expoente 1/7 e a MLP em S4, além do momento equivalente de referência."""
import sys, json, time, importlib, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/tcc/v3"); sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao")
t0 = time.time(); R = {}
D = pd.read_pickle("/home/claude/tcc/v3/D.pkl"); P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item()
LV = ["v10", "v40", "v100", "v160", "v200"]; Q = P3["S4"]; o = np.argsort(Q["idx"]); tg = Q["tg"]
rng = np.random.default_rng(7); smp = np.sort(rng.choice(len(D), 20000, replace=False))
def perfis(k):
    V = D[LV].values.copy()
    if k != "ref":
        for j, t in enumerate(tg): V[:, LV.index(t)] = Q[k][o, j]
    return V[smp]
VV = {k: perfis(k) for k in ["ref", "fix", "mlph"]}
def deq(x, w, p): return (np.sum(w*np.abs(x)**p)/np.sum(w))**(1/p)
def metricas(L):
    r = L["ref"]; op = (r["rews"] >= 3) & (r["rews"] <= 25); w = r["rpm"][op]; out = {"Meq_ref": float(deq(r["Mtilt"][op], w, 10/3)), "DEL_ref": float(deq(2*r["Mamp"][op], w, 10))}
    for k in ["fix", "mlph"]:
        x = L[k]["Mtilt"][op]; rr = r["Mtilt"][op]
        out[k] = {"rmse_pct": float(100*np.sqrt(((x-rr)**2).mean())/np.abs(rr).mean()), "eq_pct": float(100*(deq(x, w, 10/3)/deq(rr, w, 10/3)-1)),
                  "del_pct": float(100*(deq(2*L[k]["Mamp"][op], w, 10)/deq(2*r["Mamp"][op], w, 10)-1))}
    return out
import loads2
def roda(nome, mod):
    L = {k: mod.compute(V) for k, V in VV.items()}; R[nome] = metricas(L); print(nome, round(time.time()-t0), R[nome], flush=True)
roda("base", loads2)
# 144 azimutes e 240 faixas na REWS
loads2.PSI = np.linspace(0, 2*np.pi, 144, endpoint=False)
nz = 240; Rr = loads2.RT*np.cos(loads2.CONE); zs = loads2.H - Rr + (np.arange(nz)+.5)*2*Rr/nz; y = zs - loads2.H
A = 2*np.sqrt(np.clip(Rr**2 - y**2, 0, None)); loads2._zs, loads2._A = zs, A/A.sum()
roda("azimute144_faixas240", loads2); importlib.reload(loads2)
# tabelas refinadas (seções e passo)
src = open("/home/claude/tcc/v3/bem.py").read().split('if __name__ == "__main__":')[0]
def tabela(ns, passo, nome):
    g = {}; exec(src.replace("NS = 30", f"NS = {ns}").replace("np.arange(3.0, 25.01, 0.5)", f"np.arange(3.0, 25.01, {passo})").replace("np.arange(0.5, 32.01, 0.5)", f"np.arange({passo}, 32.01, {passo})"), g)
    Np, Tp = g["build_table"](); f = f"/home/claude/tcc/v103/tabela_{nome}.npz"
    np.savez(f, Np=Np, Tp=Tp, UG=g["UG"], VG=g["VG"], r=g["r"], dr=g["dr"]); return f
for ns, passo, nome in [(30, 0.25, "passo025"), (60, 0.5, "secoes60")]:
    f = tabela(ns, passo, nome); importlib.reload(loads2); T = np.load(f)
    loads2.Np, loads2.Tp, loads2.UG, loads2.VG, loads2.r, loads2.dr = T["Np"], T["Tp"], T["UG"], T["VG"], T["r"], T["dr"]
    roda(nome, loads2)
json.dump(R, open("/home/claude/tcc/v103/bemconv.json", "w"), indent=1); print("fim", round(time.time()-t0))
