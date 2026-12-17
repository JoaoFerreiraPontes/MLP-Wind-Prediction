# Manifesto: de onde vem cada elemento do artigo (versão final)

Caminhos relativos à pasta `tcc/` (scripts e resultados ficam juntos em cada `vN/`); as fontes LaTeX do artigo estão em `tcc/artf/` e as da monografia em `tcc/tex95/`.

| Elemento do artigo | Arquivo LaTeX | Gerador | Resultados usados | Script que produz os resultados |
|---|---|---|---|---|
| Quadro 1 (cenários) | `tab_a1.tex` | `gen_art.py`, ajustado por `gen9.py` | — | — |
| Tabela 1 (vento a 200 m, Mato Grande) | `tab_a2.tex` | `gen_art.py` + `gen9.py` (GBM em S5); linha S5 dividida em com e sem potência, editada com `v103/s5same.json` e `v6/res_rn6.json` | `v6/res_rn6.json`, `v5/res_v5.json`, `v9/gbm9.json`, `v103/s5same.json` | `v6/rn_v6.py`, `v5/ana_v5.py`, `v9/gbm9.py`, `v103/s5same.py` |
| Tabela 2 (cargas, Mato Grande) | `tab_a3.tex` | `gen_art.py` + `gen9.py` (formato) | `v5/res_v5.json`, `v5/res_v5b.json`, `v6/res_rn6.json` | `v5/ana_v5.py`, `v5/exp_v5b.py`, `v6/rn_v6.py` |
| Tabela 3 (verificação) | `tab_a4.tex` | `gen_art.py` + `gen9.py` (sem C5) | `v6/res_cab6_*.json`, `res_rev.json` | `v6/cab_v6.py`, `rev/rev.py` (raiz do pacote) |
| Tabela 4 (escala de tempo) | `tab_a5.tex` | `gen8.py` + `gen9.py` (formato); linha do expoente calibrado limitado copiada de `v10/util10.json` | `v8/util_cab.json`, `v10/util10.json` | `v8/util.py`, `v10/util10.py` |
| Quadro 2 (hipóteses) | `artigo.tex` | texto, com macros | vários | — |
| Figura 1 (etapas) | `fluxo_tcc.png` | `fluxo4.py` | — | — |
| Figura 2 (expoente por camada) | `v2_alfa_camadas.png` | `fig2.py` | `v2/alfa_camadas_hora.json` | `v2/exp*.py` |
| Figura 3 (fadiga por hora) | `v5_dano_hora.png` | `fig5.py` | `v5/dano_hora.json` | `v5/ana_v5.py` |
| Figura 4 (perfis médios em S4) | `perfis_s4.png` | `vfinal/fig_perfis.py` | `v3/pred_v3.npy`, `v3/D.pkl` | `v3/exp_v3.py` |
| Figura 5 (expoente medido) | `v6_alfa_medido.png` | `fig6.py` | `v6/alfa_hora_medido.json` | `v6/cab_v6.py` |
| Tabela 5 (robustez) | `tab_a6.tex` | escrita à mão, com macros | `v10/*.json`, `v103/*.json`, `vfinal/c3_40m.json`, `num*.tex` | ver a tabela abaixo |
| Números no texto | `num*.tex` | `gen1b.py`, `gen2.py` a `gen5.py`, `gen7.py`, `gen8.py`, `gen9.py` | os JSON das pastas `vN/` | ver `executar.sh` |

Análises acrescentadas depois da obtenção dos dados, citadas no texto: `v9/tukey.py` e `v9/cab9.py semtukey` (critério de Tukey); `v9/cab9.py principal` (intervalos semanais, sensor direto em C4, noite solar); `v9/gbm9.py` (GBM em S5 e C5); `v9/camp9.py` (campanhas contíguas); `v9/hp9.py` (robustez aos hiperparâmetros); `v10/nested10.py S4` (validação aninhada dos hiperparâmetros, macros `NestRed` e `NestCi` em `num11.tex`); `v10/es10.py` (parada antecipada com validação interna em bloco temporal, macros `Es*`); `v10/util10.py` (melhor formulação analítica na Tabela 4). A contagem de registros de Cabauw citada na Seção 3.1 (52.560 brutos; 6.545 com nível ausente; 2 fora do ano após a conversão para hora solar; 80 removidos por Tukey; 45.933 finais; 41.873 em operação) sai de `v10/util10.py` e de `pkg/codigo_verificacao/pipeline.py`.

No artigo, as antigas figuras do viés por hora em S4 (v10.2) e do RMSE por cenário (v10.3.1) saíram do corpo do texto; ambas continuam na monografia.

Ajustes manuais no artigo (v10.2 e v10.3.1), feitos sobre as tabelas geradas: as tabelas passaram a flutuar (`[!htb]`), as notas das Tabelas 2 e 4 ganharam a definição do RMSE em porcentagem (média do valor absoluto do momento) e a Tabela 4 ganhou a linha do expoente calibrado limitado, com os valores de `v10/util10.json`. Na v10.3.1, a nota do Quadro 1 passou a descrever a interpolação do vento de nacele em S5 e C5, e a linha S5 da Tabela 1 ganhou a nota sobre a comparação com a mesma informação. Os números dessas mudanças estão nos JSON citados; rodar `gen9.py` de novo regenera as tabelas sem esses ajustes.

Números acrescentados na v10.3.1 (texto do artigo e da monografia), todos em `v103/`:

| Número | Arquivo de resultados | Script |
|---|---|---|
| S5 com a mesma informação (MLP sem potência x expoente por hora: 5,5%, IC 4,4–6,6%) | `s5same.json` | `s5same.py` |
| Regressão linear x linha de base; MLP com cinco sementes (S3, S4) | `mg103.json` | `mg103.py` |
| Regressão linear e cinco sementes (C3, C4); previsões de Cabauw salvas | `cab103.json`, `pred_cabauw_C3C4.npz` | `cab103.py` |
| Cobertura mensal de Cabauw (junho 58%, agosto 26%) e Tabela 4 com cobertura >= 80% | `agg103.json` | `agg103.py` |
| Autocorrelação do erro (0,52 em 1 h; 0,32 em 1 dia; 0,20 em 7 dias) e perturbação de ±2% e ±5% a 160–200 m | `mg103.json` | `mg103.py` |
| Convergência do BEM (144 azimutes e 240 faixas; 60 seções; passo de 0,25 m/s) | `bemconv.json` | `bemconv.py` |
| Previsões negativas (máximo de 6 em 420 mil valores, REWS < 1,1 m/s) | `s5same.json`, `mg103.json` | `s5same.py`, `mg103.py` |
| Curva de potência do BEM (patamar de 3,47 MW a 9,8 m/s; Cp máximo 0,48) | saída de `v3/bem.py` | `v3/bem.py` |

Mudanças da versão final do artigo:

| Mudança | Arquivo de resultados | Script |
|---|---|---|
| C3 com o nível de 40 m também estimado no cálculo das cargas (MLP: 59,1% e −14,8%, contra 56,0% e −14,2%; α = 1/7: −58%, contra −50%) | `vfinal/c3_40m.json` | `vfinal/c3_40m.py` |
| Figura 4: perfis médios à noite e de dia em S4 | `v3/pred_v3.npy` | `vfinal/fig_perfis.py` |
| Tabela 5: verificações de robustez reunidas (antes espalhadas pelo texto) | ver as linhas acima | — |
| Referência ao WISDEM 4.2.9 | — | — |
