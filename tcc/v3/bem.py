"""Modelo BEM quase-estacionário do IEA 3.4 MW (rotor de 130 m, cubo a 110 m) com perfil vertical arbitrário.
Cargas seccionais tabeladas em função da velocidade local e do ponto de operação; integração por azimute."""
import yaml, numpy as np, warnings
warnings.filterwarnings("ignore")
from wisdem.ccblade.ccblade import CCBlade, CCAirfoil
import os, sysconfig  # arquivo da turbina distribuído com o WISDEM (pasta examples); IEA34_YAML permite indicar outro caminho
_yaml = os.environ.get("IEA34_YAML", os.path.join(sysconfig.get_paths()["purelib"], "examples", "02_reference_turbines", "IEA-3p4-130-RWT.yaml"))
with open(_yaml) as _f: Y = yaml.safe_load(_f)
A = Y["assembly"]; C = Y["control"]; bl = Y["components"]["blade"]
H = float(A["hub_height"]); Rhub = Y["components"]["hub"]["diameter"]/2; cone = float(Y["components"]["hub"]["cone_angle"])
zax = bl["reference_axis"]["z"]; Lb = zax["values"][-1]; Rtip = Rhub + Lb*np.cos(np.radians(cone))
o = bl["outer_shape"]; NS = 30
s = np.linspace(0, 1, NS+2)[1:-1]  # posições adimensionais ao longo da pá (exclui extremidades)
r = Rhub + s*Lb
chord = np.interp(s, o["chord"]["grid"], o["chord"]["values"])
twist = np.interp(s, o["twist"]["grid"], o["twist"]["values"])
afs = {a["name"]: a for a in Y["airfoils"]}
ag = np.linspace(-180, 180, 361)
def polar(nm):
    p = afs[nm]["polars"][0]["re_sets"][0]
    return [np.interp(ag, p[k]["grid"], p[k]["values"]) for k in ("cl", "cd", "cm")]
pos = [(a["name"], a["spanwise_position"]) for a in o["airfoils"]]
AF = []
for si in s:
    k = max(i for i, (_, p) in enumerate(pos) if p <= si); k2 = min(k+1, len(pos)-1)
    w = 0 if k2 == k else (si-pos[k][1])/(pos[k2][1]-pos[k][1])
    p1, p2 = polar(pos[k][0]), polar(pos[k2][0])
    cl, cd, cm = [(1-w)*a + w*b for a, b in zip(p1, p2)]
    AF.append(CCAirfoil(ag, [6e6], cl, cd, cm))
RHO = 1.225
rotor = CCBlade(r, chord, twist, AF, Rhub, Rtip, B=3, rho=RHO, precone=cone, tilt=0.0, yaw=0.0, shearExp=0.0, hubHt=H, nSector=1)
TSR = C["optimal_tsr"]; WMIN, WRAT = C["min_rotor_speed"], C["rated_rotor_speed"]
PT = C["min_pitch_table"]
URAT = 9.8  # velocidade nominal do IEA 3.4 MW
def _pmin(U): return float(np.interp(U, PT["wind_speed"], PT["min_pitch"]))
def _P(U, om, pi): return float(rotor.evaluate([U], [om], [pi])[0]["P"][0])
PRAT = _P(URAT, WRAT, _pmin(URAT))
from scipy.optimize import brentq
_cache = {}
def oper(U):
    """Rotação (rpm) e passo (graus) em regime permanente para a velocidade efetiva U:
    TSR ótimo limitado às rotações mínima e nominal; acima da nominal, passo que mantém a potência nominal."""
    U = float(U); om = float(np.clip(TSR*U/Rtip*30/np.pi, WMIN, WRAT)); pm = _pmin(U)
    if U <= URAT: return om, pm
    k = round(U, 3)
    if k not in _cache:
        _cache[k] = brentq(lambda p: _P(U, om, p) - PRAT, pm, 40.0) if _P(U, om, pm) > PRAT else pm
    return om, _cache[k]
dr = np.gradient(r)
UG = np.arange(3.0, 25.01, 0.5)           # ponto de operação (velocidade efetiva do rotor)
VG = np.arange(0.5, 32.01, 0.5)           # velocidade local na seção
def build_table():
    Np = np.zeros((len(UG), len(VG), NS)); Tp = np.zeros_like(Np)
    for i, U in enumerate(UG):
        om, pi = oper(U)
        for j, V in enumerate(VG):
            L = rotor.distributedAeroLoads(np.full(NS, V), om, pi, 0.0)[0]
            Np[i, j], Tp[i, j] = L["Np"], L["Tp"]
    return Np, Tp
if __name__ == "__main__":
    import time; t = time.time()
    Np, Tp = build_table(); np.savez("tabela_bem.npz", Np=Np, Tp=Tp, UG=UG, VG=VG, r=r, dr=dr)
    print("tabela", Np.shape, round(time.time()-t, 1), "s")
    # verificação: curva de potência e empuxo com vento uniforme
    out = []
    for U in [4, 6, 8, 9, 9.8, 10.5, 12, 15, 20, 25]:
        om, pi = oper(U); e = rotor.evaluate([U], [om], [pi])[0]
        out.append((U, round(om, 2), round(pi, 2), round(float(e["P"][0])/1e6, 3), round(float(e["T"][0])/1e3, 1), round(float(e["CP"][0]) if "CP" in e else float(e["P"][0])/(0.5*RHO*np.pi*Rtip**2*U**3), 3)))
    for x in out: print(x)
    print("R =", round(Rtip, 2), "H =", H, "Rhub =", Rhub)
