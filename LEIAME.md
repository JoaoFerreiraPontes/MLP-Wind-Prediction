# Pacote de reprodutibilidade — artigo (versão final) e monografia v9.5

Este pacote acompanha o TCC "Aprendizado de máquina na estimativa do cisalhamento do vento acima do cubo e de indicadores de fadiga do mancal principal". Ele vem em dois arquivos, que devem ser descompactados na **mesma pasta**:

- `pacote_reprodutibilidade_final.zip`: código, resultados (JSON), dados do Mato Grande e de Cabauw, fontes LaTeX;
- `previsoes_final.zip`: séries processadas e previsões (`tcc/v3/*.pkl`, `tcc/v3/*.npy`, `tcc/v5/*.npy`, `tcc/v103/*.npz`), separadas por tamanho.

## Como usar

1. `pip install -r requirements.txt` (Python 3.13; o `gcc` só é necessário para recompilar o sensor em C).
2. `./preparar.sh` — ajusta os caminhos dos scripts para a pasta atual (uma vez).
3. `python3 verificar.py` — **conferência rápida (cerca de 2 minutos)**: recalcula, a partir dos dados e das previsões incluídas, 16 números publicados no artigo (Tabelas 1, 3 e 4, Figura 3 e a comparação de S5 com a mesma informação) e informa se conferem.
4. `./executar.sh` — reprodução completa, com retreino de todos os modelos (várias horas).

## O que foi testado

Em uma pasta nova, fora do ambiente original, foram executados `preparar.sh`, `verificar.py` (16 de 16 verificações conferiram) e, como teste de integração com os dados brutos, `tcc/v10/util10.py` (Cabauw, do arquivo netCDF até a Tabela 4). A cadeia completa de `executar.sh` não foi reexecutada do zero em ambiente limpo, porque exige várias horas; cada etapa foi executada no ambiente original, e seus resultados são os JSON incluídos.

## Dados

| Base | Onde está | Licença e observações |
|---|---|---|
| Sup3rWind, Mato Grande (RN), 2022 | `tcc/dados/sup3rwind_mato_grande_2022.csv` | Dados públicos do NREL (Benton *et al.*, 2024), extraídos para o ponto 5,53° S, 35,81° O |
| Cabauw (KNMI), 2025 | `rev/cab/*.nc` (12 arquivos mensais) | `cesar_tower_meteo_lb1_t10`, versão 1.3, licença CC BY 4.0 (atribuição: KNMI). Para baixar de novo: `python3 tcc/pkg/codigo_verificacao/baixar_cabauw.py 2025` e mover os `.nc` de `dados_cabauw/` para `rev/cab/` |
| SONDA, São João do Cariri (INPE) | **não incluída** | As condições de redistribuição das cópias arquivadas não foram confirmadas. Os arquivos mensais estão em `http://sonda.ccst.inpe.br/basedados/dados/eolicos/SCR/` (cópias no Internet Archive). O arquivo `rev/son/SCR.csv` esperado tem as colunas `t,v25,v50,wd25,wd50,T25,T50` (t em UTC, passo de 10 min, 2006–2008). Sem ele, o cenário N2 não é recalculado |
| Turbina IEA 3,4 MW | instalada com o WISDEM | O `bem.py` procura `examples/02_reference_turbines/IEA-3p4-130-RWT.yaml` na pasta de pacotes do Python; a variável `IEA34_YAML` permite indicar outro caminho |

O script `tcc/v2/adr_f2.py` (apêndice da monografia com dados de Adrar) depende de um arquivo externo que não é redistribuído e não faz parte de `executar.sh`.

## Organização

A árvore `tcc/` reproduz a do ambiente original: cada pasta `vN` guarda os scripts de uma rodada de análise e os resultados que eles gravaram. `MANIFESTO.md` liga cada tabela, figura e número do artigo ao script e ao arquivo de resultados de origem. As rodadas mais recentes são:

| Pasta | Conteúdo |
|---|---|
| `tcc/v10/` | Validação aninhada da escolha de hiperparâmetros (S4), parada antecipada com validação em bloco temporal e melhor formulação analítica na Tabela 4 |
| `tcc/v103/` | S5 com a mesma informação das formulações analíticas (`s5same.py`); previsões de Cabauw, regressão linear, cinco sementes e cobertura mínima (`cab103.py`, `agg103.py`); regressão linear, sementes, autocorrelação dos erros e perturbações do perfil no Mato Grande (`mg103.py`); convergência da discretização do BEM (`bemconv.py`) |
| `tcc/pkg/codigo_verificacao/` | Núcleo comum: controle de qualidade, validação, métodos analíticos, BEM tabelado (`loads2.py`, `tabela_bem.npz`), leitores de Cabauw e SONDA e download de Cabauw |
| `tcc/v3/` | Modelo BEM (`bem.py`), cargas de referência, sensor virtual; `sensor_func.c` é a rede de 5 saídas exportada para C, compilada por `ana_v3.py` |
| `tcc/vfinal/` | Sensibilidade de C3 ao nível de 40 m no cálculo das cargas (`c3_40m.py`) e Figura 4 do artigo (`fig_perfis.py`) |
| `tcc/artf/`, `tcc/tex95/` | Fontes LaTeX do artigo final (XeLaTeX, fonte Carlito; figuras em `fig/`) e da monografia v9.5 (pdfLaTeX), que não traz as mudanças da versão final do artigo |
