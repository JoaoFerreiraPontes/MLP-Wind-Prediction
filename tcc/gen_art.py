"""Tabelas compactas do artigo (art/tab_a*.tex), a partir dos mesmos resultados da monografia v7."""
import json, os
R5 = json.load(open("v5/res_v5.json")); B5 = json.load(open("v5/res_v5b.json")); RN = json.load(open("v6/res_rn6.json"))
CB = {}
for p in ["v6/res_cab6_A3.json", "v6/res_cab6_A4.json", "v6/res_cab6_B.json"]: CB.update(json.load(open(p)))
RV = json.load(open("/home/claude/rev/res_rev.json"))
def f(x, n=2, sign=False):
    if round(x, n) == 0: x = 0.0
    s = f"{x:+.{n}f}" if sign and x != 0 else f"{x:.{n}f}"; return s.replace("-", "−").replace(".", ",")
def ic(v): return f"{f(v[0],1)} ({f(v[1],1)} a {f(v[2],1)})"
def tab(nome, cap, lab, spec, head, linhas, fonte, size="\\footnotesize", sep="3pt"):
    with open(f"art/{nome}", "w") as fh:
        fh.write(f"\\begin{{table}}[H]\\centering\\caption{{{cap}}}\\label{{{lab}}}{size}\\setlength{{\\tabcolsep}}{{{sep}}}\\setstretch{{1.0}}\n")
        fh.write(f"\\begin{{tabularx}}{{\\textwidth}}{{{spec}}}\\toprule\n{head}\\\\\\midrule\n" + "\n".join(linhas) + "\n\\bottomrule\\end{tabularx}\\fonte{" + fonte + "}\\end{table}\n")
# Tabela 1: cenários
L = [r"S1 & Mato Grande & vento a 10~m & 40, 100, 160 e 200~m\\", r"S2 & Mato Grande & vento a 10 e 40~m & 100, 160 e 200~m\\",
     r"S3 & Mato Grande & vento a 100~m & 40, 160 e 200~m\\", r"S4 & Mato Grande & vento a 40 e 100~m & 160 e 200~m\\",
     r"S5 & Mato Grande & vento de nacele (110~m) e potência, com ruído & 40, 100, 160 e 200~m\\", r"\midrule",
     r"C3 & Cabauw & vento a 80~m & 140 e 200~m\\", r"C4 & Cabauw & vento a 40 e 80~m & 140 e 200~m\\",
     r"C5 & Cabauw & vento de nacele (110~m) e potência, com ruído & 40, 80, 140 e 200~m\\", r"N2 & SONDA & vento a 25~m & 50~m\\"]
tab("tab_a1.tex", "Cenários de informação: entradas e níveis estimados", "tab:cen", "l l L l", r"Cenário & Base & Entradas (mais a hora do dia) & Níveis estimados", L,
    "Elaborada pelo autor (2026). Em S5 e C5, a potência é calculada por um modelo BEM com o perfil de referência, com ruído de 3\\%, e o vento de nacele tem ruído de 2\\%.")
# Tabela 2: estimativa do vento a 200 m, Mato Grande
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}; GB = R5["vel"]
L = []
for s in ["S1", "S2", "S3", "S4"]:
    r = RN[s]; b = BEST[s]
    L.append(f"{s} & {f(r[b]['rmse200'])} & {f(r['tab']['rmse200'])} & {f(GB[s]['gbmh']['v200']['RMSE'])} & {f(r['mlph']['rmse200'])} & {ic(r[b]['red_v200'])} & {ic(r['tab']['red_v200'])} & {ic(r['tab']['red_tilt'])}\\\\")
e = RN["S5h"]
L.append(f"S5 & {f(e['hora']['rmse200'])} & {f(e['tab']['rmse200'])} & -- & {f(e['mlph']['rmse200'])} & {ic(e['hora']['red_v200'])} & {ic(e['tab']['red_v200'])} & {ic(e['tab']['red_tilt'])}\\\\")
tab("tab_a2.tex", "Mato Grande: RMSE a 200~m (m/s) e redução da MLP com hora (\\%, IC 95\\%) em relação à melhor formulação analítica e à linha de base tabular", "tab:mg",
    "l rrrr rrr", r"Cenário & \shortstack[r]{Melhor\\analítica} & \shortstack[r]{Linha de\\base} & GBM & MLP & \shortstack[r]{Redução: vento,\\contra a analítica} & \shortstack[r]{Redução: vento,\\contra a linha de base} & \shortstack[r]{Redução: inclinação,\\contra a linha de base}", L,
    "Elaborada pelo autor (2026). Melhor analítica: $\\alpha$ por hora em S1, S3 e S5 e $\\alpha$ dinâmico calibrado por hora em S2 e S4. Validação deixando um mês de fora; intervalos por \\textit{bootstrap} em blocos diários. S5: anemômetro no cubo; o GBM não foi avaliado nesse cenário.", size="\\scriptsize", sep="2.2pt")
# Tabela 3: cargas
L = []
for s in ["S1", "S2", "S3", "S4"]:
    c = R5["carga"][s]; b = BEST[s]; t = RN[s]["tab"]
    L.append(f"{s} & {f(c['fix']['eq_tilt'],1,True)} & {f(c[b]['Mtilt'],1)} & {f(c[b]['eq_tilt'],1,True)} & {f(t['Mtilt'],1)} & {f(t['eq_tilt'][0],1,True)} & {f(c['mlph']['Mtilt'],1)} & {f(c['mlph']['eq_tilt'],1,True)}\\\\")
L.append(f"S5 & -- & {f(e['hora']['Mtilt'],1)} & {f(e['hora']['eq_tilt'][0],1,True)} & {f(e['tab']['Mtilt'],1)} & {f(e['tab']['eq_tilt'][0],1,True)} & {f(e['mlph']['Mtilt'],1)} & {f(e['mlph']['eq_tilt'][0],1,True)}\\\\")
n = B5["S4_ruido2"]
L.append(f"S4, ruído 2\\% & -- & {f(n['calh']['Mtilt'],1)} & {f(n['calh']['eq_tilt'],1,True)} & -- & -- & {f(n['mlph']['Mtilt'],1)} & {f(n['mlph']['eq_tilt'],1,True)}\\\\")
tab("tab_a3.tex", "Mato Grande: erro no momento de inclinação do rotor (RMSE, \\% da média) e desvio do momento de inclinação equivalente do mancal (\\%, $p = 10/3$)", "tab:cargas",
    "l r rr rr rr", r" & \shortstack[r]{$\alpha = 1/7$\\Equiv.} & \shortstack[r]{Analítica\\RMSE} & \shortstack[r]{Analítica\\Equiv.} & \shortstack[r]{Linha de base\\RMSE} & \shortstack[r]{Linha de base\\Equiv.} & \shortstack[r]{MLP\\RMSE} & \shortstack[r]{MLP\\Equiv.}", L,
    "Elaborada pelo autor (2026). Cargas aerodinâmicas quase-estacionárias (BEM) do IEA 3,4~MW, registros com REWS de 3 a 25~m/s.", size="\\footnotesize", sep="4pt")
# Tabela 4: verificação
def lin(nome, ref, best, kref, kbest, cen):
    v = CB[cen]
    return (f"{nome} & {f(v[kref]['rmse200'] if kref in v else RV['C5_pacote']['potcal']['rmse200'])} & {f(v[kbest]['rmse200'])} & {f(v['tab']['rmse200'])} & {f(v['mlph']['rmse200'])} & "
            f"{ic(v[kref]['red_v200']) if kref in v else ic(RV['C5_pacote']['potcal']['red'])} & {ic(v['tab']['red_v200'])} & {f(v['mlph']['Mtilt'],1)} & {f(v['mlph']['eq_tilt'][0],1,True)}\\\\")
L = [lin("C3", "hora", "hora", "hora", "hora", "C3"), lin("C4", "calh", "calhlim", "calh", "calh_lim", "C4"), lin("C5", "potcal", "hora", "potcal", "hora", "C5")]
N = CB["N2"]
L.append(f"N2 & {f(N['hora']['rmse50'],3)} & {f(N['hora']['rmse50'],3)} & {f(N['tab']['rmse50'],3)} & {f(N['mlph']['rmse50'],3)} & {ic(N['hora']['red'])} & {ic(N['tab']['red'])} & -- & --\\\\")
tab("tab_a4.tex", "Verificação com medições: RMSE no nível-alvo (m/s), redução da MLP com hora (\\%, IC 95\\%) e erro de carga da MLP", "tab:verif",
    "l rrrr rr rr", r"Cenário & \shortstack[r]{Ref. do\\protocolo} & \shortstack[r]{Melhor\\analítica} & \shortstack[r]{Linha de\\base} & MLP & \shortstack[r]{Redução contra\\o protocolo} & \shortstack[r]{Redução contra\\a linha de base} & \shortstack[r]{Inclinação\\RMSE (\%)} & \shortstack[r]{Inclinação\\equiv. (\%)}", L,
    "Elaborada pelo autor (2026), a partir de dados do KNMI e do INPE. Nível-alvo: 200~m em Cabauw e 50~m na SONDA. Referência do protocolo: $\\alpha$ por hora (C3 e N2), $\\alpha$ dinâmico calibrado por hora (C4) e $\\alpha$ da potência calibrado por hora (C5). Melhor analítica: em C4, $\\alpha$ dinâmico calibrado com expoente limitado; em C5, $\\alpha$ por hora.", size="\\scriptsize", sep="2.2pt")
print("ok")
