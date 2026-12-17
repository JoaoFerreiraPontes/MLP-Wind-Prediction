"""v9: perfis médios noturno e diurno (área varrida 45–175 m) e modelo do rotor com a equação completa."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "figure.dpi": 200})
D = pd.read_pickle("/home/claude/tcc/v3/D.pkl")
fig, ax = plt.subplots(figsize=(6.3, 3.4)); zz = [10, 40, 100, 160, 200]
for lab, msk, c in [("Noite (0 h a 5 h)", D.t.dt.hour <= 5, "#1f5fa8"), ("Dia (10 h a 15 h)", D.t.dt.hour.between(10, 15), "#e08a0b")]:
    ax.plot([D.loc[msk, f"v{z}"].mean() for z in zz], zz, "o-", color=c, label=lab, lw=1.6)
ax.axhspan(45, 175, color="#eef2f7", zorder=0); ax.text(5.2, 166, "área varrida pelo rotor (45 a 175 m)", fontsize=8, color="#555")
ax.set_xlabel("Velocidade média (m/s)"); ax.set_ylabel("Altura (m)"); ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
fig.tight_layout(); fig.savefig("fig/rn_perfis_dia_noite.png"); plt.close(fig)
