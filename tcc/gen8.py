import json, numpy as np, pandas as pd
U = json.load(open("/home/claude/tcc/v8/util_cab.json")); R = json.load(open("/home/claude/tcc/v6/res_rn6.json"))
D = pd.read_pickle("/home/claude/tcc/v3/D_loads.pkl"); op = (D.L_rews >= 3) & (D.L_rews <= 25); t = D.L_Mtilt[op]
def r2(rel): rm = rel/100*t.abs().mean(); return 1-rm**2/t.var()
f = lambda x, d=2: (f"{(0.0 if abs(x) < 0.5*10**-d else x):.{d}f}".replace(".", ",")).replace("-", "$-$")
k0 = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "$-$")
C = U["C4"]; ref = C["ref"]; M = {}
M["UvMed"] = f(ref["v200_media"]); M["UvDp"] = f(ref["v200_dp"]); M["UtMed"] = k0(ref["tilt_media"]); M["UtDp"] = k0(ref["tilt_dp"])
for k, n in [("fix", "Fix"), ("hora", "Hora"), ("tab", "Tab"), ("mlph", "Mlp")]:
    c = C[k]; M[f"U{n}Rv"] = f(c["R2_v200"]); M[f"U{n}Rdv"] = f(c["R2_dv"]); M[f"U{n}Tk"] = k0(c["rmse_tilt_kNm"]); M[f"U{n}Tb"] = k0(c["vies_tilt_kNm"])
    M[f"U{n}Rt"] = f(c["R2_tilt"]); M[f"U{n}Rh"] = f(c["R2_tilt_hora"]); M[f"U{n}Rd"] = f(c["R2_tilt_dia"]); M[f"U{n}Rs"] = f(c["R2_tilt_semana"])
    M[f"U{n}Es"] = f(c["rmse_rel_tilt_semana"], 0) + r"\%"; M[f"U{n}Ed"] = f(c["rmse_rel_tilt_dia"], 0) + r"\%"
    e = c["eq_mensal_desvios"]; M[f"U{n}Eq"] = f"{f(min(e),0)}\\% a {'+' if max(e) > 0 else ''}{f(max(e),0)}\\%"
M["UMlpRmse"] = f(C["mlph"]["rmse_v200"])
M["UMgRtSa"] = f(r2(R["S1"]["mlph"]["Mtilt"])); M["UMgRtSd"] = f(r2(R["S4"]["mlph"]["Mtilt"])); M["UMgRtSe"] = f(r2(R["S5h"]["mlph"]["Mtilt"]))
M["UMgRtSdFix"] = f(r2(R["S4"]["fix"]["Mtilt"])) if "Mtilt" in R["S4"].get("fix", {}) else "--"
M["UCtRtMlp"] = f(U["C3"]["mlph"]["R2_tilt"])
open("tex8/num9.tex", "w").write("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
rows = [("$\\alpha = 1/7$", "Fix"), ("$\\alpha$ por hora", "Hora"), ("Linha de base tabular", "Tab"), ("MLP com hora", "Mlp")]
def tab(cap, lab, size):
    s = [r"\begin{table}[H]\centering\caption{" + cap + r"}\label{" + lab + "}" + size + r"\setlength{\tabcolsep}{3.5pt}",
         r"\begin{tabular}{l rr rr rrrr c}\toprule",
         r" & \multicolumn{2}{c}{$R^2$ do vento} & \multicolumn{2}{c}{Inclinação, 10 min (kN$\cdot$m)} & \multicolumn{4}{c}{$R^2$ da inclinação, por média} & Equivalente\\",
         r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-9}",
         r"Método & 200~m & $\Delta v$ & RMSE & Viés & 10 min & 1 h & 1 dia & 7 dias & mensal (\%)\\\midrule"]
    for nm, n in rows:
        s.append(f"{nm} & \\U{n}Rv & \\U{n}Rdv & \\U{n}Tk & \\U{n}Tb & \\U{n}Rt & \\U{n}Rh & \\U{n}Rd & \\U{n}Rs & \\U{n}Eq\\\\".replace("\\U", "\\U"))
    s.append(r"\bottomrule\end{tabular}\fonte{Elaborada pelo autor (2026), a partir de dados do KNMI. Cabauw, 2025, cenário C4 (torre a 40 e 80~m), validação deixando um mês de fora. $\Delta v$: diferença entre o vento a 200 e a 80~m. Referência: momento de inclinação médio de \UtMed~kN$\cdot$m e desvio-padrão de \UtDp~kN$\cdot$m. Equivalente mensal: faixa dos desvios do momento de inclinação equivalente ($p = 10/3$) nos 12 meses. Análise acrescentada após a verificação.}\end{table}")
    return "\n".join(s) + "\n"
open("tex8/tab_util.tex", "w").write(tab("Precisão do vento e do momento de inclinação por escala de tempo, com medições", "tab:util", r"\footnotesize"))
open("art8/tab_a5.tex", "w").write(tab("Precisão do vento e do momento de inclinação por escala de tempo, com medições (Cabauw, C4)", "tab:util", r"\scriptsize"))
for k, v in M.items(): print(k, v)
