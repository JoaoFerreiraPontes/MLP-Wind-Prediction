"""Versão final, Figura 4: perfil vertical médio do vento no cenário S4, à noite (18 a 5 h) e de dia (6 a 17 h).
Referência Sup3rWind e estimativas fora da amostra a 160 e 200 m (alfa = 1/7 a partir de 100 m, expoente calibrado
por hora e MLP com hora), de v3/pred_v3.npy. Abaixo de 100 m, as curvas estimadas usam os níveis medidos."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = pd.read_pickle("/home/claude/tcc/v3/D.pkl"); Q = np.load("/home/claude/tcc/v3/pred_v3.npy", allow_pickle=True).item()["S4"]
o = np.argsort(Q["idx"]); fix, mlp, calh = Q["fix"][o], Q["mlph"][o], Q["calh"][o]
noite = ((D.hr >= 18) | (D.hr <= 5)).values; z = np.array([10, 40, 100, 160, 200])
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400})
fig, axs = plt.subplots(1, 2, figsize=(4.4, 2.7), sharey=True)
for ax, (m, tit) in zip(axs, [(noite, "Noite (18 a 5 h)"), (~noite, "Dia (6 a 17 h)")]):
    ref = D.loc[m, ["v10", "v40", "v100", "v160", "v200"]].mean().values
    ax.axhspan(45, 175, color="0.93", zorder=0, lw=0)
    ax.plot(ref, z, "-o", color="black", ms=3.5, lw=1.4, label="Referência", zorder=4)
    ax.plot(np.r_[ref[2], fix[m].mean(0)], z[2:], "--s", color="#9a9a9a", ms=3, lw=1.2, label="α = 1/7", zorder=3)
    ax.plot(np.r_[ref[2], calh[m].mean(0)], z[2:], ":^", color="#4f7fb8", ms=3, lw=1.2, label="α calibrado por hora", zorder=3)
    ax.plot(np.r_[ref[2], mlp[m].mean(0)], z[2:], "-D", color="#d1495b", ms=2.8, lw=1.2, label="MLP com hora", zorder=5)
    ax.set_title(tit, loc="left"); ax.set_xlabel("Vento médio (m/s)"); ax.set_yticks(z); ax.margins(x=0.06, y=0.04)
axs[0].set_ylabel("Altura (m)"); axs[1].text(0.97, 0.47, "rotor", transform=axs[1].transAxes, fontsize=7, color="0.45", ha="right")
axs[0].legend(loc="upper left", handlelength=2.2, borderaxespad=0.2); fig.tight_layout(w_pad=0.6)
fig.savefig("/home/claude/tcc/artf/fig/perfis_s4.png", bbox_inches="tight")
