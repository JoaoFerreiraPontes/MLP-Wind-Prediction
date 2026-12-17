"""Gera tex/num.tex (macros numéricas) e tex/tab_*.tex a partir de resultados.json."""
import json
R = json.load(open("resultados.json"))
A, N, EMB = R["adrar"], R["rn"], R["embarcado"]

def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"
    return s.replace("-", "−").replace(".", ",")
LAM={"0.0001":"10^{-4}","0.001":"10^{-3}","0.01":"10^{-2}"}
def mil(x): return f"{int(x):,}".replace(",", ".")
def pct(x, n=1, sign=False): return f(x, n, sign) + "\\%"
def red(a, b): return 100 * (1 - b / a)  # redução de b em relação a a

M = {}
# ---------- Adrar ----------
am = A["metricas"]
M["AdrNbruto"] = mil(A["qc"]["bruto"]); M["AdrNqc"] = mil(A["qc"]["apos_tukey"]); M["AdrNtr"] = mil(A["n_treino"]); M["AdrNte"] = mil(A["n_teste"])
M["AdrAemp"] = f(A["alpha_emp"]); ah = A["alpha_hora"]
M["AdrAmin"] = f(min(ah)); M["AdrAmax"] = f(max(ah)); M["AdrAminh"] = str(ah.index(min(ah))); M["AdrAmaxh"] = str(ah.index(max(ah)))
M["AdrHP"] = f"MLP com camadas ocultas {A['hp_mlp']['hidden']} e $\\lambda = {LAM[A['hp_mlp']['alpha']]}$, GBM com taxa {f(A['hp_gbm']['lr'])} e {A['hp_gbm']['leaves']} folhas".replace("(", "(").replace(",)", ")")
for k, tag in [("LP α = 1/7", "LPfix"), ("LP α empírico", "LPemp"), ("LP α por hora", "LPhora")] + [(f"MLP F{i}", f"MLP{'ABCD'[i-1]}") for i in range(1, 5)] + [(f"GBM F{i}", f"GBM{'ABCD'[i-1]}") for i in range(1, 5)]:
    m = am[k]; M[f"Adr{tag}RMSE"] = f(m["RMSE"]); M[f"Adr{tag}MAE"] = f(m["MAE"]); M[f"Adr{tag}vies"] = f(m["vies"], 2, True)
    M[f"Adr{tag}noite"] = f(m["vies_noite"], 2, True); M[f"Adr{tag}dia"] = f(m["vies_dia"], 2, True); M[f"Adr{tag}vtres"] = pct(m["v3"], 1, True)
M["AdrRedC"] = pct(red(am["LP α empírico"]["RMSE"], am["MLP F3"]["RMSE"]), 0)
M["AdrRedHora"] = pct(red(am["LP α por hora"]["RMSE"], am["MLP F4"]["RMSE"]), 0)
M["AdrRedHoraLP"] = pct(red(am["LP α empírico"]["RMSE"], am["LP α por hora"]["RMSE"]), 0)
ci = A["ic95_reducao_rmse"]
for k, tag in [("MLP F3 vs LP α empírico", "CIa"), ("MLP F4 vs LP α por hora", "CIb"), ("MLP F4 vs GBM F4", "CIc")]:
    M[f"Adr{tag}"] = f"{pct(100*ci[k][0],0)} a {pct(100*ci[k][1],0)}"
sa = A["sementes"]
M["AdrSemC"] = f"{f(sa['F3 + T e P']['media'])} $\\pm$ {f(sa['F3 + T e P']['dp'],3)}"; M["AdrSemD"] = f"{f(sa['F4 + T, P e hora']['media'])} $\\pm$ {f(sa['F4 + T, P e hora']['dp'],3)}"

# ---------- RN ----------
M["RNNbruto"] = mil(N["qc"]["bruto"]); M["RNNqc"] = mil(N["qc"]["apos_tukey"]); M["RNinterp"] = f(N["interp180_dif_lin_log_media"], 3)
M["RNHP"] = f"MLP com camadas ocultas {N['hp_mlp']['hidden']} e $\\lambda = {LAM[N['hp_mlp']['alpha']]}$, GBM com taxa {f(N['hp_gbm']['lr'])} e {N['hp_gbm']['leaves']} folhas"
a180 = N["alpha_hora_180"]; M["RNAmin"] = f(min(a180)); M["RNAmax"] = f(max(a180)); M["RNAminh"] = str(a180.index(min(a180))); M["RNAmaxh"] = str(a180.index(max(a180)))
rp = N["reproducao_oral"]
for k, tag in [("LP α = 1/7", "LPfix"), ("LP α empírico", "LPemp"), ("LP α por hora", "LPhora"), ("LP α dinâmico", "LPdin"), ("MLP F3", "MLPC")]:
    M[f"RNrep{tag}"] = f(rp[k]["RMSE"], 3)
M["RNrepRedFix"] = pct(red(rp["LP α = 1/7"]["RMSE"], rp["MLP F3"]["RMSE"]), 0); M["RNrepRedDin"] = pct(red(rp["LP α dinâmico"]["RMSE"], rp["MLP F3"]["RMSE"]), 0)
L = N["lomo"]["v180"]
names = {"LP α = 1/7": "LPfix", "LP α empírico": "LPemp", "LP α por hora": "LPhora", "LP α dinâmico": "LPdin", "RF F3": "RFC"}
names.update({f"MLP F{i}": f"MLP{'ABCD'[i-1]}" for i in range(1, 5)}); names.update({f"GBM F{i}": f"GBM{'ABCD'[i-1]}" for i in range(1, 5)})
for k, tag in names.items():
    m = L[k]; M[f"RN{tag}RMSE"] = f(m["RMSE"]); M[f"RN{tag}MAE"] = f(m["MAE"]); M[f"RN{tag}vies"] = f(m["vies"], 2, True); M[f"RN{tag}Rdois"] = f(m["R2"], 3)
    M[f"RN{tag}noite"] = f(m["vies_noite"], 2, True); M[f"RN{tag}dia"] = f(m["vies_dia"], 2, True); M[f"RN{tag}vtres"] = pct(m["v3"], 1, True)
M["RNRedDinC"] = pct(red(L["LP α dinâmico"]["RMSE"], L["MLP F3"]["RMSE"]), 0); M["RNRedDinD"] = pct(red(L["LP α dinâmico"]["RMSE"], L["MLP F4"]["RMSE"]), 0)
M["RNRedHoraB"] = pct(red(L["LP α por hora"]["RMSE"], L["MLP F2"]["RMSE"]), 0); M["RNRedGBM"] = pct(red(L["GBM F3"]["RMSE"], L["MLP F3"]["RMSE"]), 0)
M["RNRedRF"] = pct(red(L["RF F3"]["RMSE"], L["MLP F3"]["RMSE"]), 0); M["RNRedFixB"] = pct(red(L["LP α = 1/7"]["RMSE"], L["MLP F2"]["RMSE"]), 0)
ci = N["ic95_reducao_rmse_180"]
for k, tag in [("MLP F3 vs LP α dinâmico", "CIa"), ("MLP F4 vs LP α dinâmico", "CIb"), ("MLP F3 vs GBM F3", "CIc"), ("MLP F3 vs RF F3", "CId"), ("MLP F2 vs LP α por hora", "CIe")]:
    M[f"RN{tag}"] = f"{pct(100*ci[k][0],0)} a {pct(100*ci[k][1],0)}"
cr = N["cronologica"]; M["RNcrDin"] = f(cr["LP α dinâmico"]["RMSE"]); M["RNcrC"] = f(cr["MLP F3"]["RMSE"]); M["RNcrD"] = f(cr["MLP F4"]["RMSE"])
M["RNcrHora"] = f(cr["LP α por hora"]["RMSE"]); M["RNcrRed"] = pct(red(cr["LP α dinâmico"]["RMSE"], cr["MLP F3"]["RMSE"]), 0)
M["RNsem"] = f"{f(N['sementes_cronologica_F3']['media'],3)} $\\pm$ {f(N['sementes_cronologica_F3']['dp'],3)}"
rm = N["rmse_mensal_180"]; dd = [red(a, b) for a, b in zip(rm["LP α dinâmico"], rm["MLP F3"])]
M["RNmesMin"] = pct(min(dd), 0); M["RNmesMax"] = pct(max(dd), 0); M["RNmesPos"] = str(sum(d > 0 for d in dd))
imp = N["importancia_permutacao"]; tot = sum(max(v, 0) for v in imp.values())
for k, tag in [("vento 10 m", "ImpV"), ("Δv (40−10 m)", "ImpDv"), ("hora (seno)", "ImpHs"), ("hora (cosseno)", "ImpHc")]: M[f"RN{tag}"] = f(imp[k], 2)
IM = N["impacto"]; ref = IM["_referencia"]
M["ImpN"] = mil(ref["n"]); M["ImpREWSvhub"] = pct(ref["REWS3_sobre_vcubo3_pct"], 1, True); M["ImpAmpMed"] = pct(ref["amp1P_media_pct"], 1)
M["ImpAmpPnoventa"] = pct(ref["amp1P_p95_pct"], 1); M["ImpAmpNoite"] = pct(ref["amp1P_noite_pct"], 1); M["ImpAmpDia"] = pct(ref["amp1P_dia_pct"], 1)
for k, tag in [("LP α = 1/7", "LPfix"), ("LP α empírico", "LPemp"), ("LP α por hora", "LPhora"), ("LP α dinâmico", "LPdin"), ("MLP F1", "MLPA"), ("MLP F2", "MLPB"), ("MLP F3", "MLPC"), ("MLP F4", "MLPD"), ("GBM F3", "GBMC")]:
    m = IM[k]; M[f"Imp{tag}DEL"] = pct(m["DEL_m10_erro_pct"], 1, True); M[f"Imp{tag}REWS"] = pct(m["REWS3_erro_pct"], 1, True); M[f"Imp{tag}amp"] = f(m["amp1P_RMSE_pp"], 1)
M["EmbMACs"] = mil(EMB["MACs"]); M["EmbParams"] = mil(EMB["parametros"]); M["EmbKB"] = f(EMB["memoria_kB_float32"], 1)
M["EmbErr"] = f"{EMB['erro_max_C_vs_python']:.1e}".replace(".", ",").replace("e-0", "\\times10^{-").replace("e-", "\\times10^{-") + "}"
M["EmbErr"] = "$" + M["EmbErr"].replace(",", "{,}") + "$"
c=N["lomo"]["v100"]; M["RNcemDin"]=f(c["LP α dinâmico"]["RMSE"]); M["RNcemC"]=f(c["MLP F3"]["RMSE"]); M["RNcemD"]=f(c["MLP F4"]["RMSE"]); M["RNcemRed"]=pct(red(c["LP α dinâmico"]["RMSE"],c["MLP F3"]["RMSE"]),0)
g={(x["hidden"],x["alpha"]):x["rmse_cv"] for x in N["grid_mlp"]}; M["RNgridSmall"]=f(g[("(64, 32)","0.01")],3); M["RNgridBest"]=f(min(g.values()),3)
M["RNgridDif"]=pct(100*(g[("(64, 32)","0.01")]/min(g.values())-1),1)
M["EmbTime"] = f(EMB["tempo_us_por_inferencia_x86"], 2); M["EmbN"] = mil(EMB["n_verificacao"]); M["EmbArq"] = "–".join(str(d) for d in EMB["arquitetura"])
with open("tex2/num.tex", "w") as fh:
    for k, v in M.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")

# ---------- tabelas ----------
def tab(fn, cap, lab, head, rows, colspec, note="Elaborada pelo autor (2026)."):
    s = f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}\\small\n\\begin{{tabularx}}{{\\textwidth}}{{{colspec}}}\\toprule\n" + " & ".join(head) + "\\\\\\midrule\n"
    for r in rows: s += ("\\midrule\n" if r == "-" else " & ".join(r) + "\\\\\n")
    s += f"\\bottomrule\\end{{tabularx}}\\fonte{{{note}}}\\end{{table}}\n"
    open(f"tex2/{fn}", "w").write(s)
lab = {"LP α = 1/7": "Lei de Potência, $\\alpha = 1/7$", "LP α empírico": "Lei de Potência, $\\alpha$ empírico", "LP α por hora": "Lei de Potência, $\\alpha$ por hora",
       "LP α dinâmico": "Lei de Potência, $\\alpha$ dinâmico", "RF F3": "Floresta aleatória (F3)"}
for i in range(1, 5): lab[f"MLP F{i}"] = f"MLP (F{i})"; lab[f"GBM F{i}"] = f"GBM (F{i})"
def row(k, m, best=None):
    b = (lambda x: f"\\textbf{{{x}}}") if k == best else (lambda x: x)
    return [lab[k], b(f(m["MAE"])), b(f(m["RMSE"])), f(m["vies"], 2, True), f(m["R2"], 3), f(m["v3"], 1, True), f(m["vies_noite"], 2, True), f(m["vies_dia"], 2, True)]
head = ["Método", "MAE", "RMSE", "Viés", "$R^2$", "Erro $v^3$ (\\%)", "Viés noite", "Viés dia"]
cs = "L rrrrrrr"
bestA = min([k for k in am], key=lambda k: am[k]["RMSE"])
rowsA = [row(k, am[k], bestA) for k in ["LP α = 1/7", "LP α empírico", "LP α por hora"]] + ["-"] + [row(f"MLP F{i}", am[f"MLP F{i}"], bestA) for i in range(1, 5)] + ["-"] + [row(f"GBM F{i}", am[f"GBM F{i}"], bestA) for i in range(1, 5)]
tab("tab_adrar.tex", "Desempenho na extrapolação de 10~m para 50~m em Adrar, período de teste 2021 e 2022 (erros em m/s)", "tab:adrar", head, rowsA, cs)
bestR = min([k for k in L], key=lambda k: L[k]["RMSE"])
rowsR = [row(k, L[k], bestR) for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico"]] + ["-"] + [row(f"MLP F{i}", L[f"MLP F{i}"], bestR) for i in range(1, 5)] + ["-"] + [row(f"GBM F{i}", L[f"GBM F{i}"], bestR) for i in range(1, 5)] + [row("RF F3", L["RF F3"], bestR)]
tab("tab_rn180.tex", "Desempenho a 180~m no Mato Grande, validação deixando um mês de fora, ano de 2022 (erros em m/s)", "tab:rn180", head, rowsR, cs)
# alturas
rows = []
for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico", "MLP F1", "MLP F2", "MLP F3", "MLP F4", "GBM F3"]:
    v40 = "--" if k in ("LP α dinâmico", "MLP F3", "MLP F4", "GBM F3") else f(N["lomo"]["v40"][k]["RMSE"])
    rows.append([lab[k], v40, f(N["lomo"]["v100"][k]["RMSE"]), f(N["lomo"]["v180"][k]["RMSE"])])
tab("tab_rnalt.tex", "RMSE (m/s) por altura no Mato Grande, validação deixando um mês de fora", "tab:rnalt", ["Método", "40 m", "100 m", "180 m"], rows, "L rrr",
    "Elaborada pelo autor (2026). Nos métodos que usam a velocidade a 40~m como entrada, essa altura é medida e não estimada.")
# reprodução
rows = [[lab[k], f(rp[k]["MAE"], 3), f(rp[k]["RMSE"], 3), f(rp[k]["vies"], 3, True)] for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico"]] + [["MLP (F3), como no estudo preliminar", f(rp["MLP F3"]["MAE"], 3), f(rp["MLP F3"]["RMSE"], 3), f(rp["MLP F3"]["vies"], 3, True)]]
tab("tab_rep.tex", "Reprodução do estudo preliminar a 180~m, com divisão aleatória 70/30 (erros em m/s)", "tab:rep", ["Método", "MAE", "RMSE", "Viés"], rows, "L rrr")
# IC
rows = [["Adrar", "MLP (F3) contra Lei de Potência, $\\alpha$ empírico", pct(red(am['LP α empírico']['RMSE'], am['MLP F3']['RMSE']), 1), M["AdrCIa"]],
        ["Adrar", "MLP (F4) contra Lei de Potência, $\\alpha$ por hora", pct(red(am['LP α por hora']['RMSE'], am['MLP F4']['RMSE']), 1), M["AdrCIb"]],
        ["Adrar", "MLP (F4) contra GBM (F4)", pct(red(am['GBM F4']['RMSE'], am['MLP F4']['RMSE']), 1), M["AdrCIc"]],
        ["RN, 180 m", "MLP (F2) contra Lei de Potência, $\\alpha$ por hora", pct(red(L['LP α por hora']['RMSE'], L['MLP F2']['RMSE']), 1), M["RNCIe"]],
        ["RN, 180 m", "MLP (F3) contra Lei de Potência, $\\alpha$ dinâmico", pct(red(L['LP α dinâmico']['RMSE'], L['MLP F3']['RMSE']), 1), M["RNCIa"]],
        ["RN, 180 m", "MLP (F4) contra Lei de Potência, $\\alpha$ dinâmico", pct(red(L['LP α dinâmico']['RMSE'], L['MLP F4']['RMSE']), 1), M["RNCIb"]],
        ["RN, 180 m", "MLP (F3) contra GBM (F3)", pct(red(L['GBM F3']['RMSE'], L['MLP F3']['RMSE']), 1), M["RNCIc"]],
        ["RN, 180 m", "MLP (F3) contra floresta aleatória (F3)", pct(red(L['RF F3']['RMSE'], L['MLP F3']['RMSE']), 1), M["RNCId"]]]
tab("tab_ic.tex", "Redução relativa de RMSE e intervalo de confiança de 95\\% por bootstrap em blocos", "tab:ic", ["Caso", "Comparação", "Redução", "IC 95\\%"], rows, "l L rr",
    "Elaborada pelo autor (2026). Valores negativos indicam que o primeiro método teve RMSE maior. Blocos semanais em Adrar e diários no RN.")
# impacto
rows = [[lab[k], f(IM[k]["REWS_RMSE"]), f(IM[k]["REWS3_erro_pct"], 1, True), f(IM[k]["amp1P_RMSE_pp"], 1), f(IM[k]["amp1P_vies_pp"], 1, True), f(IM[k]["DEL_m10_erro_pct"], 1, True)]
        for k in ["LP α = 1/7", "LP α empírico", "LP α por hora", "LP α dinâmico", "MLP F1", "MLP F2", "MLP F3", "MLP F4", "GBM F3"]]
tab("tab_imp.tex", "Propagação do erro de extrapolação para grandezas do rotor (RN, abaixo da velocidade nominal)", "tab:imp",
    ["Método", "RMSE REWS (m/s)", "Erro em REWS$^3$ (\\%)", "RMSE $a_{1P}$ (p.p.)", "Viés $a_{1P}$ (p.p.)", "Erro no DEL (\\%)"], rows, "L rrrrr",
    "Elaborada pelo autor (2026). p.p.: pontos percentuais da amplitude relativa $a_{1P}$; DEL calculado com $m = 10$.")
# grades
def grid(fn, cap, lab_, g):
    rows = [[x["hidden"], "$"+LAM[x["alpha"]]+"$", f(x["rmse_cv"], 3)] for x in g]
    tab(fn, cap, lab_, ["Camadas ocultas", "$\\lambda$", "RMSE médio (m/s)"], rows, "L rr")
grid("tab_gridA.tex", "Busca em grade da MLP em Adrar (validação de origem móvel, treino 2015 a 2020, conjunto F4)", "tab:gridA", A["grid_mlp"])
grid("tab_gridR.tex", "Busca em grade da MLP no Mato Grande (validação de origem móvel, janeiro a agosto, cenário S2 com hora)", "tab:gridR", N["grid_mlp"])
print(len(M), "macros; melhor Adrar:", bestA, "; melhor RN:", bestR)
