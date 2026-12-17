"""Verificação com a torre de Cabauw (KNMI). Uso: python3 cabauw.py <pasta_com_arquivos_netcdf_ou_csv> [saida.json]
Procura a velocidade do vento por altura (variável com dimensão de altura e unidade m/s, por exemplo 'F'),
converte para hora solar local (longitude 4,927° L: UTC + 19,7 min) e aplica o procedimento do TCC."""
import sys, glob, os, re, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipeline as pl
LON = 4.927
def _df_nc(a):
    """Lê um arquivo NetCDF do KNMI. Aceita velocidade como variável única com dimensão de altura (ex.: F[time, z])
    ou como uma variável por altura (ex.: F200, F140, F080, F040, F020, F010)."""
    import xarray as xr
    ds = xr.open_dataset(a)
    zdim = next((d for d in ds.dims if d.lower() in ("z", "height", "level", "nz")), None)
    if zdim is not None:
        cand = [v for v in ds.data_vars if zdim in ds[v].dims and (v.upper() in ("F", "FF", "WS", "WSPD") or "m s-1" in str(ds[v].attrs.get("units", "")) or "m/s" in str(ds[v].attrs.get("units", "")))]
        ws = next((v for v in cand if v.upper() in ("F", "FF", "WS", "WSPD")), cand[0])
        z = ds[zdim].values; df = ds[ws].to_pandas()
        if df.shape[0] != ds.sizes["time"]: df = df.T
        df.columns = [f"v{int(round(float(h)))}" for h in z]
    else:
        vs = sorted(v for v in ds.data_vars if re.fullmatch(r"F\d{3}", v))
        if not vs: raise SystemExit(f"{a}: velocidade não encontrada. Variáveis: {list(ds.data_vars)}")
        df = pd.DataFrame({f"v{int(v[1:])}": ds[v].to_pandas() for v in vs})
    df.index.name = "t"; return df.reset_index(), ds
def carrega(pasta):
    arqs = sorted(glob.glob(os.path.join(pasta, "**", "*.nc"), recursive=True))
    if arqs:
        partes = []
        for i, a in enumerate(arqs):
            df, ds = _df_nc(a); partes.append(df)
            if i == 0:
                print("arquivo:", os.path.basename(a)); print("variáveis:", list(ds.data_vars))
                print("atributos do tempo:", dict(ds["time"].attrs), ds["time"].encoding.get("units", ""))
        D = pd.concat(partes, ignore_index=True)
    else:
        arq = sorted(glob.glob(os.path.join(pasta, "*.csv")))[0]; D = pd.read_csv(arq); D = D.rename(columns={D.columns[0]: "t"})
    # dados do KNMI em UTC: conversão para hora solar local (longitude 4,927 graus L)
    D["t"] = pd.to_datetime(D["t"]).dt.tz_localize(None) + pd.Timedelta(minutes=round(LON/15*60))
    return D
if __name__ == "__main__":
    D = carrega(sys.argv[1]); cols = sorted([c for c in D.columns if c.startswith("v")], key=pl.z_of)
    D, nq = pl.qc(D, cols); D = pl.prepara(D); zn = np.array([pl.z_of(c) for c in cols])
    print("alturas:", cols, "| registros:", nq, "| período:", D.t.min(), "a", D.t.max())
    R = {"qc": nq, "alturas": cols}
    for nome, lv, tg, ref in [("C3: 80 m", ["v80"], ["v140", "v200"], "hora"), ("C4: 40 e 80 m", ["v40", "v80"], ["v140", "v200"], "calh")]:
        P = pl.cenario(D, lv, tg); R[nome] = pl.avalia(D, P, ref)
        R[nome]["cargas"] = pl.cargas(D, P, zn, cols, [ref, "emp", "mlph"])
        R[nome]["campanha"] = pl.campanha(D, lv, "v200")
        print(nome, {k: round(v["v200"]["RMSE"], 3) for k, v in R[nome]["metricas"].items()}, R[nome]["ic"]["v200"], flush=True)
    # C5: aerogerador virtual (BEM) sobre o perfil medido; sinais de turbina com ruído (potência 3%, nacele 2%)
    P, D5 = pl.cenario_turbina(D, cols, zn); R["C5: turbina"] = pl.avalia(D5, P, "potcal")
    R["C5: turbina"]["cargas"] = pl.cargas(D5, P, zn, cols, ["hora", "potcal", "mlph"])
    print("C5: turbina", {k: round(v["v200"]["RMSE"], 3) for k, v in R["C5: turbina"]["metricas"].items()}, R["C5: turbina"]["ic"]["v200"], flush=True)
    json.dump(R, open(sys.argv[2] if len(sys.argv) > 2 else "res_cabauw.json", "w"), indent=1, default=str)
