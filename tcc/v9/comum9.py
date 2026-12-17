"""Partes comuns ao Mato Grande (S5) e a Cabauw (C5), reproduzidas de v6/rn_v6.py e v6/cab_v6.py com as mesmas sementes."""
import sys, numpy as np, pandas as pd
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v3", "/home/claude/tcc/v5", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
import loads, loads2
def mato_grande():
    D = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl").reset_index(drop=True)
    LV = ["v10", "v40", "v100", "v160", "v200"]; ZN = np.array([10, 40, 100, 160, 200.])
    UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads.compute(np.full((1, 5), u))["Pot"][0] for u in UG])
    v110 = loads2.profile(D[LV].values, np.array([110.]), ZN)[:, 0]
    return D, LV, UG, PU, v110
def monta_s5(D, UG, PU, v110, sP=0.03, sv=0.02, seed=2026):
    E = D.copy(); rng = np.random.default_rng(seed)
    E["vnac"] = v110*(1+sv*rng.standard_normal(len(E))); E["Pscada"] = E.L_Pot*(1+sP*rng.standard_normal(len(E)))
    E["rewsP"] = np.interp(E.Pscada, PU, UG); E["razP"] = E.rewsP/E.vnac.clip(lower=.5); return E
def folds(E):
    for m in range(1, 13):
        te = E[E.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); yield E[(E.t < lo) | (E.t > hi)], te
