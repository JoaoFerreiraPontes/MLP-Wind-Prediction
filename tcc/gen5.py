"""Macros e tabelas da v5 (tex5/num6.tex e tex5/tab_*5.tex)."""
import json, re, numpy as np
R = json.load(open("v5/res_v5.json")); B5 = json.load(open("v5/res_v5b.json")); DH = json.load(open("v5/dano_hora.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def pct(x, n=0, sign=False): return f(x, n, sign) + "\\%"
def ci(v, n=0): return f"{pct(v[0], n)} a {pct(v[1], n)}"
SL = {"S1": "Sa", "S2": "Sb", "S3": "Sc", "S4": "Sd", "S5": "Se"}
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh", "S5": "potcal"}
NM = {"fix": r"LP, $\alpha = 1/7$", "emp": r"LP, $\alpha$ empírico", "hora": r"LP, $\alpha$ por hora", "din": r"LP, $\alpha$ dinâmico",
      "calh": r"LP, $\alpha$ dinâmico calibrado por hora", "potcal": r"LP, $\alpha$ da potência calibrado por hora",
      "mlp": "MLP", "mlph": "MLP com hora", "gbmh": "GBM com hora"}
TIT = {"S1": "S1 -- 10~m", "S2": "S2 -- 10 e 40~m", "S3": "S3 -- 100~m", "S4": "S4 -- 40 e 100~m", "S5": "S5 -- vento de nacele, potência e hora"}
M = {}
# ---------- velocidade
V = R["vel"]
for s in V:
    for k in V[s]: M[f"Y{SL[s]}{k}"] = f(V[s][k]["v200"]["RMSE"])
    M[f"Y{SL[s]}Red"] = pct(R["ic_vel"][s]["red"]); M[f"Y{SL[s]}CI"] = ci(R["ic_vel"][s]["ic"]); M[f"Y{SL[s]}GBMCI"] = ci(R["ic_vel"][s]["gbm"])
    M[f"Y{SL[s]}rel"] = pct(V[s]["mlph"]["v200"]["RMSE_rel"], 1)
M["YSeVnacRed"] = pct(100*(1-V["S5"]["potcal"]["v200"]["RMSE"]/V["S5"]["hora"]["v200"]["RMSE"]))
# ---------- cargas S1-S4 (res_v5) e S5 coerente (res_v5b)
CG = {s: R["carga"][s] for s in ["S1", "S2", "S3", "S4"]}
b = B5["S5_P3_v2"]; CG["S5"] = {k: b[k] for k in ["hora", "potcal", "mlph"]}
for s, cg in CG.items():
    for k, v in cg.items():
        if k == "_ref": continue
        M[f"Y{SL[s]}Tilt{k}"] = pct(v["Mtilt"], 1); M[f"Y{SL[s]}Amp{k}"] = pct(v["Mamp"], 1)
        M[f"Y{SL[s]}Eq{k}"] = pct(v["eq_tilt"], 1, True); M[f"Y{SL[s]}Del{k}"] = pct(v["DEL_amp"], 1, True)
ICL = {s: R["ic_carga"][s] for s in ["S1", "S2", "S3", "S4"]}
for s, v in ICL.items():
    M[f"Y{SL[s]}TiltRed"] = pct(v["red"]["Mtilt"]); M[f"Y{SL[s]}TiltCI"] = ci(v["Mtilt"])
    M[f"Y{SL[s]}AmpRed"] = pct(v["red"]["Mamp"]); M[f"Y{SL[s]}AmpCI"] = ci(v["Mamp"])
M["YSeTiltRed"] = pct(100*(1-b["mlph"]["Mtilt"]/b["potcal"]["Mtilt"])); M["YSeTiltCI"] = ci(b["ic_Mtilt"])
M["YSeVred"] = pct(100*(1-b["mlph"]["RMSE_v200"]/b["potcal"]["RMSE_v200"])); M["YSeVCI"] = ci(b["ic_v200"])
M["YSemlphQ"] = f(b["mlph"]["RMSE_v200"]); M["YSeVcem"] = f(b["mlph"]["RMSE_v100"], 3); M["YSeVcemNac"] = f(b["potcal"]["RMSE_v100"], 3)
fx = [CG[s]["fix"]["eq_tilt"] for s in ["S1", "S2", "S3", "S4"]]; em = [CG[s]["emp"]["eq_tilt"] for s in ["S1", "S2", "S3", "S4"]]
M["YEqFixMin"] = pct(max(fx)); M["YEqFixMax"] = pct(min(fx)); M["YEqEmpMin"] = pct(max(em)); M["YEqEmpMax"] = pct(min(em))
hr = [CG[s][k]["eq_tilt"] for s in CG for k in CG[s] if k not in ("_ref", "fix", "emp", "mlp", "din")]
M["YEqHoraAbs"] = pct(max(abs(x) for x in hr), 1); M["YEqFixMaxAbs"] = pct(-min(fx)); M["YEqFixMinAbs"] = pct(-max(fx)); M["YEqEmpMaxAbs"] = pct(-min(em)); M["YEqEmpMinAbs"] = pct(-max(em))
# S4 com ruído de 2%
n = B5["S4_ruido2"]
for k in ["calh", "mlph"]:
    M[f"YSdn{k}"] = f(n[k]["RMSE_v200"]); M[f"YSdnTilt{k}"] = pct(n[k]["Mtilt"], 1); M[f"YSdnEq{k}"] = pct(n[k]["eq_tilt"], 1, True)
    M[f"YSdnAmp{k}"] = pct(n[k]["Mamp"], 1); M[f"YSdnDel{k}"] = pct(n[k]["DEL_amp"], 1, True)
M["YSdnTiltRed"] = pct(100*(1-n["mlph"]["Mtilt"]/n["calh"]["Mtilt"])); M["YSdnTiltCI"] = ci(n["ic_Mtilt"])
M["YSdnVRed"] = pct(100*(1-n["mlph"]["RMSE_v200"]/n["calh"]["RMSE_v200"]))
# sensibilidade de S5 ao ruído
RU = [("S5_P3_v2", "3\\% e 2\\%"), ("S5_P5_v3", "5\\% e 3\\%"), ("S5_P10_v5", "10\\% e 5\\%")]
for key, _ in RU:
    tag = {"S5_P3_v2": "a", "S5_P5_v3": "b", "S5_P10_v5": "c"}[key]; r = B5[key]
    for k in ["hora", "potcal", "mlph"]: M[f"YRu{tag}V{k}"] = f(r[k]["RMSE_v200"]); M[f"YRu{tag}T{k}"] = pct(r[k]["Mtilt"], 1)
    M[f"YRu{tag}VRed"] = pct(100*(1-r["mlph"]["RMSE_v200"]/r["potcal"]["RMSE_v200"])); M[f"YRu{tag}TRed"] = pct(100*(1-r["mlph"]["Mtilt"]/r["potcal"]["Mtilt"]))
# concentração
c = R["conc"]
M["YfracNoite"] = pct(c["frac_noite"]); M["YtiltNoite"] = pct(c["tilt_noite"]); M["YampNoite"] = pct(c["amp_noite"])
M["YtiltTop"] = pct(c["tilt_top20"]); M["YampTop"] = pct(c["amp_top20"]); M["YaNoiteP"] = f(c["alfa_up_noite_p90"]); M["YaDiaP"] = f(c["alfa_up_dia_p90"])
M["YtiltDiaCentro"] = pct(sum(DH["tilt"][9:16]), 1)
# campanha S5
cp = R["campanha_S5"]
for k in ["1", "3", "6"]:
    t = {"1": "um", "3": "tres", "6": "seis"}[k]
    M[f"YcSe{t}potcal"] = f(cp[k]["potcal"]); M[f"YcSe{t}mlph"] = f(cp[k]["mlph"]); M[f"YcSe{t}red"] = pct(100*(1-cp[k]["mlph"]/cp[k]["potcal"]), 0, True)
# sensor S5 direto
sd = R["sensor"]["S5_direto"]
M["YSeDirTilt"] = pct(sd["Mtilt"], 1); M["YSeDirAmp"] = pct(sd["Mamp"], 1); M["YSeDirEq"] = pct(sd["eq_tilt"], 1, True); M["YSeDirDel"] = pct(sd["DEL_amp"], 1, True)
M["YrefTilt"] = f"{R['carga']['S4']['_ref']['Mtilt']:,.0f}".replace(",", ".")
with open("tex5/num6.tex", "w") as fh:
    for k, v in M.items():
        assert re.fullmatch(r"[A-Za-z]+", k), k
        fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
# ---------- tabelas
def tab(nome, cap, lab, cols, head, linhas, fonte, spec=None):
    spec = spec or ("L " + "r"*(cols-1))
    with open(f"tex5/{nome}", "w") as fh:
        fh.write(f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}\\footnotesize\\setlength{{\\tabcolsep}}{{4pt}}\\setstretch{{1.05}}\n")
        fh.write(f"\\begin{{tabularx}}{{\\textwidth}}{{{spec}}}\\toprule\n{head}\\\\\\midrule\n")
        fh.write("\n".join(linhas) + "\n\\bottomrule\\end{tabularx}\\fonte{" + fonte + "}\\end{table}\n")
# velocidade
L = []
for s in ["S1", "S2", "S3", "S4", "S5"]:
    L.append(f"\\multicolumn{{6}}{{l}}{{\\textbf{{{TIT[s]}}}}}\\\\")
    ks = [k for k in ["fix", "emp", "hora", "din", "calh", "potcal", "mlp", "mlph", "gbmh"] if k in V[s]]
    best = min((k for k in ks if k not in ("mlp",)), key=lambda k: V[s][k]["v200"]["RMSE"])
    for k in ks:
        v = V[s][k]; a, bb = f(v["v160"]["RMSE"]), f(v["v200"]["RMSE"])
        if k == best: a, bb = f"\\textbf{{{a}}}", f"\\textbf{{{bb}}}"
        L.append(f"\\quad {NM[k]} & {a} & {bb} & {f(v['v200']['RMSE_rel'], 1)} & {f(v['v200']['vies'], 2, True)} & {f(v['v200']['v3'], 1, True)}\\\\")
tab("tab_cen5.tex", "Erro de estimativa da velocidade por cenário de informação no Mato Grande, validação deixando um mês de fora (2022)", "tab:cen", 6,
    r"Método & \shortstack[r]{RMSE\\160~m} & \shortstack[r]{RMSE\\200~m} & \shortstack[r]{RMSE 200~m\\(\% da média)} & \shortstack[r]{Viés\\200~m} & \shortstack[r]{Erro $v^3$\\200~m (\%)}", L,
    "Elaborada pelo autor (2026). RMSE e viés em m/s. Em negrito, o menor RMSE a 200~m de cada cenário. O cenário S5 inclui ruído de 3\\% na potência e de 2\\% no vento de nacele; os cenários S1 a S4 não têm ruído.")
# cargas
L = []; rows = {"S1": ["fix", "emp", "hora", "mlp", "mlph"], "S2": ["fix", "emp", "calh", "mlp", "mlph"], "S3": ["fix", "emp", "hora", "mlp", "mlph"],
                "S4": ["fix", "emp", "calh", "mlp", "mlph"], "S5": ["hora", "potcal", "mlph"]}
def linha(nm, v): return f"\\quad {nm} & {f(v['Mtilt'], 1)} & {f(v['eq_tilt'], 1, True)} & {f(v['Mamp'], 1)} & {f(v['DEL_amp'], 1, True)}\\\\"
for s in ["S1", "S2", "S3", "S4"]:
    L.append(f"\\multicolumn{{5}}{{l}}{{\\textbf{{{TIT[s]}}}}}\\\\"); L += [linha(NM[k], CG[s][k]) for k in rows[s]]
L.append("\\multicolumn{5}{l}{\\textbf{S4 com ruído de 2\\% nos níveis medidos}}\\\\"); L += [linha(NM[k], n[k]) for k in ["calh", "mlph"]]
L.append(f"\\multicolumn{{5}}{{l}}{{\\textbf{{{TIT['S5']}}}}}\\\\"); L += [linha(NM[k], CG["S5"][k]) for k in rows["S5"]]
tab("tab_cargas5.tex", "Erro nas cargas aerodinâmicas calculadas pela BEM com os perfis estimados, por cenário de informação", "tab:cargas", 5,
    r"Método & \shortstack[r]{Momento de inclinação\\RMSE (\%)} & \shortstack[r]{Inclinação\\equivalente (\%)} & \shortstack[r]{Amplitude 1P\\RMSE (\%)} & \shortstack[r]{DEL 1P\\(\%)}", L,
    "Elaborada pelo autor (2026). RMSE em porcentagem da média da referência, por registro de 5~minutos. Inclinação equivalente: desvio do momento de inclinação equivalente ($p = 10/3$) em relação à referência. DEL 1P: desvio da carga equivalente de fadiga da amplitude 1P ($m = 10$). Registros com REWS entre 3 e 25~m/s. Em S5, a MLP também estima o nível de 100~m, e as formulações analíticas usam o vento de nacele.")
# intervalos de confiança
L = []
for s in ["S1", "S2", "S3", "S4"]:
    L.append(f"{TIT[s].replace(' -- ', ', ')} & {NM[BEST[s]]} & {M[f'Y{SL[s]}Red']} & {M[f'Y{SL[s]}CI']} & {M[f'Y{SL[s]}TiltRed']} & {M[f'Y{SL[s]}TiltCI']}\\\\")
L.append(f"S4 com ruído de 2\\% & {NM['calh']} & {M['YSdnVRed']} & -- & {M['YSdnTiltRed']} & {M['YSdnTiltCI']}\\\\")
L.append(f"S5, nacele, potência e hora & {NM['potcal']} & {M['YSeRed']} & {M['YSeCI']} & {M['YSeTiltRed']} & {M['YSeTiltCI']}\\\\")
L.append("\\midrule"); L.append(f"S4, 40 e 100~m & GBM com hora & {pct(100*(1-V['S4']['mlph']['v200']['RMSE']/V['S4']['gbmh']['v200']['RMSE']), 1)} & {M['YSdGBMCI']} & -- & --\\\\")
tab("tab_ic5.tex", "Redução relativa de RMSE da MLP com hora em relação à referência indicada, com intervalo de confiança de 95\\% (\\textit{bootstrap} em blocos diários)", "tab:ic", 6,
    r"Cenário & Referência & \shortstack[r]{Redução,\\vento 200~m} & IC 95\% & \shortstack[r]{Redução, momento\\de inclinação} & IC 95\%", L,
    "Elaborada pelo autor (2026). Valores negativos indicam RMSE maior da MLP. No cenário S4 com ruído, o intervalo da velocidade não foi calculado. No cenário S5, a redução no momento de inclinação vem da avaliação em que a MLP também estima o nível de 100~m (Tabela~\\ref{tab:ruido5}).", spec="l L rrrr")
# sensibilidade ao ruído (S5)
L = []
for key, lab in RU:
    t = {"S5_P3_v2": "a", "S5_P5_v3": "b", "S5_P10_v5": "c"}[key]
    L.append(f"{lab} & {M[f'YRu{t}Vhora']} & {M[f'YRu{t}Vpotcal']} & {M[f'YRu{t}Vmlph']} & {M[f'YRu{t}VRed']} & {M[f'YRu{t}Tpotcal']} & {M[f'YRu{t}Tmlph']} & {M[f'YRu{t}TRed']}\\\\")
tab("tab_ruido5.tex", "Sensibilidade do cenário S5 ao ruído na potência e no vento de nacele", "tab:ruido5", 8,
    r"\shortstack[l]{Ruído (potência\\e nacele)} & \shortstack[r]{LP, $\alpha$\\por hora} & \shortstack[r]{LP, $\alpha$ da\\potência cal.} & \shortstack[r]{MLP\\com hora} & Redução & \shortstack[r]{Inclinação,\\$\alpha$ potência cal.} & \shortstack[r]{Inclinação,\\MLP} & Redução", L,
    "Elaborada pelo autor (2026). Colunas 2 a 5: RMSE a 200~m (m/s). Colunas 6 a 8: RMSE do momento de inclinação em porcentagem da média da referência. Reduções da MLP com hora em relação ao expoente da potência calibrado por hora.", spec="l rrrrrrr")
# campanha: tabela anterior + S5
tc = open("tex5/tab_camp.tex").read()
s5 = (f"\\midrule\nS5 (nacele e potência) & 1 & -- & {M['YcSeumpotcal']} & {M['YcSeummlph']} & {pct(100*(1-cp['1']['mlph']/cp['1']['potcal']))} & --\\\\\n"
      f" & 3 & -- & {M['YcSetrespotcal']} & {M['YcSetresmlph']} & {pct(100*(1-cp['3']['mlph']/cp['3']['potcal']))} & --\\\\\n"
      f" & 6 & -- & {M['YcSeseispotcal']} & {M['YcSeseismlph']} & {pct(100*(1-cp['6']['mlph']/cp['6']['potcal']))} & --\\\\\n")
tc = tc.replace("\\bottomrule", s5 + "\\bottomrule").replace(r"\shortstack[r]{LP, $\alpha$ din.\\calibrado por hora}", r"\shortstack[r]{LP, $\alpha$\\calibrado por hora}")
tc = tc.replace("Redução da MLP com hora em relação ao $\\alpha$ dinâmico calibrado por hora.", "Redução da MLP com hora em relação ao $\\alpha$ calibrado por hora: dinâmico em S2 e S4 e da potência em S5; valores negativos indicam RMSE maior da MLP. Em S5, o $\\alpha$ por hora e as vitórias não foram calculados.")
open("tex5/tab_camp5.tex", "w").write(tc)
# sensor virtual
ts = open("tex5/tab_sensor.tex").read()
s5 = (f"\\multicolumn{{3}}{{l}}{{\\textbf{{S5 -- vento de nacele, potência e hora}}}}\\\\\n"
      f"\\quad Duas etapas: LP, $\\alpha$ da potência calibrado por hora e BEM & {f(b['potcal']['Mamp'],1)} & {f(b['potcal']['Mtilt'],1)}\\\\\n"
      f"\\quad Duas etapas: MLP e BEM & {f(b['mlph']['Mamp'],1)} & {f(b['mlph']['Mtilt'],1)}\\\\\n"
      f"\\quad MLP direta (sensor virtual) & {f(sd['Mamp'],1)} & {f(sd['Mtilt'],1)}\\\\\n")
# reduz a tabela anterior às colunas de amplitude e inclinação
rows_old = []
for ln in ts.splitlines():
    if ln.startswith("\\quad"):
        c = [x.strip() for x in ln.rstrip("\\").split("&")]; rows_old.append(f"{c[0]} & {c[2]} & {c[4]}\\\\")
    elif ln.startswith("\\multicolumn{7}"): rows_old.append(ln.replace("\\multicolumn{7}", "\\multicolumn{3}"))
tab("tab_sensor5.tex", "Sensor virtual de carga: estimativa direta pela MLP comparada à estimativa em duas etapas", "tab:sensor", 3,
    r"Abordagem & \shortstack[r]{Amplitude 1P\\RMSE (\%)} & \shortstack[r]{Momento de inclinação\\RMSE (\%)}", rows_old + s5.strip().split("\n"),
    "Elaborada pelo autor (2026). RMSE em porcentagem da média da referência; validação deixando um mês de fora.")
print(len(M), "macros")
