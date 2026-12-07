## Análise estatística das metaheurísticas

C* = melhor solução conhecida (CP-SAT ou metaheurísticas). Um cronograma = uma chamada ao decodificador; com FBI, cada chamada faz várias passagens do SSGS, então o orçamento não equivale ao de Kolisch e Hartmann (2006).

### Decoder com FBI

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | AG4 RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|---:|
| J30 | 0.74% / 65/100 | 0.66% / 70/100 | 0.78% / 66/100 | 0.29% / 79/100 | 0.191 |
| J60 | 3.63% / 0/50 | 4.10% / 0/50 | 3.83% / 0/50 | 2.25% / 3/50 | 0.013 |
| Todas | 1.71% / 65/150 | 1.81% / 70/150 | 1.80% / 66/150 | 0.94% / 82/150 | 0.007 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 55.20%, BRKGA 55.38%, RKO 55.34%, AG4 54.03%.

Wilcoxon pareado por instância (15 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.401 → 1.000; RKO×BRKGA: 0.735 → 1.000; GA×BRKGA: 0.612 → 1.000; AG4×GA: 0.009 → 0.056; AG4×BRKGA: 0.017 → 0.066; AG4×RKO: 0.009 → 0.056

Cronogramas avaliados por segundo (9 threads): GA 90.463, BRKGA 94.658, RKO 89.513, AG4 267.
Passagens do SSGS por cronograma (média): GA 5.61, BRKGA 5.47, RKO 5.88.
Conjunto de elite: % do orçamento: GA 28.9%, BRKGA 28.9%, RKO 28.9%.

### Decoder sem FBI (só SSGS)

| Conjunto | GA RPD médio / no ótimo | BRKGA RPD médio / no ótimo | RKO RPD médio / no ótimo | AG4 RPD médio / no ótimo | Friedman p |
|---|---:|---:|---:|---:|---:|
| J30 | 1.85% / 47/100 | 2.07% / 41/100 | 1.84% / 48/100 | 0.50% / 72/100 | 0.096 |
| J60 | 9.09% / 0/50 | 10.39% / 0/50 | 9.59% / 0/50 | 3.55% / 9/50 | 0.005 |
| Todas | 4.26% / 47/150 | 4.84% / 41/150 | 4.43% / 48/150 | 1.52% / 81/150 | 0.001 |

Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: GA 58.87%, BRKGA 59.78%, RKO 59.08%, AG4 54.91%.

Wilcoxon pareado por instância (15 instâncias), p bruto → p ajustado (Holm): RKO×GA: 0.260 → 0.260; RKO×BRKGA: 0.050 → 0.100; GA×BRKGA: 0.006 → 0.024; AG4×GA: 0.005 → 0.024; AG4×BRKGA: 0.003 → 0.018; AG4×RKO: 0.005 → 0.024

Cronogramas avaliados por segundo (9 threads): GA 482.698, BRKGA 498.778, RKO 530.199, AG4 1.491.
Passagens do SSGS por cronograma (média): GA 1.02, BRKGA 1.00, RKO 1.03.
Conjunto de elite: % do orçamento: GA 28.9%, BRKGA 28.9%, RKO 28.9%.

### Efeito do FBI (Mann-Whitney, todas as execuções)

| Método | J30 com / sem FBI | p | J60 com / sem FBI | p |
|---|---:|---:|---:|---:|
| GA | 0.74% / 1.85% | 0.0003 | 3.63% / 9.09% | 0.0000 |
| BRKGA | 0.66% / 2.07% | 0.0000 | 4.10% / 10.39% | 0.0000 |
| RKO | 0.78% / 1.84% | 0.0007 | 3.83% / 9.59% | 0.0000 |
| AG4 | 0.29% / 0.50% | 0.2395 | 2.25% / 3.55% | 0.0006 |
