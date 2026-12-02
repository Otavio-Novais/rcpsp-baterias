#!/usr/bin/env bash
# Rodada do AG proprio da Etapa 4 (tools/ga_proprio.py) nas 15 instancias da selecao (10 J30 + 5 J60),
# 10 execucoes com sementes fixas, rodar da raiz do repositorio:
#   0. calibracao da Etapa 4: populacao {30,50,100} x pm {0,02;0,05;0,10}, 5.000 cronogramas, em 3 J30
#      fora do experimento; a combinacao de menor makespan medio e usada em todas as rodadas abaixo
#   1. proposta fiel: 5.000 cronogramas, FBI so no melhor de cada geracao
#   2. a mesma proposta com 50.000 cronogramas
#   3. 50.000 com FBI em todo cronograma (mesmo decoder do RKO)  -> compara com a rodada b50000
#   4. 50.000 so com SSGS                                         -> compara com a rodada b50000_semFBI
#   5. testes estatisticos GA x BRKGA x RKO x AG4 (mesmo orcamento de 50.000)
# Com orcamento de cronogramas, o perfil de energia muda so o tempo, nao os resultados.
#
# Uso:  systemd-inhibit --what=sleep:idle bash tools/rodada_ag4.sh
# Duracao estimada: 1 a 2 h (calibracao: ~3 min) (4 processos; o modo "todos" e o mais caro). Nao faz commit.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}
RKO_COM=results/mh_20261103_0825_b50000           # rodada da Etapa 6 (mesmas 15 instancias)
RKO_SEM=results/mh_20261103_0828_b50000_semFBI
LOG=results/rodada_ag4_$(date +%Y%m%d_%H%M).log
status=0
{
  echo "== inicio $(date)"
  $PY tools/ga_proprio.py --calibrar --fbi melhor || status=1
  CAL=$(ls -d results/ag4_*_calibracao | tail -1)
  read -r POP PM < "$CAL/escolha.txt" || { POP=50; PM=0.05; status=1; }
  echo "== parametros calibrados: populacao $POP, pm $PM ($CAL)"
  P="--pop $POP --pm $PM"
  $PY tools/ga_proprio.py --budget 5000 --fbi melhor $P || status=1
  $PY tools/ga_proprio.py --budget 50000 --fbi melhor $P || status=1
  $PY tools/ga_proprio.py --budget 50000 --fbi todos $P || status=1
  $PY tools/ga_proprio.py --budget 50000 --fbi nenhum $P || status=1
  TODOS=$(ls -d results/ag4_*_b50000_todos | tail -1)
  NENHUM=$(ls -d results/ag4_*_b50000_nenhum | tail -1)
  echo "== analise: $RKO_COM + $TODOS x $RKO_SEM + $NENHUM"
  $PY tools/stats_mh.py "$RKO_COM,$TODOS" "$RKO_SEM,$NENHUM" --methods GA BRKGA RKO AG4 \
      --out results/analise_ag4.md || status=1
  echo "== fim $(date) (status $status)"
} 2>&1 | tee "$LOG"
