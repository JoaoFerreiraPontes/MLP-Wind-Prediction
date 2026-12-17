"""v3: predições fora da amostra (deixando um mês de fora) em todos os níveis não medidos de cada cenário,
para propagação às cargas BEM."""
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/tcc/v2"); from common import *
D = load_rn(); t0 = time.time()
Z = {"v10": 10, "v40": 40, "v100": 100, "v160": 160, "v200": 200}; LV = list(Z)
SC = {"S1": (["v10"], ["v40", "v100", "v160", "v200"]), "S2": (["v10", "v40"], ["v100", "v160", "v200"]),
      "S3": (["v100"], ["v40", "v160", "v200"]), "S4": (["v40", "v100"], ["v160", "v200"])}
def calib_hour(tr, te, b, r, tg):
    zb, zr, zt = Z[b], Z[r], Z[tg]; Lm, L = np.log(zr/zb), np.log(zt/zr)
    am = lambda d: np.log(d[r].clip(lower=.05)/d[b].clip(lower=.05))/Lm
    aup = np.log(tr[tg].clip(lower=.05)/tr[r].clip(lower=.05))/L; amt = am(tr)
    ok = amt.between(-.5, 1.5) & aup.between(-.5, 1.5); a_te = am(te).values; out = np.empty(len(te))
    for h in range(24):
        m = ok & (tr.hr == h); cf = np.polyfit(amt[m], aup[m], 1); mm = (te.hr == h).values; out[mm] = np.polyval(cf, a_te[mm])
    return te[r].values*(zt/zr)**out
def analytic(tr, te, lv, tg):
    r = lv[-1]; zr, zt = Z[r], Z[tg]; L = np.log(zt/zr); o = {}
    o["fix"] = te[r].values*(zt/zr)**(1/7)
    ae = np.log(tr[tg].mean()/tr[r].mean())/L; o["emp"] = te[r].values*(zt/zr)**ae
    ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g[r].mean())/L); o["hora"] = te[r].values*(zt/zr)**te.hr.map(ah).values
    if len(lv) == 2 and zt > zr:
        b = lv[0]; ad = np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(zr/Z[b])
        o["din"] = te[r].values*(zt/zr)**ad.values; o["calh"] = calib_hour(tr, te, b, r, tg)
    return o
P = {}
for s, (lv, tg) in SC.items():
    f0 = [lv[-1]] + ([f"d_{s}"] if len(lv) == 2 else []); fh = f0 + ["hs", "hc"]
    if len(lv) == 2: D[f"d_{s}"] = D[lv[1]] - D[lv[0]]
    pr = {}; idx = []
    for m in range(1, 13):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1); tr = D[(D.t < lo) | (D.t > hi)]
        an = {t: analytic(tr, te, lv, t) for t in tg}
        for k in an[tg[0]]:
            if all(k in an[t] for t in tg): pr.setdefault(k, []).append(np.column_stack([an[t][k] for t in tg]))
        pr.setdefault("mlp", []).append(fit_mlp(tr[f0].values, tr[tg].values, te[f0].values))
        pr.setdefault("mlph", []).append(fit_mlp(tr[fh].values, tr[tg].values, te[fh].values))
        pr.setdefault("gbmh", []).append(fit_gbm(tr[fh].values, tr[tg].values, te[fh].values))
        idx.append(te.index.values)
    P[s] = {"idx": np.concatenate(idx), "tg": tg, **{k: np.vstack(v) for k, v in pr.items()}}
    print(s, round(time.time()-t0), "s", list(pr), flush=True)
np.save("pred_v3.npy", P, allow_pickle=True); D.to_pickle("D.pkl"); print("fim", round(time.time()-t0))
