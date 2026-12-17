import json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 200})
R=json.load(open("resultados.json")); A=R["adrar"]; N=R["rn"]
C = {"ref": "#111111", "lp": "#c0392b", "lph": "#e08e0b", "mlp": "#1f5fa8", "gbm": "#2e8b57"}
br=lambda x:f"{x:.2f}".replace(".",",")
def fmt(ax): ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f"{v:g}".replace(".",",").replace("-","−")))
def alpha_fig(ah, ylabel, xlabel, fn, amed=None):
    ah=np.array(ah); fig,ax=plt.subplots(figsize=(6.3,2.6))
    ref=amed if amed is not None else ah.mean()
    ax.bar(range(24),ah,color=[C["mlp"] if a>ref else "#9db8d9" for a in ah],width=.75)
    if amed is not None:
        ax.axhline(amed,ls="--",c=C["ref"],lw=1); ax.text(11.5,amed+.01,f"α médio = {br(amed)}",ha="center",fontsize=8,bbox=dict(fc="white",ec="none",pad=1))
    ax.axhline(1/7,ls=":",c=C["lp"],lw=1.2); ax.text(11.5,1/7+.01,"α = 1/7",ha="center",fontsize=8,color=C["lp"],bbox=dict(fc="white",ec="none",pad=1))
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_xticks(range(0,24,3)); fmt(ax); fig.tight_layout(); fig.savefig(fn); plt.close(fig)
alpha_fig(A["alpha_hora"],"α (10 → 50 m)","Hora (horário dos dados, próximo da hora solar)","fig/adrar_alpha_hora.png",A["alpha_emp"])
alpha_fig(N["alpha_hora_180"],"α (10 → 180 m)","Hora local (UTC−3)","fig/rn_alpha_hora.png")
hb=A["vies_horario"]; fig,ax=plt.subplots(figsize=(6.3,2.8))
lab={"LP α empírico":"Lei de Potência, α empírico","LP α por hora":"Lei de Potência, α por hora","MLP F3":"MLP (vento, T, P)","MLP F4":"MLP (vento, T, P, hora)"}
for k,c,ls in [("LP α empírico",C["lp"],"-"),("LP α por hora",C["lph"],"--"),("MLP F3",C["mlp"],"-"),("MLP F4",C["gbm"],"-")]:
    ax.plot(range(24),hb[k],color=c,ls=ls,marker="o",ms=2.5,lw=1.4,label=lab[k])
ax.axhline(0,c="#888",lw=.7); ax.set_xlabel("Hora"); ax.set_ylabel("Viés médio (m/s)"); ax.set_xticks(range(0,24,3)); fmt(ax)
ax.legend(fontsize=7.5,ncol=2,frameon=False,loc="lower center",bbox_to_anchor=(.5,1.0)); fig.tight_layout(); fig.savefig("fig/adrar_vies_hora.png"); plt.close(fig)
print("ok")
