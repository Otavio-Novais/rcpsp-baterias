# Perguntas-chave do projeto (boas práticas)

Respostas às perguntas de boas práticas, para a apresentação e o artigo. Cada uma traz a **fala curta**, a **evidência** (números copiados das fontes) e a **fonte**. Onde o material não responde por completo, isso está marcado. Os números citados vêm do [relatório consolidado](../relatorios/etapas5e6/etapas5e6-consolidado.pdf) e de [metodologia.md](metodologia.md).

| # | Pergunta | Cobertura |
|---|---|---|
| 1 | De onde tiramos a ideia e por que a escolhemos? | ⚠️ motivação documentada; **origem da ideia não registrada** |
| 2 | Qual o objetivo do projeto? | ✅ |
| 3 | Variável de decisão, função objetivo, restrições | ✅ |
| 4 | Critérios de decisão | ✅ |
| 5 | É escalável? Uma empresa poderia aplicar? | ⚠️ escala computacional com evidência; aplicação real só argumentada |
| 6 | Conclusão e próximos passos | ✅ |

---

## 1. De onde tiramos a ideia e por que a escolhemos?

**Fala:** a demanda por veículos elétricos torna a produção de baterias um gargalo industrial. Essa produção é uma cadeia de operações com ordem obrigatória, disputando máquinas e câmaras limitadas. É exatamente a estrutura de um RCPSP, um problema clássico da Pesquisa Operacional, com modelos e instâncias de referência bem estabelecidos.

**Evidência**
- Operações interdependentes: mistura, revestimento e secagem, calandragem e corte, montagem, formação, envelhecimento e testes ([Etapa 1](../relatorios/etapa1/etapa1-descricao-do-problema.pdf)).
- O gargalo está no acabamento. As operações mecânicas levam minutos, mas a formação exige de 12 a 24 h e o *aging* ocupa câmaras por dias ou semanas. Essas estações são recursos renováveis disputados entre lotes ([Etapa 2](../relatorios/etapa2/etapa2-revisao-bibliografica.pdf), seção 1).
- Um sequenciamento ruim gera máquinas caras ociosas e estoque em processo, e por isso o makespan é o objetivo central (Etapa 2).
- Por que instâncias PSPLIB, e não dados de fábrica: não há dados operacionais disponíveis. Instâncias de referência permitem experimentos reprodutíveis e têm ótimo conhecido para comparar ([Etapa 3](../relatorios/etapa3/etapa3-apresentacao-dos-dados.pdf)).

**⚠️ Falta:** de onde a ideia veio (um artigo, uma empresa, uma sugestão do professor, interesse do grupo?). Isso não está escrito em nenhum relatório. → *preencher:* ______

## 2. Qual o objetivo do projeto?

**Fala:** gerar um cronograma para a produção de um lote de baterias que **minimize o makespan**, respeitando as precedências e a capacidade dos recursos. E comparar duas formas de resolver o problema: um método exato e uma metaheurística.

**Evidência:** o consolidado (§1) organiza a comparação em três perguntas:
1. Até que tamanho o método exato entrega o ótimo com prova, e por que falha?
2. Quanto se ganha, em tempo e qualidade, trocando o exato pelo aproximado?
3. Na metaheurística, o que mais importa: a estratégia de busca ou o decodificador?

**Fontes:** [Etapa 1](../relatorios/etapa1/etapa1-descricao-do-problema.pdf) (Tabela 1, escopo) e o [consolidado](../relatorios/etapas5e6/etapas5e6-consolidado.pdf), §1.

## 3. Variável de decisão, função objetivo e restrições

**Fala:** formulação tempo-indexada de Pritsker (1969). A decisão é **quando cada atividade começa**.

**Notação** ([Etapa 4](../relatorios/etapa4/etapa4-proposta-de-solucao.pdf)): $`J`$ são as atividades (1 e $`n`$ são fictícias, de início e fim); $`K`$, os recursos, com capacidade $`R_k`$; $`p_j`$, a duração; $`r_{jk}`$, a demanda; $`P_j`$, as predecessoras imediatas; $`H`$, o horizonte.

**Variável de decisão:** $`x_{jt} = 1`$ se a atividade $`j`$ começa no período $`t`$; 0 caso contrário.

**Função objetivo**, o makespan, que é o início da atividade fictícia final:

```math
\min Z = \sum_{t} t \cdot x_{nt}
```

**Restrições:**

```math
\begin{aligned}
&\textstyle\sum_{t} x_{jt} = 1 && \forall j \in J && \text{(cada atividade começa uma vez)}\\
&\textstyle\sum_{t} t\,x_{jt} \;\ge\; \sum_{t} t\,x_{it} + p_i && \forall j,\ \forall i \in P_j && \text{(precedência)}\\
&\textstyle\sum_{j} r_{jk} \sum_{t=\tau-p_j+1}^{\tau} x_{jt} \;\le\; R_k && \forall k,\ \forall \tau && \text{(capacidade em cada período)}\\
&x_{jt} \in \{0,1\}
\end{aligned}
```

**O que mudou na implementação** (consolidado §2, `ampl/rcpsp.mod`). Os três refinamentos mantêm as soluções ótimas:
- **Precedência desagregada**: $`\sum_{s \le t} x_{js} \le \sum_{s \le t - p_i} x_{is}`$ para cada arco e período. Dá limitantes mais fortes no branch-and-bound.
- **Horizonte e janelas:** $`H`$ é o melhor makespan do SSGS com 7 regras de prioridade + FBI, e $`x_{jt}`$ só existe em $`[ES_j, LS_j]`$.
- **Solução inicial (MIP start):** o cronograma heurístico é dado ao solver.

**Na metaheurística**, a decisão é codificada de outra forma. Um **vetor de chaves aleatórias** (uma por atividade) vira uma lista de prioridade topológica. O SSGS transforma a lista num cronograma sempre factível, e o FBI melhora esse cronograma. Não há restrições explícitas: a factibilidade vem da construção ([notas-tecnicas.md](notas-tecnicas.md), "O decoder do RCPSP").

## 4. Critérios de decisão

**Fala:** os métodos são comparados em **qualidade** (RPD, o desvio percentual em relação ao ótimo) e **tempo**. Um método é preferido se não for pior em nenhum dos dois. A prova de otimalidade é uma vantagem à parte, que só o exato oferece. Entre metaheurísticas, a decisão é por teste estatístico (Friedman; Wilcoxon com correção de Holm; α = 0,05).

```math
\mathrm{RPD} = 100\,\frac{C_{\max} - C^*}{C^*}
\qquad
\mathrm{Gap} = 100\,\frac{UB - LB}{UB}
```

**Fonte:** [metodologia.md](metodologia.md), §1 e §2: todas as fórmulas, a agregação e os testes, cada um com o arquivo de código correspondente.

## 5. É escalável? Uma empresa poderia aplicar?

**Escala computacional: há evidência.**

| | J30 (30 atividades) | J60 (60 atividades) |
|---|---|---|
| Binárias do modelo | 480–2.300 | 2.700–4.900 |
| Gurobi, 600 s | 7/10 ótimos provados; RPD 0,30% | 0/5 provados; RPD 5,23%; gap de 6,2% a 15,7% |
| RKO | RPD 0,28% em 2,6 s | RPD 1,00% em 23,6 s |

O número de variáveis acompanha *atividades × horizonte*. No J60, o exato passa a errar até nas soluções: em j6041_7, chega a 11,4% acima do ótimo. A vantagem da metaheurística cresce com o tamanho (consolidado, §3–4).

**Fala:** o método exato não escala. Ele serve para certificar o ótimo em casos pequenos. A metaheurística escala e entrega soluções a 1% do ótimo em segundos, que é o que uma empresa precisaria para reprogramar a produção no dia a dia.

**Aplicação numa empresa: só argumentação, sem experimento.**
- **O que se transfere:** o decoder só precisa de durações, precedências, demandas e capacidades, dados que uma fábrica tem. O framework RKO não depende do problema.
- **Ressalvas, que o escopo da [Etapa 1](../relatorios/etapa1/etapa1-descricao-do-problema.pdf) já declara:**
  - durações determinísticas;
  - um único lote;
  - sem falhas de máquina, tempos de transporte ou incerteza de demanda.
- **Ressalvas dos experimentos** (consolidado, "Limitações"):
  - só 15 instâncias, todas de recurso escasso;
  - sem J90 nem J120;
  - parâmetros sem calibração;
  - tempos medidos numa só máquina.
- **Ponto específico das baterias:** as durações vão de minutos (operações mecânicas) a semanas (*aging*). No modelo tempo-indexado, a unidade de tempo define o horizonte $`H`$, e portanto o número de binárias. Isso reforça a metaheurística como o caminho prático.

**⚠️ Resposta honesta:** "sim, com ressalvas". A estratégia (RKO + decoder) é aplicável e escala, mas não foi testada com dados reais nem com as extensões que uma fábrica exigiria.

## 6. Conclusão e próximos passos

**Conclusões** (consolidado, §7):
- **J30:** o exato prova o ótimo em 7 de 10 instâncias, em minutos. Quando falha, a solução é boa e o que falta é a prova.
- **J60:** o exato não prova nenhum ótimo em 600 s (RPD médio de 5,2%). O RKO obtém 1,0% em 24 s.
- **Metaheurística:** com o mesmo decodificador, GA, BRKGA e RKO são equivalentes. O que decide a qualidade é o **FBI** no decodificador: no J60, o RPD cai de 9–10% para cerca de 4% com 50.000 cronogramas.
- **Os dois métodos são complementares:** o RKO para boas soluções rápidas, o exato para certificar o ótimo em instâncias pequenas.

**Próximos passos** (reunidos das fontes):
1. **Combinar os métodos:** usar a solução do RKO como horizonte $`H`$ e solução inicial do Gurobi. Isso estreita as janelas, reduz as binárias e pode tornar o J60 tratável (consolidado, §7).
2. **Instâncias maiores:** J90 e J120, além das fáceis ($`RS \ge 0{,}7`$) (limitações).
3. **Calibrar os parâmetros** para o orçamento de 50.000 cronogramas (limitações).
4. **Descobrir qual metaheurística encontra o melhor:** em cerca de metade das execuções do J30, o melhor sai do pool inicial ([guia-de-estudo.md](guia-de-estudo.md), "Ideias de experimento").
5. **Aproximar da fábrica:** durações estocásticas, vários lotes, falhas de máquina e dados reais (escopo da Etapa 1).

---

## Checklist do que preencher

- [ ] **Pergunta 1:** de onde veio a ideia do tema.
- [ ] **Pergunta 5:** o grupo concorda com o "sim, com ressalvas"? Se houver contato com alguma empresa ou dado real, é aqui que entra.
- [ ] Declarar no artigo o α = 0,05 e a parada ao atingir o ótimo ([metodologia.md](metodologia.md)).
