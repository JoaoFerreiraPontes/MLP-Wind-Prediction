#!/usr/bin/env bash
# Reprodução completa (várias horas em 2 núcleos). Para conferir os números sem retreinar, use: python3 verificar.py
# Pré-requisitos: Python 3.13, gcc (para o sensor em C), pip install -r requirements.txt, ./preparar.sh.
set -e
RAIZ=$(cd "$(dirname "$0")" && pwd); [ -f "$RAIZ/.preparado" ] || "$RAIZ/preparar.sh"
roda(){ (cd "$RAIZ/tcc/$(dirname "$1")" && echo ">> $1 ${*:2}" && python3 "$(basename "$1")" "${@:2}"); }
# 0. Dados de Cabauw: já incluídos em rev/cab (CC BY 4.0). Para baixar de novo: python3 tcc/pkg/codigo_verificacao/baixar_cabauw.py 2025
#    e mova os arquivos .nc de dados_cabauw/ para rev/cab/. Dados da SONDA: ver LEIAME (não redistribuídos).
# 1. Mato Grande (Sup3rWind): cenários, previsões, cargas
roda v2/exp2.py; roda v2/exp3.py; roda v2/exp4.py; roda v2/exp5.py; roda v2/exp6.py
roda v3/bem.py; roda v3/exp_v3.py; roda v3/exp_load.py; roda v3/ana_v3.py; roda v3/ci_loads.py
roda v3/scada_test.py; roda v3/scada_sensor.py
roda v5/exp_s5.py; roda v5/exp_v5b.py; roda v5/ana_v5.py
roda v6/rn_v6.py
# 2. Verificação com medições (Cabauw; a SONDA exige rev/son/SCR.csv)
[ -f "$RAIZ/rev/son/SCR.csv" ] && (cd "$RAIZ/rev" && python3 rev.py && python3 c5_pot.py) || echo "SONDA ausente: pulando rev.py e c5_pot.py"
roda v6/cab_v6.py A3; roda v6/cab_v6.py A4; [ -f "$RAIZ/rev/son/SCR.csv" ] && roda v6/cab_v6.py B || echo "SONDA ausente: pulando cab_v6.py B"
# 3. Sensibilidades e análises acrescentadas após a obtenção dos dados
roda v7/wk_rn.py; roda v7/wk_cab.py; roda v8/util.py; roda v8/razoes.py
roda v9/tukey.py; roda v9/cab9.py principal; roda v9/cab9.py semtukey; roda v9/gbm9.py; roda v9/camp9.py; roda v9/hp9.py
roda v10/nested10.py S4; roda v10/es10.py; roda v10/util10.py
roda v103/s5same.py; roda v103/cab103.py; roda v103/agg103.py; roda v103/mg103.py; roda v103/bemconv.py
roda vfinal/c3_40m.py; roda vfinal/fig_perfis.py
# 4. Figuras e macros (rodar na raiz tcc/). As tabelas do artigo têm ajustes manuais descritos no MANIFESTO.
(cd "$RAIZ/tcc" && for f in fig2 fig3 fig5 fig6 fig6b figfix fig_rotor fig9 fluxo4; do python3 $f.py; done)
# 5. Documentos: tcc/tex95 (pdflatex) e tcc/artf (xelatex, fonte Carlito)
(cd "$RAIZ/tcc/tex95" && pdflatex tcc.tex && pdflatex tcc.tex)
(cd "$RAIZ/tcc/artf" && xelatex artigo.tex && xelatex artigo.tex)
