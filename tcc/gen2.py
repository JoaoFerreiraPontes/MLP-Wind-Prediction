"""Macros e tabelas da v2 (tex2/num2.tex, tex2/tab_*.tex)."""
import json
a = json.load(open("v2/res_v2.json")); b = json.load(open("v2/res_v3.json")); c = json.load(open("v2/res_v4.json"))
d = json.load(open("v2/res_v5.json")); e = json.load(open("v2/res_adr_f2.json")); R = json.load(open("resultados.json"))
alf = json.load(open("v2/alfa_camadas_hora.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def pct(x, n=0, sign=False): return f(x, n, sign) + "\\%"
def red(x, y): return 100*(1-y/x)
def ci(v): return f"{pct(100*v[0])} a {pct(100*v[1])}"
SL = {"S1": "Sa", "S2": "Sb", "S3": "Sc", "S4": "Sd"}; HL = {"v160": "cs", "v200": "dz"}; KL = {"1": "um", "3": "tres", "6": "seis"}
M = {}; L = a["lomo"]; cal = b["calib_hora"]; S4 = b["S4"]
for s in ["S1", "S2", "S3", "S4"]:
    for tg in ["v160", "v200"]:
        for k, tag in [("LP α = 1/7", "fix"), ("LP α empírico", "emp"), ("LP α por hora", "hora"), ("LP α dinâmico", "din"),
                       ("LP α dinâmico calibrado", "cal"), ("MLP", "mlp"), ("MLP + hora", "mlph"), ("GBM + hora", "gbmh")]:
            if k in L[s][tg]: M[f"V{SL[s]}{HL[tg]}{tag}"] = f(L[s][tg][k]["RMSE"])
        if s in cal: M[f"V{SL[s]}{HL[tg]}calh"] = f(cal[s][tg]["RMSE"])
        M[f"V{SL[s]}{HL[tg]}rel"] = pct(L[s][tg]["MLP + hora"]["RMSE_rel"], 1)
M["VSaRed"] = pct(red(L["S1"]["v200"]["LP α por hora"]["RMSE"], L["S1"]["v200"]["MLP + hora"]["RMSE"]))
M["VSaCI"] = ci(a["ic"]["S1"]["v200"]["MLP+hora vs melhor"])
M["VSbRed"] = pct(red(d["v200"]["cal"], d["v200"]["mlp"])); M["VSbCI"] = ci(d["v200"]["ci"])
M["VSbRedc"] = pct(red(d["v160"]["cal"], d["v160"]["mlp"])); M["VSbCIc"] = ci(d["v160"]["ci"])
M["VScRed"] = pct(red(L["S3"]["v200"]["LP α por hora"]["RMSE"], L["S3"]["v200"]["MLP + hora"]["RMSE"])); M["VScCI"] = ci(a["ic"]["S3"]["v200"]["MLP+hora vs melhor"])
M["VScRedc"] = pct(red(L["S3"]["v160"]["LP α por hora"]["RMSE"], L["S3"]["v160"]["MLP + hora"]["RMSE"])); M["VScCIc"] = ci(a["ic"]["S3"]["v160"]["MLP+hora vs melhor"])
q = b["S4_ic"]
M["VSdRed"] = pct(red(cal["S4"]["v200"]["RMSE"], S4["MLP + hora"]["v200"]["RMSE"])); M["VSdCI"] = ci(q["MLP + hora vs LP α dinâmico calibrado por hora"]["v200"])
M["VSdRedc"] = pct(red(cal["S4"]["v160"]["RMSE"], S4["MLP + hora"]["v160"]["RMSE"])); M["VSdCIc"] = ci(q["MLP + hora vs LP α dinâmico calibrado por hora"]["v160"])
M["VSdRedHora"] = pct(red(S4["LP α por hora"]["v200"]["RMSE"], S4["MLP + hora"]["v200"]["RMSE"])); M["VSdCIHora"] = ci(q["MLP + hora vs LP α por hora"]["v200"])
M["VSdCIen"] = M["VSdCI"].replace(" a ", " to ")
M["VSdGBMCI"] = ci(q["MLP + hora vs GBM + hora"]["v200"])
M["VAltRed"] = pct(red(L["S1"]["v200"]["MLP + hora"]["RMSE"], L["S4"]["v200"]["MLP + hora"]["RMSE"]))
M["VAltRedAn"] = pct(red(L["S1"]["v200"]["LP α por hora"]["RMSE"], cal["S4"]["v200"]["RMSE"]))
M["VmedDuzentos"] = f(a["desc"]["v200"]["media"]); M["VmedCem"] = f(a["desc"]["v100"]["media"]); M["VmedDez"] = f(a["desc"]["v10"]["media"])
ac = a["alfa_camadas"]
for k, tag in [("v10-v40", "A"), ("v40-v100", "B"), ("v100-v200", "C"), ("v100-v160", "D"), ("v160-v200", "E")]:
    M[f"Valf{tag}dia"] = f(ac[k]["dia"]); M[f"Valf{tag}noite"] = f(ac[k]["noite"])
M["ValfCmax"] = f(max(alf["v100-v200"])); M["ValfCmaxh"] = str(alf["v100-v200"].index(max(alf["v100-v200"])))
M["ValfBmax"] = f(max(alf["v40-v100"])); M["ValfBmaxh"] = str(alf["v40-v100"].index(max(alf["v40-v100"])))
hb = b["S4_vies_hora_200"]["LP α empírico"]; M["VviesEmpMin"] = f(min(hb), 1, True); M["VviesEmpMax"] = f(max(hb), 1, True)
cp = a["campanha"]
for s in ["S2", "S4"]:
    for k in ["1", "3", "6"]:
        M[f"Vc{SL[s]}{KL[k]}hora"] = f(cp[s][k]["LP α por hora"]["media"]); M[f"Vc{SL[s]}{KL[k]}mlph"] = f(cp[s][k]["MLP + hora"]["media"])
        M[f"Vc{SL[s]}{KL[k]}calh"] = f(c[s][k]["media"]); M[f"Vc{SL[s]}{KL[k]}red"] = pct(red(c[s][k]["media"], cp[s][k]["MLP + hora"]["media"]))
        M[f"Vc{SL[s]}{KL[k]}vit"] = str(cp[s][k]["MLP + hora"]["vitorias_MLP"])
IM = b["S4_impacto"]; rf = IM["_referencia"]
M["VImpN"] = f"{rf['n']:,}".replace(",", "."); M["VImpAmp"] = pct(rf["amp1P_media_pct"], 1); M["VImpAmpN"] = pct(rf["amp1P_noite_pct"], 1); M["VImpAmpD"] = pct(rf["amp1P_dia_pct"], 1)
for k, tag in [("LP α = 1/7", "fix"), ("LP α empírico", "emp"), ("LP α por hora", "hora"), ("LP α dinâmico", "din"), ("LP α dinâmico calibrado por hora", "calh"), ("MLP", "mlp"), ("MLP + hora", "mlph"), ("GBM + hora", "gbmh")]:
    M[f"VImp{tag}DEL"] = pct(IM[k]["DEL_m10_erro_pct"], 1, True); M[f"VImp{tag}REWS"] = pct(IM[k]["REWS3_erro_pct"], 1, True); M[f"VImp{tag}amp"] = f(IM[k]["amp1P_RMSE_pp"], 1)
EM = b["emb"]; M["VEmbMACs"] = f"{EM['MACs']:,}".replace(",", "."); M["VEmbParams"] = f"{EM['params']:,}".replace(",", "."); M["VEmbKB"] = f(EM["kB"], 1)
M["VEmbErr"] = "$" + f"{EM['err_max']:.1e}".replace("e-0", "\\times10^{-").replace(".", "{,}") + "}$"; M["VEmbTime"] = f(EM["us_por_inferencia"], 1)
M["VAdrRedB"] = pct(red(e["rmse_lp"], e["rmse_mlp"])); M["VAdrCIB"] = ci(e["ci"]); M["VAdrMLPB"] = f(e["rmse_mlp"])
with open("tex2/num2.tex", "w") as fh:
    for k, v in M.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
# ---------------- tabelas ----------------
def tab(fn, cap, lab, head, rows, colspec, note):
    s = f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}\\footnotesize\\setlength{{\\tabcolsep}}{{4pt}}\\setstretch{{1.05}}\n\\begin{{tabularx}}{{\\textwidth}}{{{colspec}}}\\toprule\n" + " & ".join(head) + "\\\\\\midrule\n"
    for r in rows: s += (r if isinstance(r, str) else " & ".join(r) + "\\\\\n")
    s += f"\\bottomrule\\end{{tabularx}}\\fonte{{{note}}}\\end{{table}}\n"; open(f"tex2/{fn}", "w").write(s)
lab = {"LP α = 1/7": "LP, $\\alpha = 1/7$", "LP α empírico": "LP, $\\alpha$ empírico", "LP α por hora": "LP, $\\alpha$ por hora",
       "LP α dinâmico": "LP, $\\alpha$ dinâmico", "LP α dinâmico calibrado": "LP, $\\alpha$ dinâmico calibrado",
       "calh": "LP, $\\alpha$ dinâmico calibrado por hora", "MLP": "MLP", "MLP + hora": "MLP com hora", "GBM + hora": "GBM com hora"}
desc = {"S1": "S1 -- estação a 10~m", "S2": "S2 -- torre baixa, 10 e 40~m", "S3": "S3 -- um nível no cubo, 100~m", "S4": "S4 -- torre no cubo, 40 e 100~m"}
rows = []
for s in ["S1", "S2", "S3", "S4"]:
    rows.append(f"\\multicolumn{{6}}{{l}}{{\\textbf{{{desc[s]}}}}}\\\\\n")
    keys = [k for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico", "LP α dinâmico calibrado"] if k in L[s]["v200"]]
    if s in cal: keys.append("calh")
    keys += ["MLP", "MLP + hora", "GBM + hora"]
    vals = {k: (cal[s] if k == "calh" else {tg: L[s][tg][k] for tg in ["v160", "v200"]}) for k in keys}
    b160 = min(vals, key=lambda k: vals[k]["v160"]["RMSE"]); b200 = min(vals, key=lambda k: vals[k]["v200"]["RMSE"])
    for k in keys:
        v = vals[k]; m200 = v["v200"]; rel = 100*m200["RMSE"]/a["desc"]["v200"]["media"]
        r160 = f(v["v160"]["RMSE"]); r200 = f(m200["RMSE"])
        if k == b160: r160 = f"\\textbf{{{r160}}}"
        if k == b200: r200 = f"\\textbf{{{r200}}}"
        rows.append(["\\quad " + lab[k], r160, r200, f(rel, 1), f(m200["vies"], 2, True), f(m200["v3"], 1, True)])
tab("tab_cen.tex", "Desempenho por cenário de medição no Mato Grande, validação deixando um mês de fora (2022)", "tab:cen",
    ["Método", "\\shortstack[r]{RMSE\\\\160~m}", "\\shortstack[r]{RMSE\\\\200~m}", "\\shortstack[r]{RMSE 200~m\\\\(\\% da média)}", "\\shortstack[r]{Viés\\\\200~m}", "\\shortstack[r]{Erro $v^3$\\\\200~m (\\%)}"], rows, "L rrrrr",
    "Elaborada pelo autor (2026). LP: Lei de Potência. RMSE e viés em m/s. Em negrito, o menor RMSE de cada cenário e altura. As formulações empírica, por hora e calibradas foram ajustadas apenas com os meses de treino.")
# campanha
rows = []
for s, nm in [("S2", "S2 (10 e 40~m)"), ("S4", "S4 (40 e 100~m)")]:
    for k in ["1", "3", "6"]:
        rows.append([nm if k == "1" else "", k, f(cp[s][k]["LP α por hora"]["media"]), f(c[s][k]["media"]), f(cp[s][k]["MLP + hora"]["media"]),
                     pct(red(c[s][k]["media"], cp[s][k]["MLP + hora"]["media"])), f"{cp[s][k]['MLP + hora']['vitorias_MLP']}/12"])
    if s == "S2": rows.append("\\midrule\n")
tab("tab_camp.tex", "RMSE médio a 200~m (m/s) em função da duração da campanha no nível-alvo", "tab:camp",
    ["Cenário", "Meses", "\\shortstack[r]{LP, $\\alpha$\\\\por hora}", "\\shortstack[r]{LP, $\\alpha$ din.\\\\calibrado por hora}", "\\shortstack[r]{MLP\\\\com hora}", "Redução", "\\shortstack[r]{Vitórias\\\\da MLP}"], rows, "l c rrrrr",
    "Elaborada pelo autor (2026). Média sobre 12 inícios possíveis da campanha; teste com os demais meses. Redução da MLP com hora em relação ao $\\alpha$ dinâmico calibrado por hora. Vitórias: inícios em que a MLP com hora teve RMSE menor que a melhor entre as formulações $\\alpha = 1/7$, empírica, por hora, dinâmica e dinâmica calibrada.")
# impacto
rows = []
for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico", "LP α dinâmico calibrado por hora", "MLP", "MLP + hora", "GBM + hora"]:
    m = IM[k]; nm = lab["calh"] if k == "LP α dinâmico calibrado por hora" else lab[k]
    rows.append([nm, f(m["REWS_RMSE"]), f(m["REWS3_erro_pct"], 1, True), f(m["amp1P_RMSE_pp"], 1), f(m["amp1P_vies_pp"], 1, True), f(m["DEL_m10_erro_pct"], 1, True)])
tab("tab_imp2.tex", "Propagação do erro de extrapolação acima do cubo para grandezas do rotor (cenário S4, abaixo da velocidade nominal)", "tab:imp",
    ["Método", "\\shortstack[r]{RMSE\\\\REWS (m/s)}", "\\shortstack[r]{Erro em\\\\REWS$^3$ (\\%)}", "\\shortstack[r]{RMSE\\\\$a_{1P}$ (p.p.)}", "\\shortstack[r]{Viés\\\\$a_{1P}$ (p.p.)}", "\\shortstack[r]{Erro no\\\\DEL (\\%)}"], rows, "L rrrrr",
    "Elaborada pelo autor (2026). Perfis com 10, 40 e 100~m de referência e 160 e 200~m estimados. p.p.: pontos percentuais; DEL com $m = 10$.")
# IC
A = R["adrar"]["ic95_reducao_rmse"]; am = R["adrar"]["metricas"]
rows = [["Adrar, 50~m", "MLP com hora contra LP, $\\alpha$ por hora (mesma informação)", pct(red(e["rmse_lp"], e["rmse_mlp"]), 1), ci(e["ci"])],
        ["Adrar, 50~m", "MLP com hora, T e P contra GBM com as mesmas entradas", pct(red(am["GBM F4"]["RMSE"], am["MLP F4"]["RMSE"]), 1), ci(A["MLP F4 vs GBM F4"])],
        "\\midrule\n",
        ["S1, 200~m", "MLP com hora contra LP, $\\alpha$ por hora", pct(red(L["S1"]["v200"]["LP α por hora"]["RMSE"], L["S1"]["v200"]["MLP + hora"]["RMSE"]), 1), M["VSaCI"]],
        ["S2, 200~m", "MLP com hora contra LP, $\\alpha$ dinâmico calibrado por hora", pct(red(d["v200"]["cal"], d["v200"]["mlp"]), 1), M["VSbCI"]],
        ["S3, 200~m", "MLP com hora contra LP, $\\alpha$ por hora", pct(red(L["S3"]["v200"]["LP α por hora"]["RMSE"], L["S3"]["v200"]["MLP + hora"]["RMSE"]), 1), M["VScCI"]],
        ["S4, 200~m", "MLP com hora contra LP, $\\alpha$ dinâmico calibrado por hora", pct(red(cal["S4"]["v200"]["RMSE"], S4["MLP + hora"]["v200"]["RMSE"]), 1), M["VSdCI"]],
        ["S4, 200~m", "MLP com hora contra GBM com hora", pct(red(S4["GBM + hora"]["v200"]["RMSE"], S4["MLP + hora"]["v200"]["RMSE"]), 1), M["VSdGBMCI"]]]
tab("tab_ic2.tex", "Redução relativa de RMSE com a mesma informação de entrada e intervalo de confiança de 95\\% (bootstrap em blocos)", "tab:ic",
    ["Caso", "Comparação", "Redução", "IC 95\\%"], rows, "l L rr",
    "Elaborada pelo autor (2026). Valores negativos indicam RMSE maior do primeiro método. Blocos semanais em Adrar e diários no RN.")
print(len(M), "macros")
# ---------- ruído (exp6) ----------
n = json.load(open("v2/res_v6.json")); N3 = {}
for sg, tg in [("0.0", "z"), ("0.01", "um"), ("0.02", "dois")]:
    N3[f"Vr{tg}MLP"] = f(n[sg]["mlp"]); N3[f"Vr{tg}Cal"] = f(n[sg]["cal"]); N3[f"Vr{tg}Hora"] = f(n[sg]["hora"]); N3[f"Vr{tg}Red"] = pct(red(n[sg]["cal"], n[sg]["mlp"]))
N3["VruidoFrase"] = (f"O ruído degrada mais a MLP do que a calibração analítica: a vantagem da rede sobre o expoente dinâmico calibrado por hora cai de {N3['VrzRed']} sem ruído para {N3['VrumRed']} com 1\\% e {N3['VrdoisRed']} com 2\\%. "
    "A diferença de velocidade entre os dois níveis, principal indicador de estabilidade da rede nesse cenário, é sensível a erros de medição independentes em cada altura. "
    "Os ganhos obtidos com dados de modelo devem ser lidos, portanto, como um limite superior do que se espera com medições reais.")
with open("tex2/num3.tex", "w") as fh:
    for k, v in N3.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(N3)
