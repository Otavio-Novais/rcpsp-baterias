## Análise estatística das metaheurísticas

### Decoder com FBI

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|
| J60 | 0.55% / 3733/4800 | 0.60% / 3725/4800 | 0.58% / 3723/4800 | 0.000 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 11.74%, BRKGA 11.82%, RKO 11.78%.

Wilcoxon pareado por instância (480 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.000 → 0.000; RKO×BRKGA: 0.022 → 0.022; GA×BRKGA: 0.000 → 0.000

Cronogramas avaliados por segundo (9 threads): GA 73.226, BRKGA 79.038, RKO 70.146.

### Decoder sem FBI (só SSGS)

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|
| J60 | 2.04% / 3220/4800 | 2.34% / 3139/4800 | 2.10% / 3167/4800 | 0.000 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 13.75%, BRKGA 14.15%, RKO 13.80%.

Wilcoxon pareado por instância (480 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.001 → 0.001; RKO×BRKGA: 0.000 → 0.000; GA×BRKGA: 0.000 → 0.000

Cronogramas avaliados por segundo (9 threads): GA 361.049, BRKGA 371.226, RKO 367.003.

### Efeito do FBI (Mann-Whitney, todas as execuções)

| Método | J30 com / sem FBI | p | J60 com / sem FBI | p |
|---|---:|---:|---:|---:|
| GA | -- | -- | 0.55% / 2.04% | 0.0000 |
| BRKGA | -- | -- | 0.60% / 2.34% | 0.0000 |
| RKO | -- | -- | 0.58% / 2.10% | 0.0000 |
