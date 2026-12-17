import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 220,
                     "axes.edgecolor": "#888", "xtick.color": "#444", "ytick.color": "#444"})
B, O, Q, Y, INK = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#333"
br = lambda x: f"{x:.2f}".replace(".", ",")
V = json.load(open("v5/res_v5.json"))["vel"]; RN = json.load(open("v6/res_rn6.json"))
S = ["S1", "S2", "S3", "S4"]; BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}
an = [RN[s][BEST[s]]["rmse200"] for s in S] + [RN["S5h"]["hora"]["rmse200"]]
tb = [RN[s]["tab"]["rmse200"] for s in S] + [RN["S5h"]["tab"]["rmse200"]]
ms = [V[s]["mlp"]["v200"]["RMSE"] for s in S] + [np.nan]
mh = [RN[s]["mlph"]["rmse200"] for s in S] + [RN["S5h"]["mlph"]["rmse200"]]
labs = ["S1\n10 m", "S2\n10 + 40 m", "S3\n100 m", "S4\n40 + 100 m", "S5\nnacele (cubo)\n+ potência"]
x = np.arange(5); w = .2; fig, ax = plt.subplots(figsize=(6.4, 3.2))
for off, vals, col, nm in [(-1.5*w, an, O, "Melhor analítica com hora"), (-.5*w, tb, Q, "Linha de base tabular"), (.5*w, ms, Y, "MLP sem hora"), (1.5*w, mh, B, "MLP com hora")]:
    ax.bar(x+off, vals, w*.92, color=col, label=nm)
    for xi, vi in zip(x+off, vals):
        if np.isfinite(vi): ax.text(xi, vi+.03, br(vi), ha="center", va="bottom", fontsize=6, color=INK, rotation=90)
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8); ax.set_ylabel("RMSE a 200 m (m/s)"); ax.set_ylim(0, 2.4)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True); ax.legend(fontsize=7.5, frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(.5, 1.0), handlelength=1.2, columnspacing=.9)
fig.tight_layout(); fig.savefig("fig/v6_cenarios.png")
