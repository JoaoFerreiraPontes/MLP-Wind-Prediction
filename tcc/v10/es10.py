"""v10: sensibilidade da parada antecipada. O Scikit-learn separa 10% do treino AO ACASO para a parada antecipada;
aqui a validação interna é um bloco contínuo (os 10% finais do treino em ordem temporal), com a mesma regra
(10 épocas sem melhora > 1e-4 na perda de validação, guardando os melhores pesos)."""
import sys, json, time, copy, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
from sklearn.neural_network import MLPRegressor; from sklearn.preprocessing import StandardScaler
from common import block_ci; import pipeline as pl
def fit_temporal(Xtr, Ytr, Xte, seed=42):
    Ytr = Ytr.reshape(len(Ytr), -1); nv = int(0.1*len(Xtr)); Xf, Yf, Xv, Yv = Xtr[:-nv], Ytr[:-nv], Xtr[-nv:], Ytr[-nv:]
    s = StandardScaler().fit(Xf); Xf, Xv, Xte = s.transform(Xf), s.transform(Xv), s.transform(Xte)
    m = MLPRegressor(hidden_layer_sizes=(128, 64), activation="relu", solver="adam", alpha=1e-2, learning_rate_init=1e-3, random_state=seed)
    best, bw, wait, ep = np.inf, None, 0, 0
    for ep in range(300):
        m.partial_fit(Xf, Yf); L = ((m.predict(Xv).reshape(Yv.shape) - Yv)**2).mean()
        if L < best - 1e-4*abs(best) if np.isfinite(best) else True: best, bw, wait = L, (copy.deepcopy(m.coefs_), copy.deepcopy(m.intercepts_)), 0
        else:
            wait += 1
            if wait >= 10: break
    m.coefs_, m.intercepts_ = bw; return m.predict(Xte).reshape(len(Xte), -1), ep + 1
t0 = time.time(); R = {}
# Mato Grande, S4
P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); D = pd.read_pickle("/home/claude/tcc/v3/D.pkl").sort_values("t").reset_index(drop=True)
Q = P3["S4"]; o = np.argsort(Q["idx"]); tg = Q["tg"]; j = tg.index("v200"); fh = ["v100", "d_S4", "hs", "hc"]
y = D.v200.values; p = np.zeros(len(D)); eps = []
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
    q, ep = fit_temporal(tr[fh].values, tr[tg].values, te[fh].values); p[te.index.values] = q[:, j]; eps.append(ep)
    print("S4", m, ep, round(time.time()-t0), flush=True)
pub = Q["mlph"][o, j]; rm = lambda q: float(np.sqrt(((q-y)**2).mean())); bd = D.t.dt.strftime("%m-%d").values
from comum6 import tabela
tb = np.zeros(len(D))
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
    a = lambda d: np.log(d["v100"].clip(lower=.05)/d["v40"].clip(lower=.05)); tb[te.index.values] = tabela(tr, te, "v100", "v200", (a(tr).values, a(te).values), nb=8)
np.save("/home/claude/tcc/v10/es10_pred_S4.npy", p)
R["S4"] = {"tab_rmse": rm(tb), "red_tab_temporal": [100*(1-rm(p)/rm(tb))] + [100*x for x in block_ci(tb-y, p-y, bd)], "red_tab_aleatoria": [100*(1-rm(pub)/rm(tb))] + [100*x for x in block_ci(tb-y, pub-y, bd)], "rmse_aleatoria": rm(pub), "rmse_temporal": rm(p), "dif_%": 100*(rm(p)/rm(pub)-1), "epocas": eps,
           "red_temporal_vs_aleatoria": [100*(1-rm(p)/rm(pub))] + [100*x for x in block_ci(pub-y, p-y, bd)]}
print(R["S4"], flush=True); json.dump(R, open("/home/claude/tcc/v10/es10.json", "w"), indent=1)
