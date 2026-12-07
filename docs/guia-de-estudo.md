# Guia de estudo: como o projeto foi construído, etapa por etapa

Roteiro para entender o projeto na ordem em que ele foi feito. Cada fase traz o que foi entregue, os commits, o que ler, os comandos para ver as mudanças, perguntas de checagem e um exercício curto.

> Para as perguntas de boas práticas (origem, objetivo, modelo, critérios, escalabilidade, conclusão), veja [perguntas-chave.md](perguntas-chave.md).
>
> Este guia fica na branch `estudo`. O código novo vai para a `main` (pública) e é trazido para cá por cherry-pick; os documentos de estudo ficam só aqui. Para voltar à `main`: `git switch main`.

## Marcos (tags)

| Tag | Commit | Marca | Data |
|---|---|---|---|
| `base-rko` | `1b396ba` | Infraestrutura: RKO, instâncias, decoder, ferramentas, referência CP-SAT | 27/10 |
| `etapa5` | `2e23630` | Versão final da Etapa 5 (método exato) | 03/11 |
| `etapa6` | `b46f352` | Etapa 6: exato × metaheurística | 03/11 |
| `etapas5e6` | `9b30577` | Relatório consolidado com os gráficos | 04/11 |
| *(main)* | `22b5945` | Publicação: README, licença, docs, relatórios 1–4 | 02/12 |
| *(main)* | `63cd2a9` | Scripts da rodada do J60 completo (480 instâncias) | 02/12 |
| *(main)* | `7cc6ac6` | AG da Etapa 4 (`tools/ga_proprio.py`), calibração e rodada noturna | 02/12 |
| *(main)* | `1e600aa` | Resultados da rodada noturna: AG4 e J60 completo | 07/12 |
| *(main)* | `e756338` | README, metodologia e notas técnicas com o AG4 e o J60 completo | 07/12 |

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
- O que a Etapa 4 propôs que **não** foi feito, e por quê? (O AG próprio só foi implementado depois, na Fase 6.)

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

## Fase 6: AG da Etapa 4 e rodadas extras (`22b5945..main`, 02/12–07/12)

| Commit na `main` | Na `estudo` | O que fez |
|---|---|---|
| `63cd2a9` | `5e06d73` | Rodada do J60 completo: conjunto `j60_completo` (480 instâncias), opção `--first`, desvio em relação ao CPM e `stats_mh.py` com um só conjunto |
| `7cc6ac6` | `c7e8d3e` | **AG da Etapa 4** em `tools/ga_proprio.py`, calibração, `tools/rodada_ag4.sh` e comparação com GA, BRKGA e RKO |
| `1e600aa` | `ff14356` | Resultados da noite de 06–07/12: `results/ag4_20261207_*`, `results/mh_20261207_*` e as duas análises |
| `e756338` | `fef557a` | README, `metodologia.md` (seção 4) e `notas-tecnicas.md` atualizados |

**Por que esta fase existe.** O AG próprio da proposta nunca tinha sido implementado: o "GA" da Etapa 6 é o do framework RKO, com chaves aleatórias. Implementá-lo fecha a diferença entre proposta e implementação e permite testar uma pergunta nova: a **representação** (lista de atividades × chaves aleatórias) importa? Hartmann (1998), a referência da Etapa 4, concluiu que a lista de atividades funciona melhor.

**Da Etapa 4 para o código**

| Componente (Etapa 4) | Valor | Onde está |
|---|---|---|
| Lista de atividades decodificada pelo SSGS | — | `AG.evaluate` → `heuristics.ssgs` |
| População inicial: LFT, MTS, GRPW, maior duração + listas aleatórias | 50 (calibrada: 30) | `AG.run`, `AG.random_list` |
| Aptidão 1/(1+Cmax) | — | comparação direta por Cmax (mesma ordem) |
| Torneio | m = 3 | `AG.tournament` |
| Cruzamento de um ponto, dois filhos | pc = 0,9 | `AG.crossover` |
| Mutação por reinserção entre a última predecessora e a primeira sucessora | pm = 0,05 (calibrada: 0,10) | `AG.mutate` |
| Elitismo | 1 | `nxt = [elite]` em `AG.run` |
| FBI opcional no melhor de cada geração | — | `AG.fbi_on_best` (`--fbi melhor`) |
| Calibração: população {30, 50, 100} × pm {0,02; 0,05; 0,10} | 5.000 cronogramas | `calibrate` (`--calibrar`) |
| 10 execuções com sementes fixas | — | `one_run`: semente `<seed>-<instância>-<execução>` |

**Decisões onde a Etapa 4 não especifica**
- Paradas: só orçamento de cronogramas e ótimo conhecido. A Tabela 1 não dá valores para tempo máximo nem para gerações sem melhoria.
- O FBI conta como 1 cronograma, como no `Problem.h` do RKO. Se melhorar, o melhor indivíduo é trocado pela lista ordenada pelos inícios do cronograma justificado.
- Sem cruzamento (10% dos casos), os filhos são cópias dos pais.
- A calibração usa 3 instâncias J30 **fora** do experimento (`calibracao_j30` em `tools/experiments.py`), para não calibrar no conjunto de teste.
- O tempo gravado é de relógio, por execução; cada execução roda num único processo.

**Os três modos de FBI**, para comparar com o RKO nas mesmas condições:
- `melhor`: a versão da proposta (5.000 e 50.000 cronogramas).
- `todos`: FBI em todo cronograma, o mesmo decoder do RKO. Compara com `results/mh_20261103_0825_b50000`.
- `nenhum`: só SSGS. Compara com `results/mh_20261103_0828_b50000_semFBI`.

**Ler, nesta ordem**
1. A seção "Algoritmo Genético" da [Etapa 4](../relatorios/etapa4/etapa4-proposta-de-solucao.pdf) e a Tabela 1.
2. `tools/ga_proprio.py`: a docstring e depois a classe `AG` (`run`, `crossover`, `mutate`, `fbi_on_best`).
3. `tools/rodada_ag4.sh`: calibração → 4 rodadas → estatística.
4. `git show 7cc6ac6 -- tools/stats_mh.py`: como o AG4 entra na análise (`--methods` e várias pastas por lado).
5. `tools/rodada_j60_completo.sh`: a outra rodada da noite.

**Checagem**
- Por que o cruzamento de um ponto sempre gera uma lista topológica, sem reparo?
- Por que a mutação só pode reinserir a atividade entre a última predecessora e a primeira sucessora?
- Por que calibrar em instâncias fora do experimento?
- Por que comparar o AG4 com o RKO por número de cronogramas, e não por tempo? (Pista: Python × C++.)
- Com o mesmo decoder, o que muda na busca entre lista de atividades e chaves aleatórias?
- No J60 completo, o que significa o RPD nas 71 instâncias sem ótimo provado? Por que separar os resultados por RS?

**Exercício**
```bash
python3 tools/ga_proprio.py --first 2 --runs 2       # teste rápido: 5.000 cronogramas, FBI no melhor
python3 tools/ga_proprio.py --calibrar --runs 2      # calibração reduzida (~40 s)
```
Cada comando cria uma pasta `results/ag4_<data>_...`, cujo caminho aparece no fim da saída. Apague essas pastas depois, para não confundi-las com a rodada real.

**Resultados da noite de 06–07/12** (`results/analise_ag4.md` e `results/analise_j60_completo.md`)
- **Calibração:** venceu população 30 e pm 0,10. Como 0,10 é o maior valor da grade, uma mutação maior poderia ser ainda melhor.
- **AG4 × GA × BRKGA × RKO** (15 instâncias, 50.000 cronogramas):

  | RPD médio | GA | BRKGA | RKO | AG4 |
  |---|---|---|---|---|
  | J30 com FBI | 0,74% | 0,66% | 0,78% | **0,29%** |
  | J60 com FBI | 3,63% | 4,10% | 3,83% | **2,25%** |
  | J60 sem FBI | 9,09% | 10,39% | 9,59% | **3,55%** |

  Friedman com os 4 métodos: p = 0,007. Wilcoxon + Holm, AG4 × cada um: 0,018–0,024 sem FBI e 0,056–0,066 com FBI (no limite). Proposta fiel (5.000 cronogramas, FBI no melhor): 0,98% no J30 e 5,38% no J60.
- **Leitura:** o AG4 obteve os menores desvios, mas, com FBI, a diferença nos pares não é significativa (p = 0,056–0,066). A comparação o favorece: só ele foi calibrado, sua população inicial usa regras de prioridade (LFT, MTS, GRPW, LPT) e ele não gasta orçamento com conjunto de elite (22% no J30 e 43% no J60 para os outros três). Dentro das chaves aleatórias, o decoder continua pesando mais que a busca. O AG4 faz ~270 cronogramas/s (Python) contra ~90 mil/s do RKO.
- **J60 completo** (480 × 10, 50.000 cronogramas), com C\* = melhor solução conhecida (CP-SAT ou metaheurísticas): GA 0,57%, RKO 0,60%, BRKGA 0,62% com FBI; 2,07–2,37% sem FBI. Com 480 blocos tudo é significativo (p < 0,001), mas a diferença é pequena. RS 0,7 e 1,0: RPD 0%. Em 7 das 71 instâncias sem prova, as metaheurísticas acharam makespan menor que o do CP-SAT; contra o CP-SAT, o RPD ficaria negativo, por isso o C\* passou a ser a melhor solução conhecida.
- **Os resultados anteriores não mudaram:** as rodadas de 03/11 foram reaproveitadas como estão, e os números de GA, BRKGA e RKO na `analise_ag4.md` são os mesmos da Etapa 6.

---

## Ideias de experimento (nesta branch)

- **Qual metaheurística achou o melhor?** Registrar `omp_get_thread_num()` em `Problem.h`, no ponto em que uma melhoria é aceita, numa coluna `mh_best` (ou `POOL`, se vier da criação do pool). Em cerca de metade das execuções do J30, o melhor sai do pool, antes de qualquer metaheurística.
- **RKO como MIP start do Gurobi:** usar o makespan do RKO como horizonte H no J60. As janelas ficam mais estreitas, há menos binárias, e o Gurobi pode passar a fechar instâncias. É a extensão sugerida no consolidado.

Para salvar o que fizer aqui: `git add <arquivos> && git commit -m "..."`. Para levar algo para a `main` depois: `git switch main && git merge estudo`, ou `git cherry-pick <commit>` para só um commit.
