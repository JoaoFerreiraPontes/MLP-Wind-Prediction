import json
S = json.load(open("v3/res_scada.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def pct(x, n=0, sign=False): return f(x, n, sign) + "\\%"
def th(x): return f"{(0.0 if round(x) == 0 else x):,.0f}".replace(",", ".")
M = {}; dg = S["degenerescencia"]; a0, a4 = dg["0.0"], dg["0.4"]
M["XdegPot"] = pct(100*(a4["Pot"]/a0["Pot"]-1), 1, True); M["XdegThr"] = pct(100*(a4["Thr"]/a0["Thr"]-1), 1, True)
M["XdegAmp"] = th(a4["Mamp"]); M["XdegTilt"] = th(a4["Mtilt"])
C = S["cenarios"]; SL = {"S1": "Sa", "S4": "Sd"}; B = {"S1": "hora", "S4": "calh"}
for s, v in C.items():
    t = SL[s]; M[f"X{t}N"] = th(v["n"])
    for k in [B[s], "mlph", "emp"]:
        M[f"X{t}rews{k}"] = f(v["rmse_rews_true"][k], 3); M[f"X{t}vdz{k}"] = f(v["rmse_v200_true"][k])
    M[f"X{t}redtrue"] = pct(v["red_true_rews"], 1); M[f"X{t}corr"] = f(min(v["corr_erro_rews_v200"].values()), 2) + " a " + f(max(v["corr_erro_rews_v200"].values()), 2)
    M[f"X{t}razao"] = f(v["rmse_rews_true"]["mlph"]/v["rmse_v200_true"]["mlph"], 2)
    for sg, tag in [("0.0", "z"), ("0.02", "dois"), ("0.05", "cinco"), ("0.1", "dez")]:
        r = v["ruido"][sg]; M[f"X{t}{tag}red"] = pct(r["red_obs"], 1); M[f"X{t}{tag}ci"] = f"{pct(r['red_obs_ci'][0], 1)} a {pct(r['red_obs_ci'][1], 1)}"
        M[f"X{t}{tag}inv"] = f(r["rmse_inv"], 3); M[f"X{t}{tag}estmlph"] = f(r["estimado"]["mlph"], 3)
with open("tex4/num5.tex", "w") as fh:
    for k, x in M.items(): fh.write(f"\\newcommand{{\\{k}}}{{{x}}}\n")
def ss(*a): return "\\shortstack[r]{" + "\\\\".join(a) + "}"
# tabela degenerescência
rows = ""
for a, v in dg.items():
    rows += f"{f(float(a), 2)} & {f(v['rews'], 2)} & {th(v['Pot'])} & {th(v['Thr'])} & {th(v['Mflap'])} & {th(v['Mamp'])} & {th(v['Mtilt'])}\\\\\n"
open("tex4/tab_deg.tex", "w").write("\\begin{table}[H]\\centering\\caption{Cargas no rotor de referência para perfis de lei de potência com a mesma velocidade equivalente (REWS = 8~m/s) e cisalhamentos diferentes}\\label{tab:deg}\\footnotesize\\setlength{\\tabcolsep}{4pt}\\setstretch{1.05}\n"
    "\\begin{tabularx}{\\textwidth}{l RRRRRR}\\toprule\n$\\alpha$ & " + " & ".join([ss("REWS", "(m/s)"), ss("Potência", "(kW)"), ss("Empuxo", "(kN)"), ss("$M_{\\text{flap}}$", "médio", "(kN$\\cdot$m)"), ss("Amplitude", "1P", "(kN$\\cdot$m)"), ss("Momento de", "inclinação", "(kN$\\cdot$m)")]) + "\\\\\\midrule\n" + rows +
    "\\bottomrule\\end{tabularx}\\fonte{Elaborada pelo autor (2026), com o modelo BEM do IEA 3,4~MW.}\\end{table}\n")
# tabela SCADA sintético
LAB = {"hora": "LP, $\\alpha$ por hora", "calh": "LP, $\\alpha$ din. calibrado por hora", "mlph": "MLP com hora", "emp": "LP, $\\alpha$ empírico"}
rows = ""
for s, nm in [("S1", "S1 -- 10~m"), ("S4", "S4 -- 40 e 100~m")]:
    v = C[s]; rows += f"\\multicolumn{{7}}{{l}}{{\\textbf{{{nm}}}}}\\\\\n"
    for k in ["emp", B[s], "mlph"]:
        rows += "\\quad " + LAB[k] + " & " + f(v["rmse_rews_true"][k], 3) + " & " + " & ".join(f(v["ruido"][sg]["obs"][k], 3) for sg in ["0.0", "0.02", "0.05", "0.1"]) + f" & {f(v['rmse_v200_true'][k])}\\\\\n"
    rows += "\\quad Redução observada da MLP & " + pct(v["red_true_rews"], 1) + " & " + " & ".join(pct(v["ruido"][sg]["red_obs"], 1) for sg in ["0.0", "0.02", "0.05", "0.1"]) + " & \\\\\n"
open("tex4/tab_scada.tex", "w").write("\\begin{table}[H]\\centering\\caption{Validação indireta pela potência: RMSE (m/s) da REWS estimada em relação à verdadeira e em relação à REWS obtida pela inversão da potência, para diferentes níveis de ruído na potência}\\label{tab:scada}\\footnotesize\\setlength{\\tabcolsep}{3.5pt}\\setstretch{1.05}\n"
    "\\begin{tabularx}{\\textwidth}{L rrrrrr}\\toprule\nMétodo & " + " & ".join([ss("REWS", "verdadeira"), ss("Potência", "sem ruído"), ss("Ruído", "2\\%"), ss("Ruído", "5\\%"), ss("Ruído", "10\\%"), ss("Ref.: RMSE", "real a 200~m")]) + "\\\\\\midrule\n" + rows +
    "\\bottomrule\\end{tabularx}\\fonte{Elaborada pelo autor (2026). Registros abaixo da velocidade nominal (REWS de referência entre 3,5 e 9,3~m/s). A última linha de cada cenário é a redução de RMSE da MLP com hora em relação à melhor formulação analítica, medida contra cada referência.}\\end{table}\n")
print(M)
