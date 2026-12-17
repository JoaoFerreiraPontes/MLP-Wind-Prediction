"""Macros e tabelas da v3 (tex3/num4.tex e tex3/tab_*3.tex)."""
import json, numpy as np
R = json.load(open("v3/res_v3.json")); C = json.load(open("v3/res_ci_loads.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def pct(x, n=0, sign=False): return f(x, n, sign) + "\\%"
def ci(v, k=100): return f"{pct(k*v[0])} a {pct(k*v[1])}"
SL = {"S1": "Sa", "S2": "Sb", "S3": "Sc", "S4": "Sd"}; BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
M = {}
V = R["vel"]
for s in V:
    for k in V[s]:
        for t, m in V[s][k].items(): M[f"W{SL[s]}{ {'v40':'qr','v100':'cem','v160':'cs','v200':'dz'}[t] }{k}"] = f(m["RMSE"])
    M[f"W{SL[s]}rel"] = pct(V[s]["mlph"]["v200"]["RMSE_rel"], 1)
    M[f"W{SL[s]}Red"] = pct(R["ic"][s]["red"]); M[f"W{SL[s]}CI"] = ci(R["ic"][s]["mlph"]); M[f"W{SL[s]}GBMCI"] = ci(R["ic"][s]["mlph_gbmh"])
    cg = R["carga"][s]
    for k in cg:
        if k == "_ref": continue
        for q in ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]: M[f"W{SL[s]}{q}{k}"] = pct(cg[k][q]["rmse_pct"], 1)
        M[f"W{SL[s]}DEL{k}"] = pct(R["del"][s][k], 1, True)
    M[f"W{SL[s]}AmpRed"] = pct(C[s]["amp_red"]); M[f"W{SL[s]}AmpCI"] = ci(C[s]["amp_ci"])
    for k, v in C[s]["del_ci"].items(): M[f"W{SL[s]}DELci{k}"] = f"{pct(v[0], 1, True)} a {pct(v[1], 1, True)}"
M["WAltRed"] = pct(100*(1-V["S4"]["mlph"]["v200"]["RMSE"]/V["S1"]["mlph"]["v200"]["RMSE"]))
M["WAltRedAn"] = pct(100*(1-V["S4"]["calh"]["v200"]["RMSE"]/V["S1"]["hora"]["v200"]["RMSE"]))
rf = R["carga"]["S4"]["_ref"]
M["WrefMflap"] = f(rf["Mflap"]["media"], 0).replace(",0", ""); M["WrefAmp"] = f(rf["Mamp"]["media"], 0); M["WrefAmpN"] = f(rf["Mamp"]["noite"], 0); M["WrefAmpD"] = f(rf["Mamp"]["dia"], 0)
M["WrefThr"] = f(rf["Thr"]["media"], 0); M["WrefTilt"] = f(rf["Mtilt"]["media"], 0); M["WrefPot"] = f(rf["Pot"]["media"], 0); M["WrefN"] = f"{rf['Mamp']['n']:,}".replace(",", ".")
def th(x): return f"{x:,.0f}".replace(",", ".")
for k in ["Mflap", "Thr", "Mtilt", "Pot"]: M[f"Wref{k}"] = th(rf[k]["media"])
M["WrefAmp"] = th(rf["Mamp"]["media"]); M["WrefAmpN"] = th(rf["Mamp"]["noite"]); M["WrefAmpD"] = th(rf["Mamp"]["dia"])
SN = R["sensor"]
for s in ["S3", "S4"]:
    for q in ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]: M[f"W{SL[s]}dir{q}"] = pct(SN[s]["direto"][q]["rmse_pct"], 1)
    M[f"W{SL[s]}DELdir"] = pct(C[s]["del_direto"], 1, True)
E = R["emb"]; M["WEmbMACs"] = th(E["MACs"]); M["WEmbParams"] = th(E["params"]); M["WEmbKB"] = f(E["kB"], 1); M["WEmbTime"] = f(E["us"], 1)
M["WEmbErr"] = "$" + f"{E['err_rel_max']:.1e}".replace("e-0", "\\times10^{-").replace(".", "{,}") + "}$"
M["BemErrPot"] = "0,3\\%"; M["BemErrAmp"] = "0,6\\%"
with open("tex3/num4.tex", "w") as fh:
    for k, v in M.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
# ---------------- tabelas ----------------
def tab(fn, cap, lab, head, rows, colspec, note):
    s = f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}\\footnotesize\\setlength{{\\tabcolsep}}{{4pt}}\\setstretch{{1.05}}\n\\begin{{tabularx}}{{\\textwidth}}{{{colspec}}}\\toprule\n" + " & ".join(head) + "\\\\\\midrule\n"
    for r in rows: s += (r if isinstance(r, str) else " & ".join(r) + "\\\\\n")
    s += f"\\bottomrule\\end{{tabularx}}\\fonte{{{note}}}\\end{{table}}\n"; open(f"tex3/{fn}", "w").write(s)
def ss(*a): return "\\shortstack[r]{" + "\\\\".join(a) + "}"
LAB = {"fix": "LP, $\\alpha = 1/7$", "emp": "LP, $\\alpha$ empírico", "hora": "LP, $\\alpha$ por hora", "din": "LP, $\\alpha$ dinâmico",
       "calh": "LP, $\\alpha$ dinâmico calibrado por hora", "mlp": "MLP", "mlph": "MLP com hora", "gbmh": "GBM com hora"}
DESC = {"S1": "S1 -- 10~m", "S2": "S2 -- 10 e 40~m", "S3": "S3 -- 100~m", "S4": "S4 -- 40 e 100~m"}
med200 = None
rows = []
for s in V:
    rows.append(f"\\multicolumn{{6}}{{l}}{{\\textbf{{{DESC[s]}}}}}\\\\\n")
    ks = [k for k in ["fix", "emp", "hora", "din", "calh", "mlp", "mlph", "gbmh"] if k in V[s]]
    b160 = min(ks, key=lambda k: V[s][k]["v160"]["RMSE"]); b200 = min(ks, key=lambda k: V[s][k]["v200"]["RMSE"])
    for k in ks:
        m = V[s][k]["v200"]; r160 = f(V[s][k]["v160"]["RMSE"]); r200 = f(m["RMSE"])
        if k == b160: r160 = f"\\textbf{{{r160}}}"
        if k == b200: r200 = f"\\textbf{{{r200}}}"
        rows.append(["\\quad " + LAB[k], r160, r200, f(m["RMSE_rel"], 1), f(m["vies"], 2, True), f(m["v3"], 1, True)])
tab("tab_cen3.tex", "Erro de estimativa da velocidade por cenário de medição no Mato Grande, validação deixando um mês de fora (2022)", "tab:cen",
    ["Método", ss("RMSE", "160~m"), ss("RMSE", "200~m"), ss("RMSE 200~m", "(\\% da média)"), ss("Viés", "200~m"), ss("Erro $v^3$", "200~m (\\%)")], rows, "L rrrrr",
    "Elaborada pelo autor (2026). LP: Lei de Potência. RMSE e viés em m/s. Em negrito, o menor RMSE de cada cenário e altura. As formulações empírica, por hora e calibradas foram ajustadas apenas com os meses de treino.")
rows = []
for s in V:
    rows.append(f"\\multicolumn{{7}}{{l}}{{\\textbf{{{DESC[s]}}}}}\\\\\n")
    for k in ["fix", "emp", BEST[s], "mlp", "mlph"]:
        c = R["carga"][s][k]
        rows.append(["\\quad " + LAB[k]] + [f(c[q]["rmse_pct"], 1) for q in ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]] + [f(R["del"][s][k], 1, True)])
tab("tab_cargas.tex", "Erro nas cargas aerodinâmicas do rotor de referência calculadas pela BEM com os perfis estimados, por cenário de medição", "tab:cargas",
    ["Método", ss("$M_{\\text{flap}}$", "médio"), ss("Amplitude", "1P"), "Empuxo", ss("Momento de", "inclinação"), "Potência", ss("Erro no", "DEL (\\%)")], rows, "L rrrrrr",
    "Elaborada pelo autor (2026). Colunas 2 a 6: RMSE em porcentagem da média da referência. DEL da amplitude 1P com $m = 10$. Registros com REWS entre 3 e 25~m/s. Em cada cenário, a terceira linha é a melhor formulação analítica com hora.")
rows = []
for s, d in [("S4", "S4 -- 40 e 100~m e hora"), ("S3", "S3 -- 100~m e hora")]:
    rows.append(f"\\multicolumn{{7}}{{l}}{{\\textbf{{{d}}}}}\\\\\n")
    for k, nm in [(f"duas_etapas_{BEST[s]}", "Duas etapas: " + LAB[BEST[s]] + " e BEM"), ("duas_etapas_mlph", "Duas etapas: MLP e BEM"), ("direto", "MLP direta (sensor virtual)")]:
        c = SN[s][k]; dl = C[s]["del_direto"] if k == "direto" else R["del"][s][k.replace("duas_etapas_", "")]
        rows.append(["\\quad " + nm] + [f(c[q]["rmse_pct"], 1) for q in ["Mflap", "Mamp", "Thr", "Mtilt", "Pot"]] + [f(dl, 1, True)])
tab("tab_sensor.tex", "Sensor virtual de carga: estimativa direta pela MLP comparada à estimativa em duas etapas", "tab:sensor",
    ["Abordagem", ss("$M_{\\text{flap}}$", "médio"), ss("Amplitude", "1P"), "Empuxo", ss("Momento de", "inclinação"), "Potência", ss("Erro no", "DEL (\\%)")], rows, "L rrrrrr",
    "Elaborada pelo autor (2026). RMSE em porcentagem da média da referência; validação deixando um mês de fora.")
rows = [[DESC[s].replace(" -- ", ", "), LAB[BEST[s]], pct(R["ic"][s]["red"], 1), ci(R["ic"][s]["mlph"]), pct(C[s]["amp_red"], 1), ci(C[s]["amp_ci"])] for s in V]
rows.append("\\midrule\n")
rows.append(["S4, 40 e 100~m", "GBM com hora", pct(100*(1-V["S4"]["mlph"]["v200"]["RMSE"]/V["S4"]["gbmh"]["v200"]["RMSE"]), 1), ci(R["ic"]["S4"]["mlph_gbmh"]), "--", "--"])
tab("tab_ic3.tex", "Redução relativa de RMSE da MLP com hora em relação à referência indicada, com intervalo de confiança de 95\\% (bootstrap em blocos diários)", "tab:ic",
    ["Cenário", "Referência", ss("Redução,", "vento 200~m"), "IC 95\\%", ss("Redução,", "amplitude 1P"), "IC 95\\%"], rows, "l L rrrr",
    "Elaborada pelo autor (2026). Valores negativos indicam RMSE maior da MLP.")
print(len(M), "macros")
