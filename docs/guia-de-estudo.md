# Guia de estudo: como o projeto foi construído, etapa por etapa

Roteiro para entender o projeto na ordem em que ele foi feito. Cada fase traz o que foi entregue, os commits, o que ler, os comandos para ver as mudanças, perguntas de checagem e um exercício curto.

> Para as perguntas de boas práticas (origem, objetivo, modelo, critérios, escalabilidade, conclusão), veja [perguntas-chave.md](perguntas-chave.md).
>
> Este guia fica na branch `estudo`. A `main` (pública) não muda. Para voltar a ela: `git switch main`.

## Marcos (tags)

| Tag | Commit | Marca | Data |
|---|---|---|---|
| `base-rko` | `1b396ba` | Infraestrutura: RKO, instâncias, decoder, ferramentas, referência CP-SAT | 27/10 |
| `etapa5` | `2e23630` | Versão final da Etapa 5 (método exato) | 03/11 |
| `etapa6` | `b46f352` | Etapa 6: exato × metaheurística | 03/11 |
| `etapas5e6` | `9b30577` | Relatório consolidado com os gráficos | 04/11 |
| *(main)* | `22b5945` | Publicação: README, licença, docs, relatórios 1–4 | 02/12 |

As tags seguem a **ordem cronológica**, não o tema. Os primeiros experimentos com metaheurísticas (`dad7914`, `970a84e`, `8c31d3d`) caíram dentro do intervalo `base-rko..etapa5`, porque foram feitos em paralelo com o relatório da Etapa 5. Os nomes de arquivo antigos também valem nas tags: lá, o relatório ainda se chama `relatorios/etapa5/etapa5.pdf`.

## Cola de comandos git

```bash
git log --oneline --reverse etapa5..etapa6     # commits de uma fase
git diff --stat etapa5 etapa6                  # arquivos que mudaram entre dois marcos
git diff etapa5 etapa6 -- rko/Program/Problem/Problem.h   # o que mudou num arquivo
git show 68a46de                               # um commit: mensagem + diff
git show etapa5:ampl/rcpsp.mod                 # um arquivo como estava no marco
git log --follow -p -- ampl/rcpsp.mod          # a história de um arquivo

git switch --detach etapa5                     # o repositório inteiro como estava (só leitura)
git switch estudo                              # volta

git worktree add ../rcpsp-etapa5 etapa5        # duas versões lado a lado, em pastas separadas
git worktree remove ../rcpsp-etapa5            # desfaz
```

---

## Fase 0: Etapas 1–4 (antes do código)

**Entregas:** [descrição do problema](../relatorios/etapa1/etapa1-descricao-do-problema.pdf), [revisão bibliográfica](../relatorios/etapa2/etapa2-revisao-bibliografica.pdf), [dados](../relatorios/etapa3/etapa3-apresentacao-dos-dados.pdf) e [proposta](../relatorios/etapa4/etapa4-proposta-de-solucao.pdf). Não há commits: o repositório começa em 26/10.

**Ler, nesta ordem:** os quatro PDFs; depois a seção 3 de [metodologia.md](metodologia.md) (proposta × implementação).

**Checagem**
- Por que a produção de baterias é um RCPSP? O que são atividades, precedências e recursos nesse contexto?
- Por que a formulação tempo-indexada, e não a baseada em eventos (Etapa 2)?
- O que a Etapa 4 propôs que **não** foi feito, e por quê?

**Exercício:** resumir em 5 linhas o problema, os dados e a proposta. É a base do primeiro slide da apresentação.

## Fase 1: infraestrutura (`8f70954..base-rko`, 27/10)

| Commit | O que fez |
|---|---|
| `8c5be6d` | Adiciona o framework RKO v1.0.1, sem alterações |
| `f86225d` | Instâncias J30/J60 (`.dzn`) e cenários de teste |
| `96c1592` | **Decoder do RCPSP** em `Problem.h`: o único arquivo específico do problema |
| `e447685` | Ferramentas Python (parser, heurísticas, experimentos) e referência CP-SAT do J30 |
| `68a46de` | **Correção:** o RKO reportava uma solução pior do que a que tinha encontrado |
| `b218fc7` | Checagem de consistência entre os arquivos de saída |
| `1b396ba` | Referência CP-SAT do J60 e alvos de parada |

**Ler, nesta ordem**
1. `rko/Program/Main/main.cpp`: o fluxo do RKO (criação do pool → 9 metaheurísticas em paralelo → resultados).
2. `rko/Program/Problem/Problem.h`: leitura da instância e decoder (chaves → lista topológica → SSGS → FBI).
3. `tools/psplib.py` e `tools/heuristics.py`: o mesmo problema em Python (parser, SSGS, FBI, CPM, verificador).
4. `tools/experiments.py`: cenários, alvos, resumo com RPD e checagem de consistência.
5. Seções "O decoder do RCPSP" e "Como o `Problem.h` interage com o framework" de [notas-tecnicas.md](notas-tecnicas.md).

**Lição de bug:** `git show 68a46de`. Leia a mensagem do commit inteira: um problema de concorrência (o pool reordenado enquanto outra rotina segurava uma referência a ele) fazia o RKO reportar 45 quando tinha achado 43. O commit `b218fc7` acrescentou a checagem que pega esse tipo de erro.

**Checagem**
- Por que toda lista gerada pelo decoder é factível? Por que não são necessárias penalidades?
- Por que o RKO usa 9 threads mesmo quando roda uma só metaheurística?

**Exercício:**
```bash
cd rko/Program && make rebuild
./runTest ../Instances/RCPSP/test-debug.csv 9 0 1    # j301_1: o ótimo é 43
```

## Fase 2: Etapa 5, método exato (`base-rko..etapa5`, 27/10–03/11)

| Commit | O que fez |
|---|---|
| `54153cc` | Modelo AMPL (`ampl/rcpsp.mod`) e script `amplpy` |
| `f269912` | Validação no HiGHS e tabela da Etapa 5 |
| `25b7133` | **Correção:** sintaxe do AMPL; resolver o PLIM **antes** da LP, para não perder o MIP start |
| `661e344` | Resultados do Gurobi no J30 |
| `aed28c1` | Relatório da Etapa 5 |
| `fab902d` → `2e23630` | O relatório ganhou uma seção de metaheurísticas, que depois foi retirada (limite de 2 páginas) |
| `dad7914`, `970a84e`, `8c31d3d` | Primeiros experimentos GA × BRKGA × RKO, em paralelo (base da Etapa 6) |

**Ler, nesta ordem**
1. Seção "Formulação Matemática" da Etapa 4, e depois `ampl/rcpsp.mod`. Compare a restrição (3) da proposta (precedência **agregada**) com a **desagregada** do modelo.
2. `tools/exact_data.py`: como o `.dat` é gerado (horizonte H, janelas [ES, LS], MIP start).
3. `ampl/run_exact.py`: execução, gap, LP e verificação independente.
4. `tools/validate_exact_highs.py` e a seção "Validação do modelo" das notas técnicas.
5. O relatório da Etapa 5.

**Checagem**
- Por que reduzir o horizonte H corta o número de binárias de ~5.000 para 500–2.300?
- Por que a desagregada tem LP parecida com a agregada e, mesmo assim, limitantes inferiores bem melhores no B&B?
- Nas 3 instâncias que o Gurobi não fechou, o problema era a solução ou o limitante?

**Exercício:**
```bash
python ampl/run_exact.py --set selecao_j30 --dry-run   # gera os .dat e mostra o tamanho, sem solver
git show 25b7133                                       # por que a ordem PLIM → LP importa
```

## Fase 3: Etapa 6, exato × metaheurística (`etapa5..etapa6`, 03/11)

| Commit | O que fez |
|---|---|
| `091f814` | Orçamento fixo de cronogramas (`RCPSP_MAX_EVALS` em `Problem.h`) e script da rodada |
| `1acad24` | `.dat` das 5 instâncias J60 |
| `1854cec` | Rodada: metaheurísticas com 50.000 cronogramas (com e sem FBI) e Gurobi no J60 |
| `b46f352` | Relatório da Etapa 6 |

**Ler, nesta ordem**
1. `git diff etapa5 etapa6 -- rko/Program/Problem/Problem.h`: como o orçamento foi implementado.
2. `tools/run_metaheuristics.py` e `tools/rodada_etapa6.sh`: como a rodada inteira é disparada.
3. `tools/stats_mh.py`, depois `results/analise_metaheuristicas.md` (por tempo) e `results/analise_metaheuristicas_b50000.md` (por orçamento).
4. A seção 2 de [metodologia.md](metodologia.md), com as fórmulas e os testes.
5. O relatório da Etapa 6.

**Checagem**
- Por que 5.000 cronogramas não funcionam com o RKO? (Pista: `pool_schedules`.)
- O que significa "GA, BRKGA e RKO são equivalentes, e o FBI é o que decide"?
- Por que Wilcoxon **pareado** entre métodos, mas Mann-Whitney entre com e sem FBI?

**Exercício:** refazer o p de Friedman da rodada com orçamento e FBI (o esperado é 0,273):
```python
import csv
from scipy import stats
rows = list(csv.DictReader(open("results/mh_20261103_0825_b50000/summary.csv")))
by = {}
for r in rows:
    by.setdefault(r["mh"], {})[r["instance"]] = float(r["rpd_mean"])
insts = sorted(by["RKO"])
print(stats.friedmanchisquare(*[[by[m][i] for i in insts] for m in ("GA", "BRKGA", "RKO")]).pvalue)
```

## Fase 4: consolidação (`etapa6..etapas5e6`, 04/11)

`eefb89c` gera as 4 figuras; `9b30577` escreve o relatório consolidado.

**Ler:** `graficos/gera_graficos.py` e o [relatório consolidado](../relatorios/etapas5e6/etapas5e6-consolidado.pdf), que é a melhor base para o artigo e a apresentação.

**Exercício:** `python3 graficos/gera_graficos.py` refaz as figuras a partir de `results/`. Compare as PNGs com as versionadas. O `git status` vai mostrar os PDFs como alterados, porque o matplotlib grava a data de criação neles. Para descartar: `git restore graficos/`.

## Fase 5: publicação (`etapas5e6..main`, 05/11–02/12)

README, licença MIT, `docs/` e os relatórios 1–4. Não há código novo. **Ler:** [README](../README.md) e [relatorios/README.md](../relatorios/README.md).

---

## Ideias de experimento (nesta branch)

- **Qual metaheurística achou o melhor?** Registrar `omp_get_thread_num()` em `Problem.h`, no ponto em que uma melhoria é aceita, numa coluna `mh_best` (ou `POOL`, se vier da criação do pool). Em cerca de metade das execuções do J30, o melhor sai do pool, antes de qualquer metaheurística.
- **RKO como MIP start do Gurobi:** usar o makespan do RKO como horizonte H no J60. As janelas ficam mais estreitas, há menos binárias, e o Gurobi pode passar a fechar instâncias. É a extensão sugerida no consolidado.

Para salvar o que fizer aqui: `git add <arquivos> && git commit -m "..."`. Para levar algo para a `main` depois: `git switch main && git merge estudo`, ou `git cherry-pick <commit>` para só um commit.
