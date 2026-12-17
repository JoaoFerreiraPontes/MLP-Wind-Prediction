# MLP Wind Prediction

Código, dados e previsões do Trabalho de Conclusão de Curso:

**Aprendizado de máquina na estimativa do cisalhamento do vento acima do cubo e de indicadores de fadiga do mancal principal: prova de conceito com verificação em medições de vento**

J. V. P. F. Pontes e R. N. A. Prado (orientador). Engenharia de Energia, IFRN, Campus Natal-Central, 2026.

## Resumo

O trabalho avalia se uma rede neural do tipo Perceptron Multicamadas (MLP) estima o vento acima do cubo de um aerogerador, e o momento de inclinação que ele causa no mancal principal, melhor que a Lei de Potência com a mesma informação de entrada. Uma linha de base tabular, sem rede neural, separa o ganho da rede do ganho de usar melhor os dados.

* Perfil de referência: Sup3rWind (NREL), Mato Grande (RN), 2022.
* Verificação com medições: torre de Cabauw (KNMI, Países Baixos), 2025, e estação de São João do Cariri (Rede SONDA, INPE), 2007 e 2008.
* Cargas: modelo aerodinâmico BEM do aerogerador de referência IEA 3,4 MW (CCBlade, WISDEM).

## Como reproduzir

Requer Python 3.13. No Windows, rode os arquivos `.sh` pelo Git Bash.

```bash
pip install -r requirements.txt
./preparar.sh          # ajusta os caminhos dos scripts para esta pasta (uma vez)
python3 verificar.py   # cerca de 2 minutos; recalcula 16 números do TCC
```

O resultado esperado termina com `16 de 16 verificações conferem.`

A reprodução completa, com novo treino de todos os modelos, é feita com `./executar.sh` e leva várias horas.

## Organização

| Caminho | Conteúdo |
|---|---|
| `verificar.py` | conferência rápida dos resultados publicados |
| `executar.sh`, `preparar.sh` | reprodução completa e ajuste de caminhos |
| `MANIFESTO.md` | de qual script e de qual arquivo vem cada tabela, figura e número do TCC |
| `LEIAME.md` | descrição detalhada do pacote |
| `tcc/pkg/codigo_verificacao/` | núcleo comum: controle de qualidade, validação, métodos analíticos, modelo BEM tabelado e leitores dos dados |
| `tcc/vN/` | scripts e resultados (JSON) de cada rodada de análise |
| `tcc/dados/` | dados do Mato Grande (Sup3rWind) |
| `rev/cab/` | dados da torre de Cabauw (KNMI), 12 arquivos mensais |
| `tcc/v3`, `tcc/v5`, `tcc/v103` | séries processadas e previsões dos modelos (`.pkl`, `.npy`, `.npz`) |

## Dados e licenças

| Base | Licença | Fonte |
|---|---|---|
| Sup3rWind, ponto 5,53° S, 35,81° O, 2022 | CC BY 4.0 | BENTON, B. et al. Sup3rWind. NREL, 2024. https://data.openei.org/submissions/8455 |
| Cabauw, `cesar_tower_meteo_lb1_t10`, versão 1.3, 2025 | CC BY 4.0 | KNMI, 2025. https://dataplatform.knmi.nl/dataset/cesar-tower-meteo-lb1-t10-v1-3 |
| Rede SONDA, São João do Cariri (SCR) | não redistribuída | INPE. Arquivos mensais em http://sonda.ccst.inpe.br/basedados/dados/eolicos/SCR/ (cópias no Internet Archive) |

Os dados da SONDA não estão incluídos porque as condições de redistribuição não foram confirmadas. O resultado do cenário N2 está em `rev/res_rev.json`, e o script `rev/rev.py` o recalcula a partir de `rev/son/SCR.csv`, cujo formato está descrito no `LEIAME.md`.

Quem usar estes dados deve citar as fontes originais.

## Limitações

As cargas são aerodinâmicas e quase estacionárias, calculadas e não medidas, e servem para comparar métodos de estimativa do perfil, não para estimar cargas de projeto. O perfil de referência principal é um produto de modelo, de um único ponto e ano.

## Como citar

PONTES, J. V. P. F.; PRADO, R. N. A. Aprendizado de máquina na estimativa do cisalhamento do vento acima do cubo e de indicadores de fadiga do mancal principal: prova de conceito com verificação em medições de vento. Trabalho de Conclusão de Curso (Engenharia de Energia), Instituto Federal do Rio Grande do Norte, Natal, 2026.
