import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 220,
                     "axes.edgecolor": "#888", "xtick.color": "#444", "ytick.color": "#444", "axes.labelcolor": "#222"})
B, O, Q, Y, INK, G = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#333", "#9a9a9a"
br = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
def fy(ax): ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "−")))
# 1) concentração horária do dano (referência)
D = pd.read_pickle("v3/D_loads.pkl"); D = D[D.L_rews.between(3, 25)]
dt = D.L_rpm*np.abs(D.L_Mtilt)**(10/3); da = D.L_rpm*np.abs(2*D.L_Mamp)**10
st = (dt.groupby(D.hr).sum()/dt.sum()*100); sa = (da.groupby(D.hr).sum()/da.sum()*100); sn = D.groupby("hr").size()/len(D)*100
fig, ax = plt.subplots(figsize=(6.3, 2.9)); x = np.arange(24); w = .4
ax.bar(x-w/2, st.values, w*.95, color=B, label="Inclinação equivalente ($p$ = 10/3)")
ax.bar(x+w/2, sa.values, w*.95, color=O, label="DEL da amplitude 1P ($m$ = 10)")
ax.plot(x, sn.values, ls="none", marker="_", ms=11, mew=2.2, c=INK, label="Fração do tempo de operação")  # um traço por hora
ax.set_xticks(range(0, 24, 3)); ax.set_xlabel("Hora local"); ax.set_ylabel("Fração do total (%)"); fy(ax)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True); ax.legend(fontsize=7.6, frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(.5, 1.16), handlelength=1.2, columnspacing=1)
fig.tight_layout(); fig.savefig("fig/v5_dano_hora.png"); plt.close(fig)
json.dump({"tilt": st.tolist(), "amp": sa.tolist(), "tempo": sn.tolist()}, open("v5/dano_hora.json", "w"))
# 2) cenários S1–S5 (vento a 200 m)
R = json.load(open("v5/res_v5.json"))["vel"]; S = ["S1", "S2", "S3", "S4", "S5"]
BEST = {"S1": "hora", "S2": "calh", "S3": "hora", "S4": "calh", "S5": "potcal"}
labs = ["S1\n10 m", "S2\n10 + 40 m", "S3\n100 m", "S4\n40 + 100 m", "S5\nnacele +\npotência"]
x = np.arange(5); w = .26; fig, ax = plt.subplots(figsize=(6.3, 3.1))
for off, vals, col, nm in [(-w, [R[s][BEST[s]]["v200"]["RMSE"] for s in S], O, "Melhor formulação analítica com hora"),
                           (0, [R[s]["mlp"]["v200"]["RMSE"] if "mlp" in R[s] else np.nan for s in S], Y, "MLP sem hora"),
                           (w, [R[s]["mlph"]["v200"]["RMSE"] for s in S], B, "MLP com hora")]:
    ax.bar(x+off, vals, w*.92, color=col, label=nm)
    for xi, vi in zip(x+off, vals):
        if np.isfinite(vi): ax.text(xi, vi+.03, br(vi), ha="center", va="bottom", fontsize=7, color=INK)

ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=8); ax.set_ylabel("RMSE a 200 m (m/s)"); fy(ax); ax.set_ylim(0, 2.3)
ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True); ax.legend(fontsize=7.8, frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0))
fig.tight_layout(); fig.savefig("fig/v5_cenarios.png"); plt.close(fig)
print(st.round(1).tolist()); print(sn.round(1).tolist())
