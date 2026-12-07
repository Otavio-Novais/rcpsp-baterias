## Análise estatística das metaheurísticas

C* = melhor solução conhecida (CP-SAT ou metaheurísticas). Um cronograma = uma chamada ao decodificador; com FBI, cada chamada faz várias passagens do SSGS, então o orçamento não equivale ao de Kolisch e Hartmann (2006).

Em 7 instância(s) as metaheurísticas acharam makespan menor que o do CP-SAT, e esse passa a ser o C*: J60_13_2.dzn (112 → 111), J60_13_3.dzn (93 → 92), J60_13_6.dzn (99 → 98), J60_29_1.dzn (108 → 107), J60_29_4.dzn (142 → 140), J60_45_10.dzn (121 → 118), J60_45_9.dzn (133 → 129).

### Decoder com FBI

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|
| J60 | 0.57% / 3718/4800 | 0.62% / 3706/4800 | 0.60% / 3709/4800 | 0.000 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 11.74%, BRKGA 11.82%, RKO 11.78%.

Wilcoxon pareado por instância (480 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.000 → 0.000; RKO×BRKGA: 0.022 → 0.022; GA×BRKGA: 0.000 → 0.000

Cronogramas avaliados por segundo (9 threads): GA 73.226, BRKGA 79.038, RKO 70.146.
Passagens do SSGS por cronograma (média): GA 5.16, BRKGA 4.99, RKO 5.36.
Conjunto de elite: % do orçamento: GA 43.3%, BRKGA 43.3%, RKO 43.3%.

### Decoder sem FBI (só SSGS)

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|
| J60 | 2.07% / 3220/4800 | 2.37% / 3139/4800 | 2.13% / 3167/4800 | 0.000 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 13.75%, BRKGA 14.15%, RKO 13.80%.

Wilcoxon pareado por instância (480 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.001 → 0.001; RKO×BRKGA: 0.000 → 0.000; GA×BRKGA: 0.000 → 0.000

Cronogramas avaliados por segundo (9 threads): GA 361.049, BRKGA 371.226, RKO 367.003.
Passagens do SSGS por cronograma (média): GA 1.02, BRKGA 1.00, RKO 1.03.
Conjunto de elite: % do orçamento: GA 43.3%, BRKGA 43.3%, RKO 43.3%.

### Efeito do FBI (Mann-Whitney, todas as execuções)

| Método | J30 com / sem FBI | p | J60 com / sem FBI | p |
|---|---:|---:|---:|---:|
| GA | -- | -- | 0.57% / 2.07% | 0.0000 |
| BRKGA | -- | -- | 0.62% / 2.37% | 0.0000 |
| RKO | -- | -- | 0.60% / 2.13% | 0.0000 |
