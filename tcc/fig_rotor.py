import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "v3"); import bem
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "figure.dpi": 220})
B, O, INK, G = "#2a78d6", "#eb6834", "#333", "#888"
H, R = 110.0, 64.9
fig, ax = plt.subplots(figsize=(6.3, 3.5))
th = np.linspace(0, 2*np.pi, 200); ax.plot(R*np.cos(th), H + R*np.sin(th), c="#aaa", lw=1, ls="--")
for ang in [90, 210, 330]:
    a = np.deg2rad(ang); ax.plot([0, R*np.cos(a)], [H, H + R*np.sin(a)], c=INK, lw=3, solid_capstyle="round")
ax.plot([0, 0], [0, H], c="#666", lw=4); ax.plot(0, H, "o", c=INK, ms=6)
for z in [10, 40, 100, 160, 200]:
    ax.plot([-150, 95], [z, z], c="#ddd", lw=.8, zorder=0); ax.text(97, z, f"{z} m", va="center", fontsize=8, color="#555")
zp = np.linspace(10, 200, 80); v = 6.0*(zp/110)**0.25; x0 = -150
ax.plot(x0 + v*9, zp, c=B, lw=2)
for z in [10, 40, 100, 160, 200]:
    vz = 6.0*(z/110)**0.25; ax.annotate("", xy=(x0 + vz*9, z), xytext=(x0, z), arrowprops=dict(arrowstyle="->", color=B, lw=1))
ax.text(x0, 212, "perfil v(z)", color=INK, fontsize=8)
ax.text(6, H + 5, "cubo, 110 m", fontsize=8, color=INK); ax.text(-30, 179, "175 m", fontsize=8, color=INK); ax.text(-30, 36, "45 m", fontsize=8, color=INK)
ax.annotate("", xy=(R*np.cos(np.deg2rad(30)), H + R*np.sin(np.deg2rad(30))), xytext=(0, H), arrowprops=dict(arrowstyle="-", color=O, lw=1.2, ls=":"))
ax.text(8, 16, "seção em r, posição ψ:\nz = H + r·cos ψ", fontsize=8, color=INK)
ax.set_xlim(-155, 118); ax.set_ylim(0, 222); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("fig/modelo_carga.png"); plt.close(fig)
# curvas do modelo BEM
U = np.arange(3, 25.01, .5); P, T, Om, Pi = [], [], [], []
for u in U:
    om, pi = bem.oper(u); e = bem.rotor.evaluate([u], [om], [pi])[0]; P.append(e["P"][0]/1e6); T.append(e["T"][0]/1e3); Om.append(om); Pi.append(pi)
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
axs[0].plot(U, P, c=B, lw=2); axs[0].set_ylabel("Potência aerodinâmica (MW)"); axs[0].set_xlabel("Velocidade do vento (m/s)")
axs[1].plot(U, T, c=O, lw=2); axs[1].set_ylabel("Empuxo (kN)"); axs[1].set_xlabel("Velocidade do vento (m/s)")
for a in axs:
    a.axvline(9.8, c="#999", ls=":", lw=1); a.grid(axis="y", color="#e6e6e6", lw=.6); a.set_axisbelow(True)
    a.spines[["top", "right"]].set_visible(False)
    a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
axs[0].text(10.1, 0.3, "nominal\n9,8 m/s", fontsize=7.5, color="#555")
fig.tight_layout(); fig.savefig("fig/v3_bem_curvas.png"); plt.close(fig)
print("Pmax", round(max(P), 3), "Tmax", round(max(T), 1), "Umax T", U[int(np.argmax(T))])
