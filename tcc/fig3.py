import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 220,
                     "axes.edgecolor": "#888", "xtick.color": "#444", "ytick.color": "#444", "axes.labelcolor": "#222"})
B, O, Q, Y, INK = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#333"
R = json.load(open("v3/res_v3.json")); C = json.load(open("v3/res_ci_loads.json"))
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh"}; S = ["S1", "S2", "S3", "S4"]
br = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
def fy(ax): ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "−")))
labs = ["S1\n10 m", "S2\n10 + 40 m", "S3\n100 m", "S4\n40 + 100 m"]
# cenários (vento a 200 m)
V = R["vel"]; x = np.arange(4); w = .26
fig, ax = plt.subplots(figsize=(6.3, 3.0))
for off, vals, col, nm in [(-w, [V[s][BEST[s]]["v200"]["RMSE"] for s in S], O, "Melhor formulação analítica com hora"),
                           (0, [V[s]["mlp"]["v200"]["RMSE"] for s in S], Y, "MLP sem hora"), (w, [V[s]["mlph"]["v200"]["RMSE"] for s in S], B, "MLP com hora")]:
    ax.bar(x+off, vals, w*.92, color=col, label=nm)
    for xi, vi in zip(x+off, vals): ax.text(xi, vi+.03, br(vi), ha="center", va="bottom", fontsize=7.3, color=INK)
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8.5); ax.set_ylabel("RMSE a 200 m (m/s)"); fy(ax); ax.set_ylim(0, 2.3)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True); ax.legend(fontsize=7.8, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v3_cenarios.png"); plt.close(fig)
# amplitude 1P por hora
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.8), sharey=True)
for ax, s, ttl in [(axs[0], "S1", "S1: medição a 10 m"), (axs[1], "S4", "S4: medição a 40 e 100 m")]:
    h = R["hora_amp"][s]
    ax.plot(range(24), h["ref"], c=INK, lw=2.2, label="Referência")
    ax.plot(range(24), h["emp"], c=Y, lw=1.8, marker="s", ms=3.5, label="α empírico")
    ax.plot(range(24), h[BEST[s]], c=O, lw=1.8, marker="^", ms=3.5, label="Melhor analítica com hora")
    ax.plot(range(24), h["mlph"], c=B, lw=1.8, marker="o", ms=3.5, ls="--", label="MLP com hora")
    ax.set_title(ttl, fontsize=8.8, color=INK); ax.set_xticks(range(0, 24, 6)); ax.set_xlabel("Hora local"); fy(ax)
    ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
axs[0].set_ylabel("Amplitude 1P de $M_{flap}$ (kN·m)")
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, fontsize=7.6, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.5, 1.02))
fig.tight_layout(rect=(0, 0, 1, .9)); fig.savefig("fig/v3_amp_hora.png"); plt.close(fig)
# DEL por cenário com IC
fig, ax = plt.subplots(figsize=(6.3, 2.9))
for off, key, col, nm in [(-w/2, "best", O, "Melhor formulação analítica com hora"), (w/2, "mlph", B, "MLP com hora")]:
    vals = [R["del"][s][BEST[s] if key == "best" else "mlph"] for s in S]
    cis = [C[s]["del_ci"][BEST[s] if key == "best" else "mlph"] for s in S]
    err = np.array([[v-c[0] for v, c in zip(vals, cis)], [c[1]-v for v, c in zip(vals, cis)]])
    ax.bar(x+off, vals, w*.92, color=col, label=nm, yerr=err, error_kw=dict(ecolor="#555", lw=1, capsize=3))
    for xi, vi in zip(x+off, vals): ax.text(xi, -0.5 if vi >= 0 else 0.5, br(vi, 1).replace("-", "−"), ha="center", va="top" if vi >= 0 else "bottom", fontsize=7.3, color=INK)
ax.axhline(0, c="#888", lw=.8); ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8.5); ax.set_ylabel("Erro no DEL da pá (%)"); fy(ax); ax.set_ylim(-13, 11)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True); ax.legend(fontsize=7.8, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v3_del.png"); plt.close(fig)
