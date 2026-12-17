"""Verificação rápida (poucos minutos): recalcula números publicados no artigo (versão final) a partir dos dados e das
previsões incluídas, sem retreinar modelos. Requer o pacote de previsões descompactado na mesma raiz.
Uso: python3 verificar.py"""
import os, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
RAIZ = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(RAIZ, "tcc")
for p in ["pkg/codigo_verificacao", "v6", "v2"]: sys.path.insert(0, os.path.join(T, p))
import pipeline as pl, loads2, cabauw; from comum6 import tabela, deq
L = []
def ok(nome, publicado, obtido, tol):
    L.append((nome, publicado, obtido, abs(publicado-obtido) <= tol)); print(f"{'OK ' if L[-1][3] else 'ERRO'} {nome}: publicado {publicado}, recalculado {obtido:.4g}", flush=True)
rm = lambda a, b: float(np.sqrt(((a-b)**2).mean()))
# 1) Mato Grande: registros, Tabela 1 (S4) e Figura 3
D = pd.read_pickle(os.path.join(T, "v3/D.pkl")); ok("Registros do Mato Grande", 105084, len(D), 0)
P3 = np.load(os.path.join(T, "v3/pred_v3.npy"), allow_pickle=True).item(); Q = P3["S4"]; o = np.argsort(Q["idx"]); j = Q["tg"].index("v200"); y = D.v200.values
tb = np.zeros(len(D))
for m in range(1, 13):
    te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
    a = lambda d: np.log(d.v100.clip(lower=.05)/d.v40.clip(lower=.05)); tb[te.index.values] = tabela(tr, te, "v100", "v200", (a(tr).values, a(te).values), nb=8)
ok("S4: RMSE da MLP a 200 m (m/s)", 0.33, rm(Q["mlph"][o, j], y), 0.005)
ok("S4: redução da MLP sobre a linha de base tabular (%)", 12.5, 100*(1-rm(Q["mlph"][o, j], y)/rm(tb, y)), 0.05)
ok("S4: redução da MLP sobre o expoente calibrado por hora (%)", 13.4, 100*(1-rm(Q["mlph"][o, j], y)/rm(Q["calh"][o, j], y)), 0.05)
DL = pd.read_pickle(os.path.join(T, "v3/D_loads.pkl")); DL = DL[DL.L_rews.between(3, 25)]; noite = (DL.hr >= 18) | (DL.hr <= 5)
wt = DL.L_rpm*np.abs(DL.L_Mtilt)**(10/3); wa = DL.L_rpm*np.abs(2*DL.L_Mamp)**10
ok("Fig. 3: fração noturna do tempo de operação (%)", 51, 100*noite.mean(), 0.5)
ok("Fig. 3: fração noturna da soma dos termos do indicador do mancal (%)", 95, 100*wt[noite].sum()/wt.sum(), 0.5)
ok("Fig. 3: fração noturna da soma dos termos de dano 1P (%)", 98, 100*wa[noite].sum()/wa.sum(), 0.5)
# 2) S5 com a mesma informação (vento de nacele + hora)
S5 = np.load(os.path.join(T, "v103/pred_S5h.npz"))
ok("S5: MLP sem potência x Lei de Potência por hora (%)", 5.5, 100*(1-rm(S5["mlph_semP"][:, 3], y)/rm(S5["hora"][:, 3], y)), 0.05)
ok("S5: MLP x linha de base tabular, ambas com potência (%)", 4.0, 100*(1-rm(S5["mlph"][:, 3], y)/rm(S5["tab"][:, 3], y)), 0.05)
# 3) Cabauw (C3, C4): dados brutos do KNMI + previsões salvas
C = cabauw.carrega(os.path.join(RAIZ, "rev/cab")); C = C.drop(columns=[c for c in C.columns if c.startswith("v") and C[c].isna().all()])
C["t"] = C.t.dt.round("10min"); cols = sorted([c for c in C.columns if c.startswith("v")], key=pl.z_of)
C, _ = pl.qc(C, cols); C = pl.prepara(C); C = C[C.t.dt.year == 2025].reset_index(drop=True); zn = np.array([pl.z_of(c) for c in cols])
ok("Cabauw: registros após o controle de qualidade", 45933, len(C), 0)
PC = np.load(os.path.join(T, "v103/pred_cabauw_C3C4.npz")); assert (PC["t"] == C.t.values.astype("datetime64[m]")).all()
yc = C.v200.values
ok("C3: redução da MLP sobre a linha de base tabular (%)", 0.8, 100*(1-rm(PC["C3_mlph_s42"][:, 1], yc)/rm(PC["C3_tab"][:, 1], yc)), 0.05)
ok("C4: redução da MLP sobre a linha de base tabular (%)", 5.6, 100*(1-rm(PC["C4_mlph_s42"][:, 1], yc)/rm(PC["C4_tab"][:, 1], yc)), 0.05)
R = loads2.compute(C[cols].values, zn=zn); op = (R["rews"] >= 3) & (R["rews"] <= 25); rt = R["Mtilt"][op]; w = R["rpm"][op]
V = C[cols].values.copy(); V[:, cols.index("v140")] = PC["C4_mlph_s42"][:, 0]; V[:, cols.index("v200")] = PC["C4_mlph_s42"][:, 1]
xt = loads2.compute(V, zn=zn)["Mtilt"][op]
ok("C4: R² do momento de inclinação, 10 min", 0.63, 1-((xt-rt)**2).mean()/rt.var(), 0.005)
ok("C4: RMSE do momento de inclinação (% da média do valor absoluto)", 50.0, 100*np.sqrt(((xt-rt)**2).mean())/np.abs(rt).mean(), 0.05)
ok("C4: desvio anual do momento equivalente (%)", -10.8, 100*(deq(xt, w, 10/3)/deq(rt, w, 10/3)-1), 0.05)
df = pd.DataFrame({"t": C.t[op].values, "x": xt, "r": rt}).set_index("t").resample("7D").mean().dropna(); e = df.x-df.r
ok("C4: R² do momento de inclinação, médias de 7 dias", 0.85, 1-(e**2).mean()/df.r.var(), 0.005)
n = sum(1 for x in L if x[3]); print(f"\n{n} de {len(L)} verificações conferem.")
