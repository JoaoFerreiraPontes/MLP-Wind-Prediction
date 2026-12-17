"""Cargas no rotor do IEA 3.4 MW a partir de perfis verticais (nós 10, 40, 100, 160 e 200 m) usando a tabela BEM."""
import numpy as np
import os; T = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tabela_bem.npz"))
Np, Tp, UG, VG, r, dr = T["Np"], T["Tp"], T["UG"], T["VG"], T["r"], T["dr"]
H, CONE, RHUB = 110.0, np.radians(3.0), 2.0
ZN = np.array([10, 40, 100, 160, 200.0]); LZ = np.log(ZN)
PSI = np.linspace(0, 2*np.pi, 36, endpoint=False)
TSR, WMIN, WRAT, RT = 8.01754386, 3.5386060475357093, 11.633938548501897, 64.91
def profile(V, z, zn=None):
    """Lei de potência por trechos entre os nós (linear em ln z x ln v). V: (N, nós); z: alturas."""
    zn = ZN if zn is None else np.asarray(zn, float); lzn = np.log(zn)
    lv = np.log(np.clip(V, .05, None)); zz = np.log(np.clip(z, zn[0], zn[-1])).ravel()
    k = np.clip(np.searchsorted(lzn, zz) - 1, 0, len(zn)-2); w = (zz - lzn[k])/(lzn[k+1] - lzn[k])
    return np.exp(lv[:, k]*(1-w) + lv[:, k+1]*w).reshape((V.shape[0],) + np.shape(z))
# REWS: 60 faixas horizontais entre as pontas
_nz = 60; _R = RT*np.cos(CONE); _zs = H - _R + (np.arange(_nz)+.5)*2*_R/_nz; _y = _zs - H
_A = 2*np.sqrt(np.clip(_R**2 - _y**2, 0, None)); _A /= _A.sum()
def rews(V, zn=None): return (profile(V, _zs, zn)**3 @ _A)**(1/3)
def _interp2(U, Vl):
    """Np e Tp interpolados bilinearmente. U: (N,), Vl: (N, nb, nr) -> (N, nb, nr)."""
    fu = np.clip((U - UG[0])/(UG[1]-UG[0]), 0, len(UG)-1.0001); iu = fu.astype(int); wu = (fu - iu)[:, None, None]
    fv = np.clip((Vl - VG[0])/(VG[1]-VG[0]), 0, len(VG)-1.0001); jv = fv.astype(int); wv = fv - jv
    ri = np.arange(len(r))[None, None, :]; iu3 = iu[:, None, None]
    def g(Tb): return ((1-wu)*((1-wv)*Tb[iu3, jv, ri] + wv*Tb[iu3, jv+1, ri]) + wu*((1-wv)*Tb[iu3+1, jv, ri] + wv*Tb[iu3+1, jv+1, ri]))
    return g(Np), g(Tp)
def compute(V, chunk=3000, zn=None):
    """Retorna dict com REWS, rotação, momento flapwise médio e amplitude 1P (raiz da pá, kN.m),
    empuxo médio (kN), momento de inclinação médio do rotor (kN.m) e potência aerodinâmica (kW)."""
    out = {k: np.empty(len(V)) for k in ["rews", "rpm", "Mflap", "Mamp", "Thr", "Mtilt", "Pot"]}
    zsec = H + np.outer(np.cos(PSI), r*np.cos(CONE))          # (36, nr)
    for a in range(0, len(V), chunk):
        Vc = V[a:a+chunk]; Ur = rews(Vc, zn); U = np.clip(Ur, UG[0], UG[-1]); om = np.clip(TSR*U/RT*30/np.pi, WMIN, WRAT)
        Vl = profile(Vc, zsec, zn)                                  # (n, 36, nr)
        n_, t_ = _interp2(U, Vl)
        M = (n_*(r - RHUB)*dr).sum(2)/1e3                       # momento flapwise na raiz por azimute (kN.m)
        Fn = (n_*dr).sum(2); Mt = (n_*r*dr*np.cos(PSI)[None, :, None]).sum(2); Q = (t_*r*dr).sum(2)
        # três pás defasadas de 120 graus: médias sobre o azimute equivalem à soma das três pás
        out["rews"][a:a+chunk] = Ur; out["rpm"][a:a+chunk] = om
        out["Mflap"][a:a+chunk] = M.mean(1); out["Mamp"][a:a+chunk] = (M.max(1) - M.min(1))/2
        out["Thr"][a:a+chunk] = 3*Fn.mean(1)/1e3; out["Mtilt"][a:a+chunk] = 3*Mt.mean(1)/1e3
        out["Pot"][a:a+chunk] = 3*Q.mean(1)*om*np.pi/30/1e3
    return out
def del_eq(amp, rpm, m=10, dt_min=5.0):
    """Carga equivalente de dano (amplitude) para os ciclos 1P de todos os registros (n = rpm x duração)."""
    n = rpm*dt_min; return float((np.sum(n*(2*amp)**m)/np.sum(n))**(1/m))
