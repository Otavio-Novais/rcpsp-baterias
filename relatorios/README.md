# Relatórios

Entregas da disciplina, uma pasta por etapa. Para a apresentação e o artigo, o ponto de partida é o **relatório consolidado das Etapas 5 e 6**.

| Etapa | Relatório | Conteúdo | Fonte |
|---|---|---|---|
| 1 | [Descrição do problema](etapa1/etapa1-descricao-do-problema.pdf) | A produção de baterias para veículos elétricos vista como RCPSP: atividades, precedências, recursos renováveis, escopo e objetivo (minimizar o makespan) | só PDF |
| 2 | [Revisão bibliográfica](etapa2/etapa2-revisao-bibliografica.pdf) | Gargalos da manufatura (formação e *aging*); formulações tempo-indexada × baseadas em eventos; por que a tempo-indexada foi escolhida | só PDF |
| 3 | [Apresentação dos dados](etapa3/etapa3-apresentacao-dos-dados.pdf) | PSPLIB, as 10 instâncias J30 e a instância de exemplo "j30_17" (no repositório, `j301_1`) | só PDF |
| 4 | [Proposta de solução](etapa4/etapa4-proposta-de-solucao.pdf) | Modelo PLIM de Pritsker, AG com lista de atividades + SSGS, parâmetros, procedimento experimental e métricas (RPD, σ) | só PDF |
| 5 | [Método exato](etapa5/etapa5-metodo-exato.pdf) | PLIM tempo-indexado no Gurobi (600 s) nas 10 instâncias J30: ótimos provados, gap, limitantes | LaTeX |
| 6 | [Exato × metaheurística](etapa6/etapa6-exato-x-metaheuristica.pdf) | RKO × Gurobi no J30 e J60; GA × BRKGA × RKO, com e sem FBI; testes estatísticos | LaTeX + `gera_tabela.py` |
| 5 e 6 | [**Relatório consolidado**](etapas5e6/etapas5e6-consolidado.pdf) | Etapas 5 e 6 reunidas, com os gráficos de `graficos/` | LaTeX |
| 7 | Apresentação: [PPTX](etapa7/etapa7-apresentacao.pptx) · [PDF](etapa7/etapa7-apresentacao.pdf) | 15 slides (13 + 2 de apêndice); o PPTX tem as notas do apresentador e as fontes Barlow embutidas; gráficos de `graficos/slides/` | PPTX e PDF exportados da apresentação |
| 8 | [Artigo no formato SBPO](etapa8/artigo.pdf) · [on-line](https://otavio-novais.github.io/rcpsp-baterias/artigo.html) | O artigo revisado: exato × RKO, busca × decodificador, AG da Etapa 4 e o J60 completo | LaTeX + `gera_html.py` |

O que mudou entre a proposta (Etapa 4) e o que foi implementado, e as fórmulas usadas na comparação, estão em [docs/metodologia.md](../docs/metodologia.md).

Para compilar um relatório LaTeX, rode `pdflatex` dentro da pasta dele. O consolidado busca as figuras em `../../graficos/`.
