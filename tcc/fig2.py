import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, sys
sys.path.insert(0, "v2"); from common import load_rn
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 220,
                     "axes.edgecolor": "#888", "xtick.color": "#444", "ytick.color": "#444", "axes.labelcolor": "#222"})
B, O, Q, Y, INK = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#333"
a = json.load(open("v2/res_v2.json")); b = json.load(open("v2/res_v3.json")); c = json.load(open("v2/res_v4.json"))
br = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
def fy(ax): ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "−")))
# ---------- Fig. cenários: RMSE a 200 m ----------
L = a["lomo"]; cal = b["calib_hora"]
best = {"S1": ("LP α por hora", L["S1"]["v200"]["LP α por hora"]["RMSE"]), "S2": ("calib", cal["S2"]["v200"]["RMSE"]),
        "S3": ("LP α por hora", L["S3"]["v200"]["LP α por hora"]["RMSE"]), "S4": ("calib", cal["S4"]["v200"]["RMSE"])}
labs = ["S1\n10 m", "S2\n10 + 40 m", "S3\n100 m", "S4\n40 + 100 m"]
v_an = [best[s][1] for s in ["S1", "S2", "S3", "S4"]]
v_m = [L[s]["v200"]["MLP"]["RMSE"] for s in ["S1", "S2", "S3", "S4"]]
v_mh = [L[s]["v200"]["MLP + hora"]["RMSE"] for s in ["S1", "S2", "S3", "S4"]]
fig, ax = plt.subplots(figsize=(6.3, 3.0)); x = np.arange(4); w = .26
for off, v, col, nm, h in [(-w, v_an, O, "Melhor formulação analítica com hora", None), (0, v_m, Y, "MLP sem hora", None), (w, v_mh, B, "MLP com hora", None)]:
    bars = ax.bar(x+off, v, w*.92, color=col, label=nm)
    for xi, vi in zip(x+off, v): ax.text(xi, vi+.03, br(vi), ha="center", va="bottom", fontsize=7.3, color=INK)
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8.5); ax.set_ylabel("RMSE a 200 m (m/s)"); fy(ax)
ax.set_ylim(0, 2.3); ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
ax.legend(fontsize=7.8, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v2_cenarios.png"); plt.close(fig)
# ---------- Fig. campanha ----------
cp = a["campanha"]; ks = [1, 3, 6]
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.8), sharey=False)
for ax, s, ttl in [(axs[0], "S2", "S2: medição a 10 e 40 m"), (axs[1], "S4", "S4: medição a 40 e 100 m")]:
    for nm, col, mk, lab in [("LP α por hora", O, "s", "α por hora"), ("calib", Q, "^", "α dinâmico calibrado por hora"), ("MLP + hora", B, "o", "MLP com hora")]:
        v = [c[s][str(k)]["media"] for k in ks] if nm == "calib" else [cp[s][str(k)][nm]["media"] for k in ks]
        ax.plot(ks, v, color=col, marker=mk, ms=6, lw=2, label=lab)
    ax.set_title(ttl, fontsize=8.8, color=INK); ax.set_xticks(ks); ax.set_xlabel("Meses com medição no nível-alvo"); fy(ax)
    ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
axs[0].set_ylabel("RMSE a 200 m (m/s)")
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, fontsize=7.8, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.02))
fig.tight_layout(rect=(0, 0, 1, .9)); fig.savefig("fig/v2_campanha.png"); plt.close(fig)
# ---------- Fig. alfa por camada e hora ----------
D = load_rn()
def ah(z1, z2, h1, h2): return D.groupby("hr").apply(lambda g: np.log(g[z2].mean()/g[z1].mean())/np.log(h2/h1)).values
fig, ax = plt.subplots(figsize=(6.3, 2.8))
for (z1, z2, h1, h2), col, mk, lab in [(("v10", "v40", 10, 40), Y, "s", "10–40 m"), (("v40", "v100", 40, 100), O, "^", "40–100 m"), (("v100", "v200", 100, 200), B, "o", "100–200 m")]:
    ax.plot(range(24), ah(z1, z2, h1, h2), color=col, marker=mk, ms=4, lw=1.8, label=lab)
ax.axhline(1/7, ls=":", c="#777", lw=1); ax.text(23.4, 1/7+.012, "1/7", ha="right", fontsize=7.5, color="#555")
ax.set_xlabel("Hora local"); ax.set_ylabel("Expoente α da camada"); ax.set_xticks(range(0, 24, 3)); fy(ax)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
ax.legend(fontsize=7.8, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v2_alfa_camadas.png"); plt.close(fig)
# ---------- Fig. viés por hora S4 a 200 m ----------
hb = b["S4_vies_hora_200"]
fig, ax = plt.subplots(figsize=(6.3, 2.7))
for nm, col, mk, lab in [("LP α empírico", Y, "s", "α empírico constante"), ("LP α por hora", O, "D", "α por hora"),
                         ("LP α dinâmico calibrado por hora", Q, "^", "α dinâmico calibrado por hora"), ("MLP + hora", B, "o", "MLP com hora")]:
    ax.plot(range(24), hb[nm], color=col, marker=mk, ms=4, lw=1.8, label=lab)
ax.axhline(0, c="#999", lw=.7); ax.set_xlabel("Hora local"); ax.set_ylabel("Viés médio a 200 m (m/s)"); ax.set_xticks(range(0, 24, 3)); fy(ax)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
ax.legend(fontsize=7.6, frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v2_vies_s4.png"); plt.close(fig)
alf = {f"{z1}-{z2}": [round(x, 3) for x in ah(z1, z2, h1, h2)] for z1, z2, h1, h2 in [("v10","v40",10,40),("v40","v100",40,100),("v100","v200",100,200)]}
json.dump(alf, open("v2/alfa_camadas_hora.json", "w")); print({k: (min(v), max(v)) for k, v in alf.items()})
