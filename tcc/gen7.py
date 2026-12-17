"""Macros e tabelas da v6 (tex7/num7.tex e tex7/tab_*6.tex)."""
import json, re, os, numpy as np
R5 = json.load(open("v5/res_v5.json")); B5 = json.load(open("v5/res_v5b.json")); RN = json.load(open("v6/res_rn6.json"))
CB = {}
for p in ["v6/res_cab6_A3.json", "v6/res_cab6_A4.json", "v6/res_cab6_B.json"]:
    if os.path.exists(p): CB.update(json.load(open(p)))
RV = json.load(open("/home/claude/rev/res_rev.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def pct(x, n=1, sign=False): return f(x, n, sign) + "\\%"
def ci(v, n=1): return f"{pct(v[1], n)} a {pct(v[2], n)}"
def eqs(v, n=1): return f"{pct(v[0], n, True)} ({f(v[1], n, True)} a {f(v[2], n, True)})"
SL = {"S1": "Sa", "S2": "Sb", "S3": "Sc", "S4": "Sd"}; M = {}
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
for s, c in SL.items():
    r = RN[s]
    M[f"Z{c}Tab"] = f(r["tab"]["rmse200"]); M[f"Z{c}TabRed"] = pct(r["tab"]["red_v200"][0]); M[f"Z{c}TabCI"] = ci(r["tab"]["red_v200"])
    M[f"Z{c}TabTiltRed"] = pct(r["tab"]["red_tilt"][0]); M[f"Z{c}TabTiltCI"] = ci(r["tab"]["red_tilt"])
    for k in r: M[f"Z{c}Eq{k.replace('_', '')}"] = eqs(r[k]["eq_tilt"]); M[f"Z{c}Tilt{k.replace('_', '')}"] = pct(r[k]["Mtilt"])
hr = [RN[s][k]["eq_tilt"][0] for s in SL for k in RN[s]] + [R5["carga"][s]["hora"]["eq_tilt"] for s in ["S1", "S3"]]
M["ZEqHoraAbs"] = pct(max(abs(x) for x in hr))
e = RN["S5h"]
for k, nm in [("hora", "hora"), ("tab", "tab"), ("mlph_semP", "semP"), ("mlph", "mlph")]:
    M[f"ZSe{nm}"] = f(e[k]["rmse200"]); M[f"ZSeTilt{nm}"] = pct(e[k]["Mtilt"]); M[f"ZSeEq{nm}"] = eqs(e[k]["eq_tilt"])
M["ZSeRedHora"] = pct(e["hora"]["red_v200"][0]); M["ZSeRedHoraCI"] = ci(e["hora"]["red_v200"]); M["ZSeRedTab"] = pct(e["tab"]["red_v200"][0]); M["ZSeRedTabCI"] = ci(e["tab"]["red_v200"])
M["ZSePot"] = pct(e["mlph_semP"]["red_v200"][0]); M["ZSePotCI"] = ci(e["mlph_semP"]["red_v200"])
M["ZSeTiltPot"] = pct(e["mlph_semP"]["red_tilt"][0]); M["ZSeTiltPotCI"] = ci(e["mlph_semP"]["red_tilt"]); M["ZSeTiltRedTab"] = pct(e["tab"]["red_tilt"][0])
M["ZSeTiltRedTabCI"] = ci(e["tab"]["red_tilt"]); M["ZSeDirTilt"] = pct(e["dir"]["Mtilt"]); M["ZSeDirEq"] = pct(e["dir"]["eq_tilt"][0], 1, True)
n = RN["S5h_ruido10_5"]; M["ZRumlph"] = f(n["mlph"]["rmse200"]); M["ZRuPot"] = pct(n["mlph_semP"]["red_v200"][0])
cp = RN["S5h_campanha"]
for k, t in [("1", "um"), ("3", "tres"), ("6", "seis")]:
    for m in ["hora", "tab", "mlph"]: M[f"ZcSe{t}{m}"] = f(cp[k][m])
# ---------- verificação
if CB:
    for c, cc in [("C3", "Ca"), ("C4", "Cb"), ("C5", "Cc")]:
        if c not in CB: continue
        if c not in CB: continue
        for k, v in CB[c].items():
            kk = k.replace("_", "")
            M[f"V{cc}{kk}"] = f(v["rmse200"]); M[f"V{cc}Rel{kk}"] = pct(v["rmse200_rel"])
            if "Mtilt" in v: M[f"V{cc}Tilt{kk}"] = pct(v["Mtilt"]); M[f"V{cc}Eq{kk}"] = eqs(v["eq_tilt"]); M[f"V{cc}Del{kk}"] = pct(v["DEL_amp"][0], 0, True)
            if "red_v200" in v: M[f"V{cc}Red{kk}"] = pct(v["red_v200"][0]); M[f"V{cc}RedCI{kk}"] = ci(v["red_v200"])
            if "red_tilt" in v: M[f"V{cc}TRed{kk}"] = pct(v["red_tilt"][0]); M[f"V{cc}TRedCI{kk}"] = ci(v["red_tilt"])
    if "N2" in CB:
        for k, v in CB["N2"].items():
            if k in ("n", "media25", "media50"): continue
            kk = k.replace("_", ""); M[f"VN{kk}"] = f(v["rmse50"], 3); M[f"VNRel{kk}"] = pct(v["rel"]); M[f"VNcubo{kk}"] = pct(v["v3"], 1, True)
            if "red" in v: M[f"VNRed{kk}"] = pct(v["red"][0]); M[f"VNRedCI{kk}"] = ci(v["red"])
        M["VNn"] = f"{CB['N2']['n']['avaliados']:,}".replace(",", "."); M["VNqc"] = str(CB["N2"]["n"]["bruto"]-CB["N2"]["n"]["apos_qc"])
        M["VNmedA"] = f(CB["N2"]["media25"]); M["VNmedB"] = f(CB["N2"]["media50"])
    M["VCn"] = f"{CB['n']['avaliados']:,}".replace(",", "."); M["VCop"] = f"{CB['n']['operacao']:,}".replace(",", ".")
    M["VCpot"] = f(RV["C5_pacote"]["potcal"]["rmse200"]); M["VCpotRed"] = pct(RV["C5_pacote"]["potcal"]["red"][0]); M["VCpotCI"] = ci(RV["C5_pacote"]["potcal"]["red"])
    M["VHfrac"] = pct(RV["H1"]["frac_noite"], 0); M["VHtilt"] = pct(RV["H1"]["tilt_noite"], 0); M["VHamp"] = pct(RV["H1"]["amp_noite"], 0)
    for cn, cc in [("camp_C3", "Ca"), ("camp_C4", "Cb"), ("camp_N2", "Nb")]:
        if cn not in CB: continue
        for k, t in [("1", "um"), ("3", "tres"), ("6", "seis")]:
            for m, v in CB[cn][k].items():
                if m != "n_inicios": M[f"Vc{cc}{t}{m.replace('_', '')}"] = f(v, 3 if cc == "Nb" else 2)
with open("tex7/num7.tex", "w") as fh:
    for k, v in M.items():
        assert re.fullmatch(r"[A-Za-z]+", k), k; fh.write(f"\\providecommand{{\\{k}}}{{{v}}}\n")
# ---------- tabelas
def tab(nome, cap, lab, head, linhas, fonte, spec, size="\\footnotesize", sep="3.5pt"):
    with open(f"tex7/{nome}", "w") as fh:
        fh.write(f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}{size}\\setlength{{\\tabcolsep}}{{{sep}}}\\setstretch{{1.05}}\n")
        fh.write(f"\\begin{{tabularx}}{{\\textwidth}}{{{spec}}}\\toprule\n{head}\\\\\\midrule\n" + "\n".join(linhas) + "\n\\bottomrule\\end{tabularx}\\fonte{" + fonte + "}\\end{table}\n")
NM = {"fix": r"LP, $\alpha = 1/7$", "emp": r"LP, $\alpha$ empírico", "hora": r"LP, $\alpha$ por hora", "calh": r"LP, $\alpha$ din. calibrado por hora",
      "calhlim": r"LP, $\alpha$ din. calibrado, expoente limitado", "tab": "Linha de base tabular", "mlp": "MLP sem hora", "mlph": "MLP com hora",
      "gbmh": "GBM com hora", "mlphsemP": "MLP com hora, sem potência", "potcal": r"LP, $\alpha$ da potência calibrado por hora"}
# IC (S1–S5)
L = []
TT = {"S1": "S1 (10~m)", "S2": "S2 (10 e 40~m)", "S3": "S3 (100~m)", "S4": "S4 (40 e 100~m)"}
for s in SL:
    r = RN[s]; b = BEST[s]; L.append(f"{TT[s]} & {f(r[b]['rmse200'])} & {f(r['tab']['rmse200'])} & {f(r['mlph']['rmse200'])} & {pct(r[b]['red_v200'][0])} ({f(r[b]['red_v200'][1],1)} a {f(r[b]['red_v200'][2],1)}) & {pct(r['tab']['red_v200'][0])} ({f(r['tab']['red_v200'][1],1)} a {f(r['tab']['red_v200'][2],1)}) & {pct(r['tab']['red_tilt'][0])} ({f(r['tab']['red_tilt'][1],1)} a {f(r['tab']['red_tilt'][2],1)})\\\\")
L.append(f"S5 (SCADA) & {f(e['hora']['rmse200'])} & {f(e['tab']['rmse200'])} & {f(e['mlph']['rmse200'])} & {pct(e['hora']['red_v200'][0])} ({f(e['hora']['red_v200'][1],1)} a {f(e['hora']['red_v200'][2],1)}) & {pct(e['tab']['red_v200'][0])} ({f(e['tab']['red_v200'][1],1)} a {f(e['tab']['red_v200'][2],1)}) & {pct(e['tab']['red_tilt'][0])} ({f(e['tab']['red_tilt'][1],1)} a {f(e['tab']['red_tilt'][2],1)})\\\\")
tab("tab_ic6.tex", "RMSE a 200~m e redução relativa da MLP com hora em relação à melhor formulação analítica e à linha de base tabular, com intervalo de confiança de 95\\%", "tab:ic",
    r"Cenário & \shortstack[r]{Melhor\\analítica} & \shortstack[r]{Linha de\\base tabular} & MLP & \shortstack[r]{Redução: vento,\\contra a analítica} & \shortstack[r]{Redução: vento,\\contra a linha de base} & \shortstack[r]{Redução: inclinação,\\contra a linha de base}", L,
    "Elaborada pelo autor (2026). RMSE em m/s. Melhor analítica: $\\alpha$ por hora em S1, S3 e S5 e $\\alpha$ dinâmico calibrado por hora em S2 e S4. Intervalos por \\textit{bootstrap} em blocos diários. Em S5, ruído de 3\\% na potência e 2\\% no vento de nacele.", "l rrr rrr", size="\\scriptsize", sep="2.5pt")
# S5
L = []
for k in ["hora", "tab", "mlph_semP", "mlph"]:
    v = e[k]; nn = n[k]; kk = k.replace("_", "")
    L.append(f"{NM[kk]} & {f(v['rmse200'])} & {pct(v['Mtilt'])} & {pct(v['eq_tilt'][0], 1, True)} & {f(nn['rmse200'])} & {pct(nn['Mtilt'])}\\\\")
L.append(f"MLP direta (sensor virtual) & -- & {pct(e['dir']['Mtilt'])} & {pct(e['dir']['eq_tilt'][0], 1, True)} & -- & --\\\\")
tab("tab_s5.tex", "Cenário S5 com o anemômetro no cubo: erro a 200~m e no momento de inclinação, com dois níveis de ruído", "tab:s5",
    r"Método & \shortstack[r]{RMSE 200~m\\(m/s)} & \shortstack[r]{Momento de\\inclinação (\%)} & \shortstack[r]{Inclinação\\equivalente} & \shortstack[r]{RMSE 200~m (m/s),\\ruído 10\% e 5\%} & \shortstack[r]{Momento de inclinação,\\ruído 10\% e 5\%}", L,
    "Elaborada pelo autor (2026). Colunas 2 a 4: ruído de 3\\% na potência e 2\\% no vento de nacele. Momento de inclinação: RMSE em porcentagem da média da referência. Inclinação equivalente: desvio em relação à referência ($p = 10/3$).", "L rrrrr")
# cargas: S1–S4 (res_v5) + tabela + S4 com ruído + S5 novo
def lin(nm, Mt, eq, Ma, de): return f"\\quad {nm} & {f(Mt, 1)} & {f(eq, 1, True)} & {f(Ma, 1)} & {f(de, 1, True)}\\\\"
TIT = {"S1": "S1 -- 10~m", "S2": "S2 -- 10 e 40~m", "S3": "S3 -- 100~m", "S4": "S4 -- 40 e 100~m"}
rows = {"S1": ["fix", "emp", "hora", "mlp", "mlph"], "S2": ["fix", "emp", "calh", "mlp", "mlph"], "S3": ["fix", "emp", "hora", "mlp", "mlph"], "S4": ["fix", "emp", "calh", "mlp", "mlph"]}
L = []
for s in SL:
    L.append(f"\\multicolumn{{5}}{{l}}{{\\textbf{{{TIT[s]}}}}}\\\\")
    for k in rows[s]:
        v = R5["carga"][s][k]; L.append(lin(NM[k], v["Mtilt"], v["eq_tilt"], v["Mamp"], v["DEL_amp"]))
        if k == ("hora" if s in ("S1", "S3") else "calh"):
            t = RN[s]["tab"]; L.append(lin(NM["tab"], t["Mtilt"], t["eq_tilt"][0], t["Mamp"], t["DEL_amp"][0]))
nb = B5["S4_ruido2"]; L.append("\\multicolumn{5}{l}{\\textbf{S4 com ruído de 2\\% nos níveis medidos}}\\\\")
for k in ["calh", "mlph"]: L.append(lin(NM[k], nb[k]["Mtilt"], nb[k]["eq_tilt"], nb[k]["Mamp"], nb[k]["DEL_amp"]))
L.append("\\multicolumn{5}{l}{\\textbf{S5 -- vento de nacele no cubo, potência e hora}}\\\\")
for k in ["hora", "tab", "mlph_semP", "mlph"]: v = e[k]; L.append(lin(NM[k.replace("_", "")], v["Mtilt"], v["eq_tilt"][0], v["Mamp"], v["DEL_amp"][0]))
tab("tab_cargas6.tex", "Erro nas cargas aerodinâmicas calculadas pela BEM com os perfis estimados, por cenário de informação", "tab:cargas",
    r"Método & \shortstack[r]{Momento de inclinação\\RMSE (\%)} & \shortstack[r]{Inclinação\\equivalente (\%)} & \shortstack[r]{Amplitude 1P\\RMSE (\%)} & \shortstack[r]{DEL 1P\\(\%)}", L,
    "Elaborada pelo autor (2026). RMSE em porcentagem da média da referência, por registro de 5~minutos. Inclinação equivalente: desvio do momento de inclinação equivalente ($p = 10/3$). DEL 1P: desvio da carga equivalente da amplitude 1P ($m = 10$). Registros com REWS entre 3 e 25~m/s.", "L rrrr")
# campanha: tabela anterior (S2, S4) + S5 novo
tc = open("tex5/tab_camp.tex").read()
s5 = "\\midrule\n" + "".join(f"{'S5 (nacele no cubo e potência)' if k == '1' else ''} & {k} & {f(cp[k]['hora'])} & {f(cp[k]['tab'])} & {f(cp[k]['mlph'])} & {pct(100*(1-cp[k]['mlph']/min(cp[k]['hora'], cp[k]['tab'])), 0)} & --\\\\\n" for k in ["1", "3", "6"])
tc = tc.replace("\\bottomrule", s5 + "\\bottomrule").replace(r"\shortstack[r]{LP, $\alpha$ din.\\calibrado por hora}", r"\shortstack[r]{LP, $\alpha$ calibrado\\ou linha de base}")
tc = tc.replace("Redução da MLP com hora em relação ao $\\alpha$ dinâmico calibrado por hora.", "Terceira coluna de valores: $\\alpha$ dinâmico calibrado por hora em S2 e S4 e linha de base tabular em S5; em S2 e S4, a linha de base tabular não foi avaliada nesta análise. Redução da MLP com hora em relação à melhor das duas colunas anteriores; valores negativos indicam RMSE maior da MLP. Em S5, as vitórias não foram calculadas. Como há um único ano, as janelas que passam de dezembro para janeiro unem meses do mesmo ano, não contíguos no tempo.")
open("tex7/tab_camp6.tex", "w").write(tc)
# sensor
ts = open("tex5/tab_sensor5.tex").read(); i = ts.index("\\multicolumn{3}{l}{\\textbf{S5"); j = ts.index("\\bottomrule")
s5 = ("\\multicolumn{3}{l}{\\textbf{S5 -- vento de nacele no cubo, potência e hora}}\\\\\n"
      f"\\quad Duas etapas: linha de base tabular e BEM & {f(e['tab']['Mamp'],1)} & {f(e['tab']['Mtilt'],1)}\\\\\n"
      f"\\quad Duas etapas: MLP e BEM & {f(e['mlph']['Mamp'],1)} & {f(e['mlph']['Mtilt'],1)}\\\\\n"
      f"\\quad MLP direta (sensor virtual) & {f(e['dir']['Mamp'],1)} & {f(e['dir']['Mtilt'],1)}\\\\\n")
open("tex7/tab_sensor6.tex", "w").write(ts[:i] + s5 + ts[j:])
# ---------- verificação
if CB and "C5" in CB and "C4" in CB:
    def lv(nm, v, k):
        r = lambda key: f"{f(v[key][0],1)} ({f(v[key][1],1)} a {f(v[key][2],1)})" if key in v else "--"
        tilt = f(v["Mtilt"], 1) if "Mtilt" in v else "--"; eq = f(v["eq_tilt"][0], 1, True) if "eq_tilt" in v else "--"
        return f"\\quad {nm} & {f(v['rmse200'])} & {f(v['rmse200_rel'],1)} & {tilt} & {eq} & {r('red_v200')} & {r('red_tilt')}\\\\"
    L = ["\\multicolumn{7}{l}{\\textbf{C3 -- 80~m}}\\\\"] + [lv(NM[k] + (" (protocolo)" if k == "hora" else ""), CB["C3"][k], k) for k in ["hora", "tab", "gbmh", "mlph"]]
    L += ["\\multicolumn{7}{l}{\\textbf{C4 -- 40 e 80~m}}\\\\"] + [lv(NM[k.replace('_', '')] + (" (protocolo)" if k == "calh" else ""), CB["C4"][k], k) for k in ["calh", "calh_lim", "hora", "tab", "gbmh", "mlph"]]
    pc = RV["C5_pacote"]["potcal"]
    L += ["\\multicolumn{7}{l}{\\textbf{C5 -- aerogerador virtual (nacele no cubo, potência e hora)}}\\\\",
          f"\\quad {NM['potcal']} (protocolo) & {f(pc['rmse200'])} & {f(100*pc['rmse200']/8.1674,1)} & -- & -- & {f(pc['red'][0],1)} ({f(pc['red'][1],1)} a {f(pc['red'][2],1)}) & --\\\\"]
    L += [lv(NM[k.replace('_', '')], CB["C5"][k], k) for k in ["hora", "tab", "mlph_semP", "mlph"]]
    tab("tab_cabauw.tex", "Verificação na torre de Cabauw (2025): erro a 200~m e no momento de inclinação, validação deixando um mês de fora", "tab:cabauw",
        r"Cenário e método & \shortstack[r]{RMSE\\(m/s)} & \shortstack[r]{RMSE\\(\% média)} & \shortstack[r]{Inclinação\\RMSE (\%)} & \shortstack[r]{Inclinação\\equiv. (\%)} & \shortstack[r]{Redução da MLP,\\vento (IC 95\%)} & \shortstack[r]{Redução da MLP,\\inclinação (IC 95\%)}", L,
        f"Elaborada pelo autor (2026), a partir de dados do KNMI. {M['VCn']} registros de 10~minutos; cargas nos {M['VCop']} registros com REWS entre 3 e 25~m/s. Inclinação equivalente com $p = 10/3$; intervalos de confiança na Seção~\\ref{{sec:verificacao}}. Linhas \\textit{{protocolo}}: referência fixada antes dos dados. Expoente limitado, linha de base tabular e MLP sem potência: análises acrescentadas após a obtenção dos dados.", "L rrrrrr")
    N = CB["N2"]; L = []
    for k in ["fix", "emp", "hora", "tab", "mlp", "gbmh", "mlph"]:
        v = N[k]; red = f"{f(v['red'][0],1)} ({f(v['red'][1],1)} a {f(v['red'][2],1)})" if "red" in v else "--"
        L.append(f"{NM[k]}{' (protocolo)' if k == 'hora' else ''} & {f(v['rmse50'],3)} & {f(v['rel'],1)} & {f(v['v3'],1,True)} & {red}\\\\")
    tab("tab_sonda.tex", "Verificação na Rede SONDA, São João do Cariri (junho de 2007 a maio de 2008): cenário N2, de 25 para 50~m", "tab:sonda",
        r"Método & \shortstack[r]{RMSE 50~m\\(m/s)} & \shortstack[r]{RMSE\\(\% média)} & \shortstack[r]{Erro $v^3$\\(\%)} & \shortstack[r]{Redução da MLP\\com hora (IC 95\%)}", L,
        f"Elaborada pelo autor (2026), a partir de dados do INPE. {M['VNn']} registros de 10~minutos. A estação não mede a 10~m, e os cenários N1 e N3 não se aplicam.", "L rrrr")
    L = []
    for cn, nm, cols in [("camp_C3", "C3 (80~m)", ["hora", "tab", "mlph"]), ("camp_C4", "C4 (40 e 80~m)", ["hora", "tab", "calh_lim", "mlph"]), ("camp_N2", "N2 (25~m)", ["hora", "tab", "mlph"])]:
        if cn not in CB: continue
        for i, k in enumerate(["1", "3", "6"]):
            v = CB[cn][k]; nd = 3 if cn == "camp_N2" else 2; best = min(v[c] for c in cols if c != "mlph")
            cl = f(v["calh_lim"], nd) if "calh_lim" in v else "--"
            L.append(f"{nm if i == 0 else ''} & {k} & {v['n_inicios']} & {f(v['hora'], nd)} & {f(v['tab'], nd)} & {cl} & {f(v['mlph'], nd)} & {pct(100*(1-v['mlph']/best), 1)}\\\\")
    tab("tab_campmed.tex", "RMSE médio a 200~m (Cabauw) e a 50~m (SONDA), em m/s, em função da duração da campanha no nível-alvo", "tab:campmed",
        r"Cenário & Meses & Inícios & \shortstack[r]{LP, $\alpha$\\por hora} & \shortstack[r]{Linha de\\base tab.} & \shortstack[r]{$\alpha$ din. cal.,\\exp. limitado} & \shortstack[r]{MLP\\com hora} & \shortstack[r]{Redução\\da MLP}", L,
        "Elaborada pelo autor (2026). Média sobre as janelas contíguas possíveis; teste nos demais meses, com um dia de separação. Redução em relação ao melhor método não neural da linha; valores negativos indicam RMSE maior da MLP.", "l rr rrrrr")
print(len(M), "macros")
