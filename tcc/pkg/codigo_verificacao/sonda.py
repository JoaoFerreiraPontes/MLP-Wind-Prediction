"""Verificação com a estação SONDA de São João do Cariri, PB (INPE), cenário N2. Uso: python3 sonda.py <arquivo_ou_pasta> <col_tempo> <col_v10> <col_v25> <col_v50> [fuso_utc=0]  (use "-" em col_v10 se não houver 10 m)
Os nomes das colunas variam entre arquivos da rede; informe-os na chamada. Hora local: UTC-3."""
import sys, glob, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipeline as pl
if __name__ == "__main__":
    src, ct, c10, c25, c50 = sys.argv[1:6]; fuso = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
    arqs = sorted(glob.glob(os.path.join(src, "*.csv"))) if os.path.isdir(src) else [src]
    D = pd.concat([pd.read_csv(a, sep=None, engine="python") for a in arqs], ignore_index=True)
    tem10 = c10 != "-"; cols = (["v10"] if tem10 else []) + ["v25", "v50"]
    D = D.rename(columns={ct: "t", c10: "v10", c25: "v25", c50: "v50"})[["t"] + cols]
    D["t"] = pd.to_datetime(D.t) + pd.Timedelta(hours=-3 - fuso)
    D, nq = pl.qc(D, cols); D = pl.prepara(D)
    print("registros:", nq, "| período:", D.t.min(), "a", D.t.max()); R = {"qc": nq}
    cen = [("N1: 10 m", ["v10"], ["v50"], "hora"), ("N2: 25 m", ["v25"], ["v50"], "hora"), ("N3: 10 e 25 m", ["v10", "v25"], ["v50"], "calh")]
    for nome, lv, tg, ref in (cen if tem10 else cen[1:2]):
        P = pl.cenario(D, lv, tg); R[nome] = pl.avalia(D, P, ref); R[nome]["campanha"] = pl.campanha(D, lv, "v50")
        print(nome, {k: round(v["v50"]["RMSE"], 3) for k, v in R[nome]["metricas"].items()}, R[nome]["ic"]["v50"], flush=True)
    json.dump(R, open(sys.argv[7] if len(sys.argv) > 7 else "res_sonda.json", "w"), indent=1, default=str)
