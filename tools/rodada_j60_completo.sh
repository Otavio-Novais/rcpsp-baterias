#!/usr/bin/env bash
# Rodada do J60 completo (480 instancias, todas as RS), rodar da raiz do repositorio,
# com o notebook na tomada:
#   1. GA x BRKGA x RKO com orcamento de 50.000 cronogramas, decoder com FBI
#   2. o mesmo com o decoder so com SSGS (sem FBI)
#   3. testes estatisticos (Friedman, Wilcoxon + Holm, Mann-Whitney) e desvio do CPM
# Para ao atingir o otimo nas 409 instancias com otimo provado (results/reference_j60.csv);
# nas 71 sem prova, roda o orcamento inteiro e o RPD e medido contra o melhor limitante superior.
#
# Uso:  systemd-inhibit --what=sleep:idle bash tools/rodada_j60_completo.sh
# Duracao estimada: 3 a 5 h (pior caso ~0,8 s por execucao x 480 x 10 x 3 metodos com FBI;
# sem FBI e mais rapido). Nao faz commit: confira os resultados antes.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}
LOG=results/rodada_j60_completo_$(date +%Y%m%d_%H%M).log
status=0
{
  echo "== inicio $(date)"
  $PY tools/run_metaheuristics.py --sets j60_completo --budget 50000 || status=1
  $PY tools/run_metaheuristics.py --sets j60_completo --budget 50000 --fbi 0 || status=1
  COM=$(ls -d results/mh_*_b50000 | tail -1)
  SEM=$(ls -d results/mh_*_b50000_semFBI | tail -1)
  echo "== analise: $COM x $SEM"
  $PY tools/stats_mh.py "$COM" "$SEM" --out results/analise_j60_completo.md || status=1
  echo "== fim $(date) (status $status)"
} 2>&1 | tee "$LOG"
