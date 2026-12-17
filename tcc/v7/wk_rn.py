"""ICs com blocos diários x semanais, Mato Grande (S1–S4 a partir das previsões salvas; tabela recalculada)."""
import sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
from common import block_ci; from comum6 import tabela
import pipeline as pl
P = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); D = pd.read_pickle("/home/claude/tcc/v3/D.pkl")
bd = D.t.dt.strftime("%m-%d").values; bw = D.t.dt.isocalendar().week.astype(str).values
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}; EX = {"S2": ("v10", "v40"), "S4": ("v40", "v100")}; X = {"S1": "v10", "S2": "v40", "S3": "v100", "S4": "v100"}
R = {}
for s in ["S1", "S2", "S3", "S4"]:
    Q = P[s]; o = np.argsort(Q["idx"]); j = Q["tg"].index("v200"); y = D.v200.values
    m = Q["mlph"][o, j]; b = Q[BEST[s]][o, j]; tb = np.zeros(len(D))
    for tr, te in pl.folds_mes(D):
        e = None
        if s in EX: a = lambda d: np.log(d[EX[s][1]].clip(lower=.05)/d[EX[s][0]].clip(lower=.05)); e = (a(tr).values, a(te).values)
        tb[te.index.values] = tabela(tr, te, X[s], "v200", e, nb=8 if e else 10)
    R[s] = {}
    for nm, bb in [("analitica", b), ("tabela", tb)]:
        R[s][nm] = {"diario": [100*x for x in block_ci(bb-y, m-y, bd)], "semanal": [100*x for x in block_ci(bb-y, m-y, bw)]}
    print(s, R[s], flush=True)
json.dump(R, open("/home/claude/tcc/v7/wk_rn.json", "w"), indent=1)
