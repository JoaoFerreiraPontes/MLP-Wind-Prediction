"""Procedimento comum de avaliação (v5), aplicável a qualquer base com vento em várias alturas.
Entrada: DataFrame com colunas t (hora local), v<z> (m/s) para cada altura z, e opcionalmente outras.
Mesmas formulações, modelos e validação do estudo no Mato Grande."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fit_mlp, fit_gbm, metrics, block_ci
def prepara(D):
    D = D.sort_values("t").drop_duplicates("t").reset_index(drop=True)
    D["h"] = D.t.dt.hour + D.t.dt.minute/60; D["hr"] = D.t.dt.hour; D["mes"] = D.t.dt.month
    D["hs"] = np.sin(2*np.pi*D.h/24); D["hc"] = np.cos(2*np.pi*D.h/24); return D
def qc(D, cols, vmax=50):
    n0 = len(D); D = D.dropna(subset=cols)
    for c in cols: D = D[D[c].between(0, vmax)]
    for c in cols:
        q1, q3 = D[c].quantile([.25, .75]); i = q3 - q1; D = D[D[c].between(q1-3*i, q3+3*i)]
    return D.reset_index(drop=True), {"bruto": n0, "apos_qc": len(D)}
def z_of(c): return float(c[1:])
def _calib_hour(tr, te, b, r, tg):
    zb, zr, zt = z_of(b), z_of(r), z_of(tg); Lm, L = np.log(zr/zb), np.log(zt/zr)
    am = lambda d: np.log(d[r].clip(lower=.05)/d[b].clip(lower=.05))/Lm
    aup = np.log(tr[tg].clip(lower=.05)/tr[r].clip(lower=.05))/L; amt = am(tr)
    ok = amt.between(-.5, 1.5) & aup.between(-.5, 1.5); a_te = am(te).values; out = np.empty(len(te))
    for h in range(24):
        m = ok & (tr.hr == h); cf = np.polyfit(amt[m], aup[m], 1); mm = (te.hr == h).values; out[mm] = np.polyval(cf, a_te[mm])
    return te[r].values*(zt/zr)**out
def analiticos(tr, te, lv, tg):
    r = lv[-1]; zr, zt = z_of(r), z_of(tg); L = np.log(zt/zr); o = {}
    o["fix"] = te[r].values*(zt/zr)**(1/7)
    o["emp"] = te[r].values*(zt/zr)**(np.log(tr[tg].mean()/tr[r].mean())/L)
    ah = tr.groupby("hr").apply(lambda g: np.log(g[tg].mean()/g[r].mean())/L); o["hora"] = te[r].values*(zt/zr)**te.hr.map(ah).values
    if len(lv) == 2 and zt > zr:
        b = lv[0]; ad = np.log(te[r].clip(lower=.05)/te[b].clip(lower=.05))/np.log(zr/z_of(b))
        o["din"] = te[r].values*(zt/zr)**ad.values; o["calh"] = _calib_hour(tr, te, b, r, tg)
    return o
def folds_mes(D):
    for m in sorted(D.mes.unique()):
        te = D[D.mes == m]; lo, hi = te.t.min()-pd.Timedelta(days=1), te.t.max()+pd.Timedelta(days=1)
        tr = D[(D.t < lo) | (D.t > hi)]
        if len(tr) and len(te): yield tr, te
def cenario(D, lv, tg, extra=None, gbm=True):
    """Predições fora da amostra (um mês de fora). lv: níveis medidos; tg: níveis-alvo."""
    D = D.copy(); f0 = [lv[-1]]
    if len(lv) == 2: D["_dv"] = D[lv[1]] - D[lv[0]]; f0 = f0 + ["_dv"]
    if extra: f0 = f0 + extra
    fh = f0 + ["hs", "hc"]; pr, idx = {}, []
    for tr, te in folds_mes(D):
        an = {t: analiticos(tr, te, lv, t) for t in tg}
        for k in an[tg[0]]:
            if all(k in an[t] for t in tg): pr.setdefault(k, []).append(np.column_stack([an[t][k] for t in tg]))
        pr.setdefault("mlp", []).append(fit_mlp(tr[f0].values, tr[tg].values, te[f0].values))
        pr.setdefault("mlph", []).append(fit_mlp(tr[fh].values, tr[tg].values, te[fh].values))
        if gbm: pr.setdefault("gbmh", []).append(fit_gbm(tr[fh].values, tr[tg].values, te[fh].values))
        idx.append(te.index.values)
    return {"idx": np.concatenate(idx), "tg": tg, **{k: np.vstack(v) for k, v in pr.items()}}
def avalia(D, P, ref_com_hora):
    """Métricas por método e alvo; IC da MLP com hora contra a melhor analítica com hora (blocos diários)."""
    E = D.loc[P["idx"]]; blk = E.t.dt.strftime("%Y-%m-%d").values; R = {"metricas": {}, "ic": {}}
    for k in [k for k in P if k not in ("idx", "tg")]:
        R["metricas"][k] = {t: metrics(P[k][:, j], E[t].values) | {"RMSE_rel": 100*metrics(P[k][:, j], E[t].values)["RMSE"]/E[t].mean()}
                            for j, t in enumerate(P["tg"])}
    for j, t in enumerate(P["tg"]):
        y = E[t].values; b = P[ref_com_hora][:, j] - y; m = P["mlph"][:, j] - y
        R["ic"][t] = {"ref": ref_com_hora, "reducao": float(100*(1-np.sqrt((m**2).mean())/np.sqrt((b**2).mean()))), "ic95": [100*x for x in block_ci(b, m, blk)]}
    return R
def campanha(D, lv, tg_alvo, ks=(1, 3, 6)):
    """Treino com k meses consecutivos e teste nos demais (um dia de separação); média sobre os inícios possíveis."""
    D = D.copy(); f = [lv[-1]] + (["_dv"] if len(lv) == 2 else []) + ["hs", "hc"]
    if len(lv) == 2: D["_dv"] = D[lv[1]] - D[lv[0]]
    meses = sorted(D.mes.unique()); R = {}
    for k in [k for k in ks if k < len(meses)]:
        acc = {}
        for i0 in range(len(meses)):
            ms = [meses[(i0+i) % len(meses)] for i in range(k)]; tr = D[D.mes.isin(ms)]; te = D[~D.mes.isin(ms)]
            lo, hi = tr.t.min()-pd.Timedelta(days=1), tr.t.max()+pd.Timedelta(days=1)
            if i0 + k <= len(meses): te = te[(te.t < lo) | (te.t > hi)]
            if len(te) == 0 or len(tr) == 0: continue
            y = te[tg_alvo].values; an = analiticos(tr, te, lv, tg_alvo)
            best = "calh" if "calh" in an else "hora"
            p = fit_mlp(tr[f].values, tr[[tg_alvo]].values, te[f].values)[:, 0]
            for nm, v in [(best, an[best]), ("mlph", p)]: acc.setdefault(nm, []).append(float(np.sqrt(((v-y)**2).mean())))
        R[k] = {nm: float(np.mean(v)) for nm, v in acc.items()}
    return R
def cargas(D, P, zn, niveis, metodo_lista):
    """Cargas BEM com o perfil de referência e com os níveis estimados por cada método (demais níveis de referência)."""
    import loads2
    E = D.loc[P["idx"]].reset_index(drop=True); cols = [f"v{int(z)}" for z in zn]
    ref = loads2.compute(E[cols].values, zn=zn); op = (ref["rews"] >= 3) & (ref["rews"] <= 25)
    out = {"_ref": {k: float(np.abs(ref[k][op]).mean()) for k in ["Mamp", "Mtilt", "Thr", "Mflap", "Pot"]}}
    def deq(x, rpm, m): n = rpm*1.0; return float((np.sum(n*np.abs(x)**m)/np.sum(n))**(1/m))
    for k in metodo_lista:
        V = E[cols].values.copy()
        for j, t in enumerate(P["tg"]): V[:, cols.index(t)] = P[k][:, j]
        L = loads2.compute(V, zn=zn)
        out[k] = {q: float(100*np.sqrt(((L[q][op]-ref[q][op])**2).mean())/np.abs(ref[q][op]).mean()) for q in ["Mamp", "Mtilt", "Thr", "Mflap", "Pot"]}
        out[k]["DEL_amp"] = float(100*(deq(2*L["Mamp"][op], ref["rpm"][op], 10)/deq(2*ref["Mamp"][op], ref["rpm"][op], 10)-1))
        out[k]["eq_tilt"] = float(100*(deq(L["Mtilt"][op], ref["rpm"][op], 10/3)/deq(ref["Mtilt"][op], ref["rpm"][op], 10/3)-1))
    return out
def cenario_turbina(D, cols, zn, sP=0.03, sv=0.02, seed=2026, H=110.0):
    """Cenário de turbina sem LiDAR com perfil medido: aerogerador virtual (BEM) gera a potência a partir do perfil
    medido; vento de nacele = perfil interpolado no cubo. Ruído multiplicativo sP (potência) e sv (nacele).
    Alvos: todos os níveis que interceptam o rotor (45 a 175 m) ou o delimitam. Métodos: hora, potcal, mlph."""
    import loads2
    D = D.copy(); rng = np.random.default_rng(seed); V = D[cols].values; zn = np.asarray(zn, float)
    L = loads2.compute(V, zn=zn); D["_pot"] = L["Pot"]; D["_rews"] = L["rews"]
    D["vnac"] = loads2.profile(V, np.array([H]), zn)[:, 0]*(1+sv*rng.standard_normal(len(D)))
    D["Pscada"] = D._pot*(1+sP*rng.standard_normal(len(D)))
    UG = np.arange(3.0, 9.8, 0.02); PU = np.array([loads2.compute(np.full((1, len(zn)), u), zn=zn)["Pot"][0] for u in UG]); PRAT = PU[-1]
    AG = np.linspace(-0.12, 1.0, 225); G = np.array([loads2.rews(((zn/H)**a)[None, :], zn)[0] for a in AG])
    ok = np.all(np.diff(G) > 0); AG, G = (AG, G) if ok else (AG[AG >= 0], G[AG >= 0])
    D["rewsP"] = np.interp(D.Pscada, PU, UG); D["abaixo"] = (D.Pscada < 0.97*PRAT) & (D.Pscada > PU[0])
    D["aP"] = np.where(D.abaixo, np.interp(D.rewsP/D.vnac, G, AG), np.nan)
    lo_, hi_ = H - 65, H + 65
    tg = [c for c, z in zip(cols, zn) if (lo_ <= z <= hi_) or z == zn[zn < lo_].max(initial=-1) or z == zn[zn > hi_].min(initial=1e9)]
    F = ["vnac", "Pscada", "hs", "hc"]; pr, idx = {}, []
    for tr, te in folds_mes(D):
        o = {"hora": [], "potcal": []}
        for c in tg:
            Lz = np.log(z_of(c)/H); ah = tr.groupby("hr").apply(lambda g: np.log(g[c].mean()/g.vnac.mean())/Lz); a = te.hr.map(ah).values
            o["hora"].append(te.vnac.values*(z_of(c)/H)**a)
            aobs = np.log(tr[c].clip(lower=.05)/tr.vnac.clip(lower=.05))/Lz; out = a.copy()
            for h in range(24):
                m = tr.abaixo & (tr.hr == h) & aobs.between(-.5, 1.5) & tr.aP.between(AG[0]+.01, AG[-1]-.05)
                if m.sum() > 30:
                    cf = np.polyfit(tr.aP[m], aobs[m], 1); mm = ((te.hr == h) & te.abaixo).values; out[mm] = np.polyval(cf, te.aP.values[mm])
            o["potcal"].append(te.vnac.values*(z_of(c)/H)**out)
        for k, v in o.items(): pr.setdefault(k, []).append(np.column_stack(v))
        pr.setdefault("mlph", []).append(fit_mlp(tr[F].values, tr[tg].values, te[F].values)); idx.append(te.index.values)
    return {"idx": np.concatenate(idx), "tg": tg, **{k: np.vstack(v) for k, v in pr.items()}}, D
