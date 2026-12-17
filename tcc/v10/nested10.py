"""v10: validação aninhada da escolha de hiperparâmetros da MLP (Mato Grande, S2/S4).
Para cada mês de teste (validação externa), a configuração é escolhida SÓ com os meses de treino (2 meses internos
de validação, com 1 dia de separação), entre as 9 da grade. Também guarda as previsões externas de todas as 9 configurações
em todos os meses, o que dá os limites inferior/superior de qualquer regra de seleção."""
import sys, json, time, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
for p in ["/home/claude/tcc/v2", "/home/claude/tcc/v6", "/home/claude/tcc/pkg/codigo_verificacao"]: sys.path.insert(0, p)
from common import fit_mlp, block_ci; from comum6 import tabela
s = sys.argv[1]; t0 = time.time()
P3 = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item(); D = pd.read_pickle("/home/claude/tcc/v3/D.pkl")
lv = {"S2": ["v10", "v40"], "S4": ["v40", "v100"]}[s]; Q = P3[s]; o = np.argsort(Q["idx"]); tg = Q["tg"]; j = tg.index("v200")
fh = [lv[1], f"d_{s}", "hs", "hc"]; y = D.v200.values; bd = D.t.dt.strftime("%m-%d").values
GRID = list(itertools.product([(32, 16), (64, 32), (128, 64)], [1e-4, 1e-3, 1e-2]))
def split(Dx, m):
    te = Dx[Dx.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); return Dx[(Dx.t < lo) | (Dx.t > hi)], te
outer = {g: np.zeros(len(D)) for g in range(len(GRID))}; sel = {}; inner_rmse = {}
tb = np.zeros(len(D))
for m in range(1, 13):
    tr, te = split(D, m); a = lambda d: np.log(d[lv[1]].clip(lower=.05)/d[lv[0]].clip(lower=.05))
    tb[te.index.values] = tabela(tr, te, lv[1], "v200", (a(tr).values, a(te).values), nb=8)
    # seleção interna: dois meses de validação dentro do treino, distantes do mês de teste
    vm = [((m - 1 + k) % 12) + 1 for k in (4, 8)]; sc = np.zeros(len(GRID))
    for v in vm:
        tri, vai = split(tr, v)
        for g, (h, lam) in enumerate(GRID):
            p = fit_mlp(tri[fh].values, tri[tg].values, vai[fh].values, hidden=h, alpha=lam)[:, j]
            sc[g] += np.sqrt(((p - vai.v200.values)**2).mean())/len(vm)
    sel[m] = int(np.argmin(sc)); inner_rmse[m] = sc.tolist()
    for g, (h, lam) in enumerate(GRID):
        outer[g][te.index.values] = fit_mlp(tr[fh].values, tr[tg].values, te[fh].values, hidden=h, alpha=lam)[:, j]
    print(s, m, "sel", GRID[sel[m]], round(time.time()-t0), flush=True)
rm = lambda q: float(np.sqrt(((q-y)**2).mean())); E = np.column_stack([outer[g] for g in range(len(GRID))])
nest = np.array([E[i, sel[D.mes.values[i]]] for i in range(len(D))])
# limites: em cada mês, a configuração com maior/menor erro quadrático médio externo
pior = np.zeros(len(D)); melhor = np.zeros(len(D))
for m in range(1, 13):
    k = (D.mes == m).values; err = ((E[k] - y[k, None])**2).mean(0); pior[k] = E[k, err.argmax()]; melhor[k] = E[k, err.argmin()]
R = {"grid": [str(g) for g in GRID], "sel_por_mes": {m: str(GRID[g]) for m, g in sel.items()}, "inner_rmse": inner_rmse,
     "tab_rmse": rm(tb), "publicado_mlph": rm(Q["mlph"][o, j])}
for nome, p in [("aninhada", nest), ("pior_por_mes", pior), ("melhor_por_mes", melhor), ("selecionada_128_64_1e-2", E[:, GRID.index(((128, 64), 1e-2))])]:
    R[nome] = {"rmse200": rm(p), "red_tab": [100*(1-rm(p)/rm(tb))] + [100*x for x in block_ci(tb-y, p-y, bd)]}
R["rmse_por_config"] = {str(g): rm(E[:, i]) for i, g in enumerate(GRID)}
json.dump(R, open(f"/home/claude/tcc/v10/nested_{s}.json", "w"), indent=1); print(json.dumps(R)[:1500])
