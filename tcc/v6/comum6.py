import numpy as np, pandas as pd
def rm(p, y): return float(np.sqrt(np.mean((p-y)**2)))
def tabela(tr, te, x, tg, extra=None, nb=10, ne=4, nmin=30):
    """Linha de base não paramétrica: razão média alvo/entrada por (hora, faixa de velocidade[, faixa de 'extra']),
    com faixas por quantis do treino; células com menos de nmin registros usam a razão da hora."""
    qb = np.unique(tr[x].quantile(np.linspace(0, 1, nb+1)[1:-1]).values); kb = lambda d: np.digitize(d[x].values, qb)
    ktr = [tr.hr.values, kb(tr)]; kte = [te.hr.values, kb(te)]
    if extra is not None:
        qe = np.unique(np.nanquantile(extra[0], np.linspace(0, 1, ne+1)[1:-1])); ktr.append(np.digitize(extra[0], qe)); kte.append(np.digitize(extra[1], qe))
    g = pd.DataFrame({"k": list(zip(*ktr)), "y": tr[tg].values, "x": tr[x].values}).groupby("k").agg(y=("y", "sum"), x=("x", "sum"), n=("y", "size"))
    rh = tr.groupby("hr")[tg].sum()/tr.groupby("hr")[x].sum(); rat = {k: r.y/r.x for k, r in g.iterrows() if r.n >= nmin}
    return te[x].values*np.array([rat.get(k, rh[k[0]]) for k in zip(*kte)])
def deq(x, rpm, m): return float((np.sum(rpm*np.abs(x)**m)/np.sum(rpm))**(1/m))
def eq_ci(Lx, Lr, rpm, blk, m, B=1000, seed=1):
    """Desvio (%) do equivalente de carga e IC 95% por bootstrap em blocos diários."""
    u, inv = np.unique(blk, return_inverse=True); nb = len(u)
    a = np.bincount(inv, rpm*np.abs(Lx)**m, nb); b = np.bincount(inv, rpm*np.abs(Lr)**m, nb)
    est = 100*((a.sum()/b.sum())**(1/m)-1); rng = np.random.default_rng(seed); bs = []
    for _ in range(B):
        i = rng.integers(0, nb, nb); bs.append(100*((a[i].sum()/b[i].sum())**(1/m)-1))
    return [float(est)] + [float(x) for x in np.percentile(bs, [2.5, 97.5])]
