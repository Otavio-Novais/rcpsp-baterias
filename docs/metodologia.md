# Metodologia: critério de decisão, fórmulas e desvios da proposta

Este documento reúne, num só lugar, como os métodos são comparados e as fórmulas de cada medida, com a origem de cada uma no código. Também registra o que mudou entre a proposta da [Etapa 4](../relatorios/etapa4/etapa4-proposta-de-solucao.pdf) e o que foi implementado. Detalhes de implementação estão em [notas-tecnicas.md](notas-tecnicas.md); os resultados, em [relatório consolidado das Etapas 5 e 6](../relatorios/etapas5e6/etapas5e6-consolidado.pdf).

## 1. Critério de decisão

A Etapa 4 definiu a comparação por **makespan, tempo computacional e desvio em relação ao ótimo**. Nos relatórios das Etapas 5 e 6, isso foi aplicado em três níveis.

**Exato × aproximado: dominância no plano qualidade × tempo.** Para cada conjunto (J30, J60), cada método vira um ponto (RPD médio, tempo médio por execução), como na Fig. 2. Um método é preferido se não for pior em nenhum dos dois eixos e for melhor em pelo menos um. Sem dominância, o resultado é um compromisso e é descrito como tal. A **prova de otimalidade** (nº de ótimos provados e gap) é um critério à parte, que só o método exato atende.

| Conjunto | Gurobi 600 s | RKO por tempo | RKO 50.000 cronogramas | Leitura |
|---|---|---|---|---|
| J30 | 0,30% · 259 s | 0,28% · 2,6 s | 0,78% · 0,17 s | RKO por tempo domina; o Gurobi prova 7/10 |
| J60 | 5,23% · 600 s | 1,00% · 23,6 s | 3,83% · 0,81 s | as duas versões do RKO dominam o Gurobi |

**Entre metaheurísticas (mesmo decoder): teste estatístico, α = 0,05.** O teste de Friedman compara GA, BRKGA e RKO. Os pares (Wilcoxon com correção de Holm) só são interpretados quando o Friedman rejeita H₀. Nos relatórios, o α = 0,05 foi usado sem ser declarado (p = 0,035 foi lido como significativo; p = 0,27, não): **declarar no artigo**.

**Efeito do decoder: FBI × sem FBI.** O teste de Mann-Whitney é aplicado por método e por conjunto, ao mesmo α.

## 2. Notação e fórmulas

- $`I`$: instâncias de um conjunto (J30: 10; J60: 5); $`R = 10`$ execuções por instância.
- $`C_{ir}`$: makespan da execução $`r`$ na instância $`i`$.
- $`C^*_i`$: ótimo de referência, provado pelo CP-SAT (`results/reference_*.csv`).

### Qualidade (Etapa 4)

```math
\mathrm{RPD}_{ir} = 100\,\frac{C_{ir} - C^*_i}{C^*_i}
\qquad
\mathrm{RPD}^{\text{melhor}}_i = 100\,\frac{\min_r C_{ir} - C^*_i}{C^*_i}
\qquad
\mathrm{RPD}^{\text{médio}}_i = 100\,\frac{\bar C_i - C^*_i}{C^*_i},\quad \bar C_i = \frac{1}{R}\sum_{r=1}^{R} C_{ir}
```

```math
\sigma_i = \sqrt{\frac{1}{R-1}\sum_{r=1}^{R}\left(C_{ir} - \bar C_i\right)^2}
```

Como o RPD é linear em $`C_{ir}`$, $`\mathrm{RPD}^{\text{médio}}_i`$ também é a média dos $`\mathrm{RPD}_{ir}`$. Os três valores estão em `results/mh_*/summary.csv`, nas colunas `rpd_best`, `rpd_mean` e `cmax_sd` (`tools/experiments.py`, função `summary`; σ via `statistics.stdev`, com divisor $`R-1`$). Os relatórios 5 e 6 mostram só o RPD médio.

**Agregação por conjunto** (tabelas, figuras e `tools/stats_mh.py`): média simples das instâncias, cada uma com peso igual.

```math
\overline{\mathrm{RPD}} = \frac{1}{|I|}\sum_{i \in I}\mathrm{RPD}^{\text{médio}}_i
```

**Acertos** (coluna "no ótimo" em `results/analise_metaheuristicas*.md`): $`\#\{(i,r) : C_{ir} = C^*_i\}`$, de um total de $`R\,|I|`$.

No **método exato**, há uma execução por instância: $`\mathrm{RPD}_i = 100\,(C^{\text{Gurobi}}_i - C^*_i)/C^*_i`$.

### Prova de otimalidade (método exato)

```math
\mathrm{Gap}_i = 100\,\frac{UB_i - LB_i}{UB_i}
```

$`UB_i`$ é o makespan da melhor solução inteira; $`LB_i`$ é o limitante inferior do solver (`bestbound`). É a mesma convenção do `MIPGap` do Gurobi, relativa à solução incumbente. Coluna `gap_pct` de `results/exact_*.csv`, calculada em `ampl/run_exact.py:101`. Gap = 0 equivale a ótimo provado.

### Tempo e esforço

| Medida | Definição | Coluna |
|---|---|---|
| Tempo por execução | tempo total da execução (metaheurísticas) ou do solve (Gurobi, teto de 600 s) | `time_total` / `time_s` |
| Tempo até o melhor | instante em que a melhor solução da execução foi encontrada | `time_to_best` |
| Cronogramas até o melhor | decodificações até a melhor solução, somadas entre as 9 threads | `schedules_to_best` |

Com `RCPSP_STOP_AT_TARGET` (padrão), a execução termina ao atingir $`C^*_i`$. O "tempo até o melhor" passa então a ser **tempo até o ótimo** (*time-to-target*): declarar no artigo.

### Testes estatísticos (`tools/stats_mh.py`, SciPy, bilaterais)

| Teste | Pergunta | Dados | Implementação |
|---|---|---|---|
| Friedman | GA, BRKGA e RKO diferem? | $`\mathrm{RPD}^{\text{médio}}_i`$; blocos = instâncias ($`n`$ = 10, 5 ou 15), $`k = 3`$ tratamentos | `stats.friedmanchisquare` |
| Wilcoxon pareado | qual par difere? | $`\mathrm{RPD}^{\text{médio}}_i`$ das 15 instâncias, pareado por instância | `stats.wilcoxon` |
| Holm | controle do erro nas 3 comparações | os 3 p do Wilcoxon | `holm()`, linha 43 |
| Mann-Whitney | o FBI muda o RPD? | todos os $`\mathrm{RPD}_{ir}`$ com e sem FBI (100 no J30, 50 no J60); amostras independentes | `stats.mannwhitneyu` |

Estatística de Friedman, sem correção de empates (o SciPy aplica a correção), com $`R_j`$ = soma dos postos do método $`j`$ nas $`n`$ instâncias:

```math
\chi^2_F = \frac{12}{n\,k\,(k+1)}\sum_{j=1}^{k} R_j^2 - 3\,n\,(k+1)
```

Correção de Holm para $`m = 3`$ comparações, com os p ordenados $`p_{(1)} \le \dots \le p_{(m)}`$:

```math
\tilde p_{(j)} = \max_{l \le j}\ \min\!\left(1,\ (m - l + 1)\,p_{(l)}\right)
```

O script calcula o Wilcoxon para todos os pares; a leitura só vale quando o Friedman rejeita H₀. Nos resultados, isso só acontece num cenário: sem FBI, com 50.000 cronogramas (`results/analise_metaheuristicas_b50000.md`). Ali, o Friedman dá p = 0,035 em todas as instâncias e p = 0,041 no J60, e o par GA × BRKGA tem p ajustado = 0,018 (0,02 no texto). Sem FBI e com parada por tempo, dois Wilcoxon brutos ficam abaixo de 0,05 (0,043 e 0,046). Mas o Friedman não rejeita (p = 0,12), e o Holm leva esses p a 0,128: não há diferença.

## 3. Proposta (Etapa 4) × implementação

| Aspecto | Proposto na Etapa 4 | Implementado | Motivo / onde está |
|---|---|---|---|
| Metaheurística | AG próprio: lista de atividades, torneio, cruzamento de um ponto, mutação por reinserção | RKO (9 metaheurísticas em paralelo); GA e BRKGA do mesmo framework como referência; todos com chaves aleatórias | O decoder (chaves → lista topológica → SSGS) mantém a representação por lista, e a comparação passa a medir a estratégia de busca com representação fixa (notas técnicas). O grupo começou pelo AG próprio e, por sugestão do professor, passou a aplicar outras estratégias. O RKO foi escolhido por ser um framework publicado e pronto (só faltava o decoder) e por permitir comparar as buscas com o mesmo decoder ([perguntas-chave.md](perguntas-chave.md), pergunta 1). |
| Avaliação | aptidão $`f = 1/(1 + C_{\max})`$ | minimiza $`C_{\max}`$ diretamente (`Problem.h` retorna `cmax`) | Ordenação equivalente; o RKO trabalha com minimização |
| FBI | opcional, só no melhor de cada geração | dentro do decoder, em toda decodificação (até 5 iterações, `RCPSP_FBI_MAXIT`) | Efeito medido com `--fbi 0`; é o fator de maior efeito |
| Parada | 5.000 cronogramas | 50.000 cronogramas **e**, em outra rodada, tempo (10 s J30 / 30 s J60); ambas param ao atingir $`C^*`$ | A criação do pool do RKO gasta ~10,8 mil (J30) e ~21,6 mil (J60) cronogramas, o que torna 5.000 inviável; 50.000 é um dos orçamentos de Kolisch & Hartmann (2006) |
| Parâmetros | calibrar população {30, 50, 100} e mutação {0,02; 0,05; 0,10} | padrões do framework, sem calibração | Registrado como limitação no relatório consolidado |
| Sementes | fixas, para reprodutibilidade | relógio; 9 threads, execuções não determinísticas | Reporta-se média, σ e nº de execuções |
| Solver | CPLEX ou Gurobi | Gurobi 13.0.3, 600 s | — |
| Precedência | agregada, restrição (3) | desagregada (Christofides et al.); a agregada fica em `--form A` | Mesmo conjunto de soluções e limitante inferior mais forte no B&B (validação no HiGHS) |
| Horizonte e janelas | H pelo SSGS com regras de prioridade; janelas [ES, LS] opcionais | 7 regras + FBI; janelas adotadas; MIP start com o cronograma heurístico | 500–2.300 binárias no J30, em vez de ~5.000 |
| Referência $`C^*`$ | ótimo do solver, ou valor da PSPLIB | CP-SAT com ótimo provado | Conferir com `j30opt.sm` / `j60hrs.sm` antes do artigo |
| Instâncias | 10 J30; J60/J90 condicional | 10 J30 (RS 0,2 ou 0,5) + 5 J60 (RS 0,2); J90 não | Com RS ≥ 0,7, o ótimo coincide com o limitante trivial e os métodos não se diferenciam |
| Nome da instância de exemplo | j30_17 | j301_1 | `j30_17.bas` é a base geradora; o arquivo é `j301_1.sm` |
| Métricas reportadas | RPD melhor, RPD médio, σ | relatórios: RPD médio; os três em `summary.csv` | Incluir RPD melhor e σ no artigo, se couber |
