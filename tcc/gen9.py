"""v9: macros (num10.tex) e tabelas novas ou corrigidas para a monografia (tex9) e o artigo (art9)."""
import json, re, shutil
for a, b in [("art8/tab_a1.tex", "art9/tab_a1.tex"), ("art8/tab_a2.tex", "art9/tab_a2.tex"), ("art8/tab_a4.tex", "art9/tab_a4.tex"), ("art8/tab_a3.tex", "art9/tab_a3.tex"), ("art8/tab_a5.tex", "art9/tab_a5.tex"), ("tex8/tab_cabauw.tex", "tex9/tab_cabauw.tex"), ("tex8/tab_s5.tex", "tex9/tab_s5.tex"), ("tex8/tab_blocos.tex", "tex9/tab_blocos.tex")]: shutil.copy(a, b)
f = lambda x, n=1: (f"{(0.0 if abs(x) < .5*10**-n else x):.{n}f}").replace(".", ",").replace("-", "−")
pc = lambda x, n=1: f(x, n) + r"\%"
ci = lambda v, n=1: f"{f(v[0], n)} ({f(v[1], n)} a {f(v[2], n)})"
W = json.load(open("v7/wk_rn.json")); WC = json.load(open("v7/wk_cab.json")); C9 = json.load(open("v9/cab9_principal.json"))
ST = json.load(open("v9/cab9_semtukey.json")); TK = json.load(open("v9/tukey.json")); G = json.load(open("v9/gbm9.json")); CP = json.load(open("v9/camp9.json"))
RS = json.load(open("resultados.json"))
M = {}
# GBM em S5 e C5
for s, n in [("S5", "Se"), ("C5", "Cc")]:
    g = G[s]["gbmh"]; m = G[s]["mlph"]
    M[f"Gb{n}"] = f(g["rmse200"], 2); M[f"Gb{n}Tilt"] = pc(g["Mtilt"]); M[f"Gb{n}Eq"] = pc(g["eq_tilt"][0]); M[f"Gb{n}Dif"] = f"{pc(g['mlp_vs_gbm_v200'][0])} ({f(g['mlp_vs_gbm_v200'][1])} a {f(g['mlp_vs_gbm_v200'][2])})"
M["GbMaxDif"] = r"1,3\%"
# Tukey
t = TK["cabauw"]; M["TkN"] = str(t["n_removidos"]); M["TkDias"] = str(len(t["datas"])); M["TkVmin"] = f(t["v80_removidos_min_max"][0], 0); M["TkVmax"] = f(t["v80_removidos_min_max"][1], 0)
M["TkRmin"] = f(t["rews_min"], 0)
s = ST["C4"]; M["TkMlp"] = f(s["mlph"]["rmse200"], 2); M["TkTab"] = pc(s["tab"]["red_v200"]["red"]); M["TkEq"] = pc(s["mlph"]["eq_tilt"][0]); M["TkFix"] = pc(s["fix"]["eq_tilt"][0])
M["TkHora"] = pc(s["hora"]["red_v200"]["red"])
# noite com elevação solar
nn = C9["noite"]["sol_abaixo"]; M["NsTempo"] = pc(100*nn["tempo"], 0); M["NsMancal"] = pc(100*nn["mancal"], 0); M["NsDano"] = pc(100*nn["dano1P"], 0)
# sensor virtual direto em C4
d = C9["C4"]["direto"]; M["DrCdTilt"] = pc(d["Mtilt"]); M["DrCdEq"] = pc(d["eq_tilt"][0]); M["DrCdDif"] = f"{pc(d['red_tilt_vs_duas_etapas']['red'])} ({f(d['red_tilt_vs_duas_etapas']['dia'][0])} a {f(d['red_tilt_vs_duas_etapas']['dia'][1])})"
M["DrCdDuas"] = pc(C9["C4"]["mlph"]["Mtilt"])
# campanhas contíguas no Mato Grande
best = lambda r: min(v for k, v in r.items() if k in ("hora", "calh_lim", "tab"))
for s, n in [("S2", "Sb"), ("S4", "Sd"), ("S5", "Se")]:
    for k, kn in [("1", "um"), ("3", "tres"), ("6", "seis")]:
        r = CP[s][k]; M[f"Cp{n}{kn}mlph"] = f(r["mlph"], 2); M[f"Cp{n}{kn}best"] = f(best(r), 2); M[f"Cp{n}{kn}red"] = pc(100*(1-r["mlph"]/best(r)), 0)
        M[f"Cp{n}{kn}vit"] = f"{r['vitorias']}/{r['n_inicios']}"
        for q in ("hora", "tab", "calh_lim"):
            if q in r: M[f"Cp{n}{kn}{q.replace('_', '')}"] = f(r[q], 2)
# tempo de inferência medido nesta revisão
M["WEmbTimeV"] = "7 a 9"
M["VCbEqmlphv"] = pc(C9["C4"]["mlph"]["eq_tilt"][0])
H = json.load(open("v9/hp9.json")); sel = "selecionada (128, 64), 1e-2"; pio = "pior (32, 16), 1e-3"
M["HpSbPior"] = pc(H["S2"][pio]["red_tab"][0]); M["HpSdPior"] = pc(H["S4"][pio]["red_tab"][0])
M["HpRmse"] = pc(max(100*(H[k][pio]["rmse200"]/H[k][sel]["rmse200"]-1) for k in ("S2", "S4")))
open("tex9/num10.tex", "w").write("".join(f"\\providecommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
open("art9/num10.tex", "w").write(open("tex9/num10.tex").read())
# ---------- Apêndice E: IC diários e semanais com as mesmas previsões do Capítulo 4
rows = []; ratios = []; lows = []
def lin(cen, ref, dia, sem):
    w = (sem[1]-sem[0])/(dia[1]-dia[0]); ratios.append(w); lows.append(sem[0])
    return f"{cen} & {ref} & {f(dia[0])} a {f(dia[1])} & {f(sem[0])} a {f(sem[1])} & {f(w)}\\\\"
NM = {"S1": "S1 (10~m)", "S2": "S2 (10 e 40~m)", "S3": "S3 (100~m)", "S4": "S4 (40 e 100~m)"}
AN = {"S1": r"$\alpha$ por hora", "S2": r"$\alpha$ din. cal. por hora", "S3": r"$\alpha$ por hora", "S4": r"$\alpha$ din. cal. por hora"}
for s in ["S1", "S2", "S3", "S4"]:
    rows.append(lin(NM[s], AN[s], W[s]["analitica"]["diario"], W[s]["analitica"]["semanal"])); rows.append(lin("", "Linha de base tabular", W[s]["tabela"]["diario"], W[s]["tabela"]["semanal"]))
c = C9["C3"]; rows.append(lin("C3 (80~m)", r"$\alpha$ por hora (protocolo)", c["hora"]["red_v200"]["dia"], c["hora"]["red_v200"]["sem"])); rows.append(lin("", "Linha de base tabular", c["tab"]["red_v200"]["dia"], c["tab"]["red_v200"]["sem"]))
c = C9["C4"]
for k, nm in [("calh", r"$\alpha$ din. cal. por hora (protocolo)"), ("calh_lim", r"$\alpha$ din. cal., expoente limitado"), ("hora", r"$\alpha$ por hora"), ("tab", "Linha de base tabular")]:
    rows.append(lin("C4 (40 e 80~m)" if k == "calh" else "", nm, c[k]["red_v200"]["dia"], c[k]["red_v200"]["sem"]))
rows.append(lin("N2 (25~m)", r"$\alpha$ por hora (protocolo)", WC["N2"]["hora"]["diario"], WC["N2"]["hora"]["semanal"])); rows.append(lin("", "Linha de base tabular", WC["N2"]["tabela"]["diario"], WC["N2"]["tabela"]["semanal"]))
old = open("tex9/tab_blocos.tex").read(); head = old.split(r"\begin{table}")[0]
head = head.replace("Em Cabauw e na SONDA, os intervalos foram recalculados com uma MLP de saída única para o nível-alvo, razão pela qual diferem ligeiramente dos apresentados no Capítulo~4.",
 "Os intervalos foram calculados com as mesmas previsões fora da amostra do Capítulo~4 (a mesma MLP multissaída), de modo que os intervalos com blocos diários coincidem com os das Tabelas~\\ref{tab:ic} e~\\ref{tab:cabauw}, a menos da variação da reamostragem na primeira casa decimal. Em C4, incluem-se a referência do protocolo e o expoente calibrado com expoente limitado. Os cenários S5 e C5 não foram incluídos; seus intervalos diários são os mais estreitos do trabalho.")
tb = (r"\begin{table}[H]\centering\caption{Intervalos de confiança de 95\% da redução de RMSE da MLP com hora (\%) com blocos diários e semanais}\label{tab:blocos}\footnotesize\setstretch{1.05}" + "\n"
      r"\begin{tabularx}{\textwidth}{l L r r r}\toprule" + "\n" r"Cenário & Referência & Blocos diários & Blocos semanais & \shortstack[r]{Razão entre\\larguras}\\\midrule" + "\n"
      + "\n".join(rows) + "\n" + r"\bottomrule\end{tabularx}\fonte{Elaborada pelo autor (2026). Nível-alvo: 200~m (50~m em N2). Blocos semanais: semanas ISO do calendário.}\end{table}" + "\n")
open("tex9/tab_blocos.tex", "w").write(head + tb)
open("tex9/num8.tex", "w").write(f"\\providecommand{{\\WkMin}}{{{f(min(ratios))}}}\n\\providecommand{{\\WkMax}}{{{f(max(ratios))}}}\n\\providecommand{{\\WkLow}}{{{pc(min(lows))}}}\n")
open("art9/num8.tex", "w").write(open("tex9/num8.tex").read())
# ---------- campanhas contíguas no Mato Grande (Tabela 4.4)
L = []
for s, nm, kb in [("S2", "S2 (10 e 40~m)", "calh_lim"), ("S4", "S4 (40 e 100~m)", "calh_lim"), ("S5", "S5 (nacele no cubo e potência)", None)]:
    for i, k in enumerate(["1", "3", "6"]):
        r = CP[s][k]; b = best(r)
        L.append(f"{nm if i == 0 else ''} & {k} & {f(r['hora'], 2)} & {f(r[kb], 2) if kb else '--'} & {f(r['tab'], 2)} & {f(r['mlph'], 2)} & {pc(100*(1-r['mlph']/b), 0)} & {r['vitorias']}/{r['n_inicios']}\\\\")
    if s != "S5": L.append(r"\midrule")
T = (r"\begin{table}[H]\centering\caption{RMSE médio a 200~m (m/s) em função da duração da campanha no nível-alvo, no Mato Grande}\label{tab:camp}\footnotesize\setlength{\tabcolsep}{3.5pt}\setstretch{1.05}" + "\n"
     r"\begin{tabularx}{\textwidth}{L c rrrrrr}\toprule" + "\n"
     r"Cenário & Meses & \shortstack[r]{LP, $\alpha$\\por hora} & \shortstack[r]{LP, $\alpha$ cal.,\\exp. limitado} & \shortstack[r]{Linha de\\base} & \shortstack[r]{MLP\\com hora} & Redução & \shortstack[r]{Vitórias\\da MLP}\\\midrule" + "\n"
     + "\n".join(L) + "\n" + r"\bottomrule\end{tabularx}\fonte{Elaborada pelo autor (2026). Treino com 1, 3 ou 6 meses consecutivos do calendário (janelas contíguas, sem retorno de dezembro a janeiro), teste nos demais meses, com um dia de separação; média sobre as janelas possíveis (12, 10 e 7). Redução: MLP em relação à melhor alternativa sem aprendizado de máquina. Vitórias: janelas em que a MLP teve o menor RMSE.}\end{table}" + "\n")
open("tex9/tab_camp6.tex", "w").write(T)
# ---------- busca em grade do GBM (Apêndice A)
L = []
for site, key in [("Adrar", "adrar"), ("Mato Grande", "rn")]:
    hp = RS[key]["hp_gbm"]
    for i, g in enumerate(RS[key]["grid_gbm"]):
        sel = (float(g["lr"]) == float(hp["lr"]) and int(g["leaves"]) == int(hp["leaves"]))
        L.append(f"{site if i == 0 else ''} & {f(float(g['lr']), 2)} & {g['leaves']} & {f(g['rmse_cv'], 3)}{' (selecionada)' if sel else ''}\\\\")
    if key == "adrar": L.append(r"\midrule")
T = (r"\begin{table}[H]\centering\caption{Busca em grade do GBM com hora (validação de origem móvel; Adrar: treino de 2015 a 2020, conjunto F4; Mato Grande: janeiro a agosto, cenário S2)}\label{tab:gridG}\footnotesize\setstretch{1.05}" + "\n"
     r"\begin{tabular}{l c c l}\toprule Base & Taxa de aprendizado & Folhas por árvore & RMSE de validação (m/s)\\\midrule" + "\n" + "\n".join(L) + "\n"
     r"\bottomrule\end{tabular}\fonte{Elaborada pelo autor (2026). Até 300 iterações, com parada antecipada.}\end{table}" + "\n")
open("tex9/tab_gridG.tex", "w").write(T)
# ---------- artigo: Tabela 2 com o GBM em S5 e Tabela 4 com C5 separado
a2 = open("art9/tab_a2.tex").read()
a2 = re.sub(r"(S5 & [^&]+ & [^&]+ & )-- &", lambda m: m.group(1) + f"{M['GbSe']} &", a2)
a2 = a2.replace("S5: anemômetro no cubo; o GBM não foi avaliado nesse cenário.", "S5: anemômetro no cubo.")
open("art9/tab_a2.tex", "w").write(a2)
a4 = open("art9/tab_a4.tex").read()
a4 = "\n".join(l for l in a4.split("\n") if not l.startswith("C5 &"))
a4 = a4.replace("Referência do protocolo: $\\alpha$ por hora (C3 e N2), $\\alpha$ dinâmico calibrado por hora (C4) e $\\alpha$ da potência calibrado por hora (C5).", "Referência do protocolo: $\\alpha$ por hora (C3 e N2) e $\\alpha$ dinâmico calibrado por hora (C4). O cenário C5 não consta da tabela (ver texto).")
a4 = a4.replace("; em C5, $\\alpha$ por hora.", ".")
a4 = a4.replace("\nN2 &", "\n\\midrule\nN2 &") if "\\midrule\nN2" not in a4 else a4
open("art9/tab_a4.tex", "w").write(a4)
# ---------- monografia: Tabela 4.9 (Cabauw) e Tabela 4.5 (S5) com o GBM
cb = open("tex9/tab_cabauw.tex").read()
cb = cb.replace(r"\multicolumn{7}{l}{\textbf{C5 -- aerogerador virtual (nacele no cubo, potência e hora)}}\\",
                r"\midrule\multicolumn{7}{l}{\textbf{C5 -- aerogerador virtual (análise complementar, não comparável a C3 e C4)}}\\")
g = G["C5"]["gbmh"]
cb = cb.replace(r"\quad MLP com hora, sem potência & 0,93",
                f"\\quad GBM com hora & {f(g['rmse200'], 2)} & {f(100*g['rmse200']/8.17, 1)} & {f(g['Mtilt'], 1)} & {f(g['eq_tilt'][0], 1)} & {ci(G['C5']['gbmh']['mlp_vs_gbm_v200'])} & {ci(G['C5']['gbmh']['mlp_vs_gbm_tilt'])}\\\\\n\\quad MLP com hora, sem potência & 0,93")
cb = cb.replace("Linhas \\textit{protocolo}: referência fixada antes dos dados.",
                "Linhas \\textit{protocolo}: referência fixada antes dos dados. Em C5, as cargas não foram calculadas para a referência do protocolo (--). C5: vento de nacele interpolado entre 80 e 140~m, níveis que também são alvos; erros absolutos otimistas.")
open("tex9/tab_cabauw.tex", "w").write(cb)
s5 = open("tex9/tab_s5.tex").read(); g = G["S5"]["gbmh"]
s5 = s5.replace("MLP com hora, sem potência &", f"GBM com hora & {f(g['rmse200'], 2)} & {pc(g['Mtilt'])} & {pc(g['eq_tilt'][0])} & -- & --\\\\\nMLP com hora, sem potência &", 1)
open("tex9/tab_s5.tex", "w").write(s5)
print(len(M), "macros;", "razões", f(min(ratios)), f(max(ratios)), "menor limite", f(min(lows)))

# ---------- quadros (conteúdo textual): Quadro 1 do artigo
q = open("art9/tab_a1.tex").read()
if "begin{quadro}" not in q: q = q.replace("\\begin{table}", "\\begin{quadro}").replace("\\end{table}", "\\end{quadro}")
q = q.replace("e o vento de nacele tem ruído de 2\\%.}", "e o vento de nacele tem ruído de 2\\%. Em C5, o vento de nacele é interpolado entre 80 e 140~m, e 140~m é também alvo: cenário complementar, que não sustenta conclusões.}")
open("art9/tab_a1.tex", "w").write(q)

# ---------- tabelas do artigo em largura total, com colunas espaçadas
for nm in ["tab_a2.tex", "tab_a3.tex", "tab_a4.tex"]:
    t = open(f"art9/{nm}").read()
    t = re.sub(r"\\begin\{tabularx\}\{\\textwidth\}\{([^}]*)\}", lambda m: "\\begin{tabular*}{\\textwidth}{@{\\extracolsep{\\fill}}" + m.group(1) + "}", t).replace("\\end{tabularx}", "\\end{tabular*}")
    open(f"art9/{nm}", "w").write(t)
t = open("art9/tab_a5.tex").read()
t = t.replace("\\scriptsize\\setlength{\\tabcolsep}{3.5pt}", "\\footnotesize\\setlength{\\tabcolsep}{2pt}").replace("\\begin{tabular}{l rr rr rrrr c}", "\\begin{tabular*}{\\textwidth}{@{\\extracolsep{\\fill}}l rr rr rrrr c}").replace("\\bottomrule\\end{tabular}", "\\bottomrule\\end{tabular*}")
open("art9/tab_a5.tex", "w").write(t)
