"""Baixa os perfis validados da torre de Cabauw (KNMI) pela Open Data API, sem bibliotecas externas.

Uso:
  python3 baixar_cabauw.py                 -> lista os meses disponíveis (não baixa nada)
  python3 baixar_cabauw.py 2019            -> baixa os arquivos de 2019 para a pasta dados_cabauw/
  python3 baixar_cabauw.py 2019 --lc1      -> usa o produto com falhas preenchidas (lc1, v1.1), se o lb1 estiver incompleto

A chave anônima abaixo é a publicada na documentação do KNMI (válida até 01/08/2027, limites compartilhados).
Se ela expirar ou der erro 401/403, crie uma chave gratuita em https://developer.dataplatform.knmi.nl/apis
e passe-a com --chave SUA_CHAVE.
"""
import sys, os, json, re, time, urllib.request, urllib.parse, collections

CHAVE = ("eyJvcmciOiI1ZTU1NGUxOTI3NGE5NjAwMDEyYTNlYjEiLCJpZCI6IjUzYTg1ZDBhMmQ5YzRkYzJiYWNlNzQ4"
         "NTQ2Zjk4ODExIiwiaCI6Im11cm11cjEyOCJ9")
BASE = "https://api.dataplatform.knmi.nl/open-data/v1/datasets/{ds}/versions/{v}/files"

def pedir(url, chave):
    req = urllib.request.Request(url, headers={"Authorization": chave})
    for tent in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429: print("limite de requisições atingido; aguardando 60 s..."); time.sleep(60); continue
            raise SystemExit(f"Erro HTTP {e.code} em {url}\n{e.read()[:300]!r}\n"
                             "Se for 401/403, crie uma chave em https://developer.dataplatform.knmi.nl/apis e use --chave.")
    raise SystemExit("Falhou após várias tentativas.")

def listar(ds, v, chave):
    arqs, token = [], None
    while True:
        q = {"maxKeys": 500, "orderBy": "filename"}
        if token: q["nextPageToken"] = token
        r = pedir(BASE.format(ds=ds, v=v) + "?" + urllib.parse.urlencode(q), chave)
        arqs += [f["filename"] for f in r.get("files", [])]
        token = r.get("nextPageToken")
        if not token or not r.get("isTruncated", True): break
    return arqs

def main():
    a = sys.argv[1:]; chave = CHAVE
    if "--chave" in a: i = a.index("--chave"); chave = a[i+1]; del a[i:i+2]
    ds, v = ("cesar_tower_meteo_lc1_t10", "v1.1") if "--lc1" in a else ("cesar_tower_meteo_lb1_t10", "v1.3")
    a = [x for x in a if x != "--lc1"]; ano = a[0] if a else None
    print(f"Conjunto: {ds} {v}")
    arqs = listar(ds, v, chave); print(f"{len(arqs)} arquivos no conjunto.")
    meses = collections.defaultdict(list)
    for f in arqs:
        m = re.search(r"(19|20)\d{2}(0[1-9]|1[0-2])", f)
        if m: meses[m.group(0)[:4]].append(m.group(0)[4:])
    print("Meses disponíveis por ano:")
    for y in sorted(meses): print(f"  {y}: {len(set(meses[y])):2d} meses  {' '.join(sorted(set(meses[y])))}")
    if not ano:
        print("\nEscolha um ano com 12 meses e rode: python3 baixar_cabauw.py ANO"); return
    sel = [f for f in arqs if re.search(rf"{ano}(0[1-9]|1[0-2])", f)]
    if not sel: raise SystemExit(f"Nenhum arquivo de {ano}. Exemplos de nomes: {arqs[:3]}")
    os.makedirs("dados_cabauw", exist_ok=True)
    for f in sel:
        dest = os.path.join("dados_cabauw", f)
        if os.path.exists(dest): print("já existe:", f); continue
        url = pedir(BASE.format(ds=ds, v=v) + f"/{urllib.parse.quote(f)}/url", chave)["temporaryDownloadUrl"]
        urllib.request.urlretrieve(url, dest); print("baixado:", f, f"({os.path.getsize(dest)/1e6:.1f} MB)")
    print(f"\nPronto. Agora rode: python3 cabauw.py dados_cabauw res_cabauw.json")

if __name__ == "__main__":
    main()
