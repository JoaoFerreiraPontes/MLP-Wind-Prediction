import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "/home/claude/tcc/pkg/codigo_verificacao"); import cabauw, pipeline as pl
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 220,
                     "axes.edgecolor": "#888", "xtick.color": "#444", "ytick.color": "#444"})
B, O, INK = "#2a78d6", "#eb6834", "#333"
D = cabauw.carrega("/home/claude/rev/cab"); D = D.drop(columns=[c for c in D.columns if c.startswith("v") and D[c].isna().all()])
D["t"] = D.t.dt.round("10min"); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of); D, _ = pl.qc(D, cols); D = pl.prepara(D); D = D[D.t.dt.year == 2025]
a1 = (np.log(D.v80/D.v40)/np.log(2)).groupby(D.hr).median(); a2 = (np.log(D.v200/D.v80)/np.log(2.5)).groupby(D.hr).median()
S = pd.read_csv("/home/claude/rev/son/SCR.csv", parse_dates=["t"]); S["t"] = S.t - pd.Timedelta(hours=3); S = S[(S.t >= "2007-06-01") & (S.t < "2008-06-01")].dropna(subset=["v25", "v50"])
S = S[(S.v25 > 0) & (S.v50 > 0)]; a3 = (np.log(S.v50/S.v25)/np.log(2)).groupby(S.t.dt.hour).median()
json.dump({"cab_40_80": a1.tolist(), "cab_80_200": a2.tolist(), "scr_25_50": a3.tolist()}, open("v6/alfa_hora_medido.json", "w"))
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.8), sharey=True); h = np.arange(24)
for a in ax:
    a.axvspan(-.5, 5.5, color="#f1f0ec", lw=0); a.axvspan(17.5, 23.5, color="#f1f0ec", lw=0); a.set_xlim(-.5, 23.5); a.set_xticks(range(0, 24, 3)); a.set_xlabel("Hora local")
    a.grid(axis="y", color="#e6e6e6", lw=.6); a.set_axisbelow(True)
ax[0].plot(h, a1.values, color=B, lw=2, marker="o", ms=3, label="40 a 80 m"); ax[0].plot(h, a2.values, color=O, lw=2, ls="--", marker="s", ms=3, label="80 a 200 m")
ax[0].set_title("(a) Cabauw, 2025 (hora solar)", fontsize=8.5, loc="left"); ax[0].legend(frameon=False, fontsize=7.5, loc="lower left")
ax[1].plot(h, a3.values, color=B, lw=2, marker="o", ms=3, label="25 a 50 m"); ax[1].set_title("(b) São João do Cariri, 2007–2008", fontsize=8.5, loc="left")
ax[1].legend(frameon=False, fontsize=7.5, loc="lower left"); ax[0].set_ylabel("Expoente α mediano"); ax[0].set_ylim(0, .45)
for a in ax: a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:.1f}".replace(".", ",")))
fig.tight_layout(); fig.savefig("fig/v6_alfa_medido.png"); print(a1.round(2).tolist(), a2.round(2).tolist(), a3.round(2).tolist())
