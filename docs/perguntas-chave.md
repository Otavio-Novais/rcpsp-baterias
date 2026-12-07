# Perguntas-chave do projeto (boas práticas)

Respostas às perguntas de boas práticas, para a apresentação e o artigo. Cada uma traz a **fala curta**, a **evidência** (números copiados das fontes) e a **fonte**. Onde o material não responde por completo, isso está marcado. Os números citados vêm do [relatório consolidado](../relatorios/etapas5e6/etapas5e6-consolidado.pdf) e de [metodologia.md](metodologia.md).

| # | Pergunta | Cobertura |
|---|---|---|
| 1 | De onde tiramos a ideia e por que a escolhemos? | ✅ artigo do SBPO 2025, por sugestão do professor |
| 2 | Qual o objetivo do projeto? | ✅ |
| 3 | Variável de decisão, função objetivo, restrições | ✅ |
| 4 | Critérios de decisão | ✅ |
| 5 | É escalável? Uma empresa poderia aplicar? | ⚠️ promissor, mas não validado: escala computacional com evidência; aplicação real não testada |
| 6 | Conclusão e próximos passos | ✅ |

---

## 1. De onde tiramos a ideia e por que a escolhemos?

**Fala:** a demanda por veículos elétricos torna a produção de baterias um gargalo industrial. Essa produção é uma cadeia de operações com ordem obrigatória, disputando máquinas e câmaras limitadas. É exatamente a estrutura de um RCPSP, um problema clássico da Pesquisa Operacional, com modelos e instâncias de referência bem estabelecidos.

**Evidência**
- Operações interdependentes: mistura, revestimento e secagem, calandragem e corte, montagem, formação, envelhecimento e testes ([Etapa 1](../relatorios/etapa1/etapa1-descricao-do-problema.pdf)).
- O gargalo está no acabamento. As operações mecânicas levam minutos, mas a formação exige de 12 a 24 h e o *aging* ocupa câmaras por dias ou semanas. Essas estações são recursos renováveis disputados entre lotes ([Etapa 2](../relatorios/etapa2/etapa2-revisao-bibliografica.pdf), seção 1).
- Um sequenciamento ruim gera máquinas caras ociosas e estoque em processo, e por isso o makespan é o objetivo central (Etapa 2).
- Por que instâncias PSPLIB, e não dados de fábrica: não há dados operacionais disponíveis. Instâncias de referência permitem experimentos reprodutíveis e têm ótimo conhecido para comparar ([Etapa 3](../relatorios/etapa3/etapa3-apresentacao-dos-dados.pdf)).

**Origem da ideia.** O professor sugeriu que os grupos se inspirassem em artigos do SBPO 2025. O artigo escolhido foi:

> Vieira, C. S.; Braga, L. F. C.; Guimarães, M. J. P.; Mendes, O. D.; Santos, T. C. R. *Problema de sequenciamento em projetos com restrição de recursos aplicado à produção de baterias para veículos elétricos.* Anais do LVII SBPO, 2025. DOI: [10.59254/sbpo-2025-212682](https://doi.org/10.59254/sbpo-2025-212682).

O artigo modela o mesmo problema como PLIM, resolve com MPL e GLPK, compara dois cenários produtivos e apresenta os cronogramas em diagramas de Gantt. Este projeto parte do mesmo tema e o leva adiante em três direções:

| | Artigo de referência (SBPO 2025) | Este projeto |
|---|---|---|
| Dados | dois cenários produtivos | 15 instâncias de referência PSPLIB (J30 e J60), com ótimo conhecido |
| Método exato | PLIM (MPL + GLPK) | PLIM tempo-indexado reforçado (precedência desagregada, janelas, MIP start) no Gurobi |
| Método aproximado | — | RKO, GA e BRKGA com decoder SSGS + FBI; depois, o AG próprio da proposta (lista de atividades, `tools/ga_proprio.py`) |
| Análise | comparação entre os cenários | qualidade × tempo, testes estatísticos e o efeito do tamanho da instância |

**Por que essa estratégia de solução.** O grupo começou pelo AG próprio da proposta (Etapa 4). Por sugestão do professor, passou a aplicar outras estratégias (RKO e BRKGA). A escolha do RKO como base teve dois motivos:
- é um framework publicado (Chaves et al., *Journal of Heuristics*, 2025), com código aberto e nove metaheurísticas prontas: só foi preciso escrever o decoder do RCPSP;
- como todas as metaheurísticas usam a mesma representação e o mesmo decoder, dá para comparar GA × BRKGA × RKO isolando o efeito da estratégia de busca.

Esse desenho levou ao resultado de que o decoder (FBI) pesa mais do que a estratégia de busca.

**E o AG próprio?** Foi implementado depois (07/12), fiel à Etapa 4 e calibrado como a proposta previa (venceu população 30 e mutação 0,10). Com o mesmo orçamento de 50.000 cronogramas, ele obteve os menores desvios: RPD 0,29% no J30 e 2,25% no J60 com FBI, contra 0,66–0,78% e 3,6–4,1% de GA, BRKGA e RKO ([`results/analise_ag4.md`](../results/analise_ag4.md)). Mas, com FBI, a diferença nos pares não é significativa (Wilcoxon com Holm, p = 0,056–0,066), e a comparação o favorece em três pontos: só ele foi calibrado; sua população inicial usa regras de prioridade (LFT, MTS, GRPW, LPT); e ele não gasta orçamento com conjunto de elite, que consome 22% (J30) e 43% (J60) dos 50.000 cronogramas dos outros três. O RKO continua o método principal por ser rápido (C++, ~90 mil cronogramas/s, contra ~270/s do AG em Python) e por ter vindo antes no projeto.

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

**O que são os 50.000 cronogramas?** São chamadas ao decodificador: cada uma conta 1, com ou sem FBI. Com FBI, cada chamada faz em média de 5 a 6 passagens do SSGS, o que dá, em média, de 264 mil a 337 mil passagens nas execuções que esgotam o orçamento. O conjunto de elite consome 22% do orçamento no J30 e 43% no J60, em GA, BRKGA e RKO. Por isso o orçamento não equivale ao de Kolisch e Hartmann (2006), que contam cada passagem do SSGS ([notas-tecnicas.md](notas-tecnicas.md), "O que conta como um cronograma").

## 5. É escalável? Uma empresa poderia aplicar?

**Escala computacional: há evidência.**

| | J30 (30 atividades) | J60 (60 atividades) |
|---|---|---|
| Binárias do modelo | 480–2.300 | 2.700–4.900 |
| Gurobi, 600 s | 7/10 ótimos provados; RPD 0,30% | 0/5 provados; RPD 5,23%; gap de 6,2% a 15,7% |
| RKO | RPD 0,28% em 2,6 s | RPD 1,00% em 23,6 s |

O número de variáveis acompanha *atividades × horizonte*. No J60, o exato passa a errar até nas soluções: em j6041_7, chega a 11,4% acima do ótimo. A vantagem da metaheurística cresce com o tamanho (consolidado, §3–4).

**Por que "≈100× mais rápido" e não 25×?** Os 2,6 s do RKO no J30 são uma média com parada ao atingir o ótimo conhecido, informação que o Gurobi não tem. Sem essa parada, o RKO usaria os 10 s inteiros, e a vantagem sobre os 259,3 s do Gurobi seria de ≈25×. O número honesto é a faixa: de ≈25× a ≈100×.

**Fala:** nos testes, o método exato perde força rapidamente com o tamanho, e a metaheurística mantém a qualidade. Isso é promissor para uma aplicação, mas foi medido em instâncias de referência, não numa fábrica.

**Aplicação numa empresa: não validada.** Os pontos abaixo são argumentos, não resultados.
- **O que, em princípio, se transferiria:** o decoder só precisa de durações, precedências, demandas e capacidades. Mas os dados reais de uma linha de baterias não foram levantados, e o modelo não foi confrontado com eles.
- **Ressalvas, que o escopo da [Etapa 1](../relatorios/etapa1/etapa1-descricao-do-problema.pdf) já declara:**
  - durações determinísticas;
  - um único lote;
  - sem falhas de máquina, tempos de transporte ou incerteza de demanda.
- **Ressalvas dos experimentos** (consolidado, "Limitações"):
  - só 15 instâncias no método exato, todas de recurso escasso (as metaheurísticas rodaram também nas 480 do J60);
  - sem J90 nem J120;
  - RKO, GA e BRKGA sem calibração (só o AG próprio foi calibrado);
  - tempos medidos numa só máquina.
- **Ponto específico das baterias:** as durações vão de minutos (operações mecânicas) a semanas (*aging*). No modelo tempo-indexado, a unidade de tempo define o horizonte $`H`$, e portanto o número de binárias. Não testamos instâncias com essa característica.

**⚠️ Resposta:** promissor, mas não validado. Os resultados indicam que a estratégia RKO + decoder escala melhor que o método exato em instâncias de referência. Para afirmar que uma empresa poderia aplicá-la, faltam três coisas: dados reais de produção, instâncias maiores (J90/J120) e as extensões que uma fábrica exige (vários lotes, incerteza, falhas).

## 6. Conclusão e próximos passos

**Conclusões** (consolidado, §7):
- **J30:** o exato prova o ótimo em 7 de 10 instâncias, em minutos. Quando falha, a solução é boa e o que falta é a prova.
- **J60:** o exato não prova nenhum ótimo em 600 s (RPD médio de 5,2%). O RKO obtém 1,0% em 24 s.
- **Metaheurística:** com o mesmo decodificador, GA, BRKGA e RKO são equivalentes. O que decide a qualidade é o **FBI** no decodificador. Pelo critério por tempo, que não tem viés, o RPD no J60 cai de 1,7–2,1% para 0,9–1,0% (p < 0,01). Com orçamento fixo, a queda é de 9–10% para ~4%, mas essa comparação favorece o FBI, que faz 5 a 6 passagens do SSGS por chamada.
- **Representação:** o AG da proposta, com lista de atividades, tem os menores desvios com o mesmo orçamento, numa comparação que o favorece (calibração, população inicial por regras de prioridade, sem conjunto de elite); com FBI, a diferença não é significativa (Hartmann, 1998).
- **J60 completo:** nas 480 instâncias, com C\* = melhor solução conhecida (CP-SAT ou metaheurísticas), GA, RKO e BRKGA ficam a 0,57%, 0,60% e 0,62% com FBI (2,1–2,4% sem); a diferença é significativa, mas pequena ([`results/analise_j60_completo.md`](../results/analise_j60_completo.md)).
- **Os dois métodos são complementares:** o RKO para boas soluções rápidas, o exato para certificar o ótimo em instâncias pequenas.

**Próximos passos** (reunidos das fontes):
1. **Combinar os métodos:** usar a solução do RKO como horizonte $`H`$ e solução inicial do Gurobi. Isso estreita as janelas, reduz as binárias e pode tornar o J60 tratável (consolidado, §7).
2. **Instâncias maiores:** J90 e J120 (o J60 completo, com as fáceis de $`RS \ge 0{,}7`$, já foi feito).
3. **Calibrar o RKO** para o orçamento de 50.000 cronogramas e **reescrever o AG próprio em C++**, para comparar também em tempo.
4. **Descobrir qual metaheurística encontra o melhor:** em cerca de metade das execuções do J30, o melhor sai do pool inicial ([guia-de-estudo.md](guia-de-estudo.md), "Ideias de experimento").
5. **Aproximar da fábrica:** durações estocásticas, vários lotes, falhas de máquina e dados reais (escopo da Etapa 1).

---

## Checklist

- [x] **Pergunta 1:** origem da ideia (artigo do SBPO 2025, sugerido pelo professor) e motivo da troca do AG próprio pelo RKO.
- [x] **Pergunta 5:** resposta ajustada para "promissor, mas não validado".
- [x] AG próprio (Etapa 4) implementado e J60 completo rodados; slides atualizados (slide "Lista de atividades × chaves aleatórias").
- [ ] Etapa 7 (apresentação) ainda pendente: usar este documento como base dos slides.
- [ ] Declarar no artigo o α = 0,05 e a parada ao atingir o ótimo ([metodologia.md](metodologia.md)).
