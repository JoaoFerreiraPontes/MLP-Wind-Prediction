import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig,ax=plt.subplots(figsize=(7.2,4.6),dpi=220); ax.set_xlim(0,100); ax.set_ylim(0,66); ax.axis("off")
def box(x,y,w,h,t,s,fc,ec,cols=None):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.4,rounding_size=1.2",fc=fc,ec=ec,lw=1.1))
    ax.text(x+w/2,y+h-2.4,t,ha="center",va="top",fontsize=8.2,weight="bold",color="#1a1a1a")
    if cols:
        for i,(ct,cs) in enumerate(cols):
            cx=x+w*(0.27+0.48*i); ax.text(cx,y+h-6.4,ct,ha="center",va="top",fontsize=7.2,weight="bold",color="#444")
            ax.text(cx,y+h-9.8,cs,ha="center",va="top",fontsize=6.9,color="#333",linespacing=1.35)
    else: ax.text(x+w/2,y+h-6.6,s,ha="center",va="top",fontsize=6.9,color="#333",linespacing=1.35)
def arr(pts):
    for (a,b),(c,d) in zip(pts[:-2],pts[1:-1]): ax.plot([a,c],[b,d],color="#555",lw=1)
    ax.annotate("",xy=pts[-1],xytext=pts[-2],arrowprops=dict(arrowstyle="-|>",color="#555",lw=1))
b1="#e8f0fa";e1="#1f5fa8";b2="#fdf1e6";e2="#c96a12";b3="#eef6ef";e3="#2e8b57"
box(2,48,30,15,"Ambiente controlado (RN)","Sup3rWind, 5 min, 2022\n10, 40, 100, 160 e 200 m\nperfil no papel do LiDAR",b1,e1)
box(36,48,30,15,"Cenários de informação","S1 a S4: vento em 1 ou 2 alturas\nS5: nacele, potência e hora\nvalidação: um mês de fora",b1,e1)
box(70,48,28,15,"Controle de qualidade","duplicatas, lacunas, limites\nfísicos e Tukey (3×IQR)\nconversão UTC → hora local",b1,e1)
box(2,21.5,62,21,"Métodos comparados","",b2,e2,cols=[("Sem aprendizado de máquina","α fixo, empírico e por hora\nα dinâmico e calibrados\nlinha de base tabular\n(hora × velocidade)"),("Aprendizado de máquina","MLP (modelo principal)\nGBM (comparação)\nentradas com e sem hora\nbusca em grade temporal")])
box(70,21.5,28,21,"Avaliação","MAE, RMSE, viés, erro em v³\nIC 95% (bootstrap em blocos)\nduração da campanha\ne ruído de medição",b2,e2)
box(6,2,40,14,"Cargas: BEM do IEA 3,4 MW","momento de inclinação e indicador\ndo mancal; amplitude 1P e DEL da pá",b3,e3)
box(54,2,40,14,"Sensor virtual e verificação","MLP que estima as cargas (em C);\nverificação: Cabauw e Rede SONDA",b3,e3)
arr([(32,55.5),(36,55.5)]); arr([(66,55.5),(70,55.5)])
arr([(84,48),(84,45.5),(33,45.5),(33,43.1)]); arr([(64,32),(70,32)])
arr([(84,21.5),(84,18.8),(26,18.8),(26,16.6)]); arr([(84,18.8),(74,18.8),(74,16.6)])
fig.savefig("fig/fluxo_tcc.png",bbox_inches="tight"); print("ok")
