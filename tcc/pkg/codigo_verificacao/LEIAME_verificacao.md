# Verificação com dados medidos (TCC v5)

Requisitos: Python 3.10+ e `pip install numpy pandas scikit-learn xarray netCDF4`.
Mantenha todos os arquivos desta pasta juntos (inclusive `tabela_bem.npz`, a tabela do modelo BEM do IEA 3,4 MW).

## Cabauw (KNMI)
O KNMI não oferece botão de download no site; os arquivos vêm pela API de dados abertos. Use o script:
1. `python3 baixar_cabauw.py` -> lista os meses disponíveis por ano (produto lb1 v1.3, validado, sem falhas preenchidas).
2. Escolha o ano mais recente com 12 meses e rode `python3 baixar_cabauw.py ANO` -> salva em `dados_cabauw/`.
   (Se o lb1 não tiver ano completo recente: `python3 baixar_cabauw.py ANO --lc1`.)
   A chave anônima embutida vale até 01/08/2027; se der erro 401/403, crie uma chave gratuita no Developer Portal e use `--chave`.
3. Rode: `python3 cabauw.py dados_cabauw res_cabauw.json`
   - O programa imprime as variáveis do 1º arquivo, as alturas (devem ser 10, 20, 40, 80, 140, 200 m) e o período.
   - Aceita velocidade como `F[time, z]` ou como `F010 ... F200`. Horários do KNMI em UTC são convertidos para hora solar local (+20 min).
   - Cenários: C3 (80 m), C4 (40 e 80 m), C5 (aerogerador virtual: potência BEM com 3% de ruído, nacele a 110 m com 2%).
   - Tempo de execução: da ordem de 1 h em um notebook comum.

## SONDA (INPE)
Atenção: a estação de Natal NÃO coleta dados anemométricos, e o portal sonda.ccst.inpe.br hoje só distribui dados solarimétricos.
Os dados anemométricos históricos estão no catálogo do INPE (https://data.inpe.br, busque "Dados Anemométricos"):
São João do Cariri (PB) 2006-2008, Triunfo (PE) 2004-2007, Belo Jardim (PE) 2004-2005. Baixe um ano completo (ex.: 2007, São João do Cariri).
Se o link do catálogo falhar, peça os arquivos ao e-mail da rede (sonda@inpe.br). Essas estações medem só 25 e 50 m (cenário N2).
`python3 sonda.py <arquivo_ou_pasta_csv> <col_tempo> <col_v10> <col_v25> <col_v50> -3 res_sonda.json`
- `-3` = horários já em UTC−3 (padrão da rede). Use `0` se estiverem em UTC.
- Sem o nível de 10 m (caso das estações históricas do Nordeste): use `-` no lugar de `col_v10`; só o cenário N2 é avaliado.
  Exemplo: `python3 sonda.py dados_sonda/ data_hora - ws25 ws50 -3 res_sonda.json`.

## Depois
Envie `res_cabauw.json` e `res_sonda.json` (ou os dados brutos) para preencher a Seção 4.7, o resumo e as conclusões.
Os programas foram testados apenas com arquivos sintéticos; esses testes verificam o código, não são resultados.
