# Notas técnicas

Detalhes de implementação, validação e decisões metodológicas. Visão geral e resultados no [README](../README.md). Critério de decisão, fórmulas das métricas e desvios em relação à proposta da Etapa 4 em [metodologia.md](metodologia.md).

Rodadas usadas nos relatórios (`results/`):

| Diretório | Critério de parada | Decoder |
|---|---|---|
| `mh_20261102_2306` | tempo (10 s J30 / 30 s J60) | SSGS + FBI |
| `mh_20261103_0018_semFBI` | tempo | só SSGS |
| `mh_20261103_0825_b50000` | 50.000 cronogramas | SSGS + FBI |
| `mh_20261103_0828_b50000_semFBI` | 50.000 cronogramas | só SSGS |

## Método exato (Etapa 5)

Modelo em `ampl/rcpsp.mod`, com a notação da Etapa 4 (atividades 1..n, com 1 e n fictícias; makespan = início de n). Em relação ao texto da Etapa 4:

- **Precedência desagregada** por padrão (`--form D`): para cada arco (i, j) e período t, se j começou até t, então i começou até t − p_i. Tem relaxação linear mais forte que a agregada (restrição (3) da Etapa 4), que continua disponível com `--form A` para comparação.
- **Horizonte H** = melhor makespan do SSGS com 7 regras de prioridade (LFT, LST, MSLK, MTS, GRPW, LPT, MIS) + FBI. É um limitante superior válido.
- **Janelas:** x[j,t] só existe para t em [ES_j, LS_j] (CPM com horizonte H). Nas 10 instâncias selecionadas, isso dá 500–2.300 binárias, contra cerca de 5.000 com o horizonte do arquivo.
- **MIP start:** o cronograma da heurística vai no `.dat` como valor inicial de `x`, então o solver nunca termina sem solução.
- **Verificação:** cada solução devolvida pelo solver é conferida (precedência, recurso, makespan) por um verificador independente do modelo (`tools/heuristics.py`).

```bash
pip install amplpy
python -m amplpy.modules install gurobi        # ou cplex / highs
python -m amplpy.modules activate <licença>

python ampl/run_exact.py --set selecao_j30 --dry-run                 # só gera os .dat e mostra o tamanho
python ampl/run_exact.py j30/J30_1_1.dzn --solver gurobi --time 60   # teste rápido (ótimo = 43)
python ampl/run_exact.py --set selecao_j30 --solver gurobi --time 600
python tools/table_exact.py results/exact_selecao_j30_gurobi_D.csv    # tabela da Etapa 5
```

Saída por instância: makespan, limitante inferior do solver (`bestbound`), gap, relaxação linear (LP), status (ótimo / limite de tempo), tempo, tamanho do modelo e resultado da verificação. Opções úteis: `--form A` (precedência agregada), `--no-lp`, `--verbose` (log do solver), `--solver-options "..."` (opções extras do solver).

As opções passadas ao solver são as genéricas dos drivers MP da AMPL (`lim:time`, `mip:bestbound`). Se o solver reclamar de alguma opção, rode com `--verbose` para ver a mensagem.

### Validação do modelo (HiGHS, 60 s por instância, 2 núcleos)

O mesmo modelo, restrição por restrição, foi montado no HiGHS (`tools/validate_exact_highs.py`), já que o AMPL não estava disponível no ambiente de desenvolvimento. Resultados nas 10 instâncias selecionadas:

| Instância | Ótimo | LP desag. | LP agreg. | LB 60 s desag. | LB 60 s agreg. | Status desag. | Status agreg. |
|---|---:|---:|---:|---:|---:|:---:|:---:|
| j301_1 | 43 | 38,8 | 38,6 | 43 | 43 | ótimo | ótimo |
| j309_2 | 92 | 63,0 | 63,0 | 76 | 65 | limite | limite |
| j3013_1 | 58 | 48,3 | 48,0 | 50 | 48 | limite | limite |
| j3025_4 | 81 | 55,3 | 53,0 | 67 | 58 | limite | limite |
| j3029_8 | 80 | 66,5 | 65,0 | 69 | 65 | limite | limite |
| j3037_7 | 92 | 58,3 | 54,6 | 76 | 64 | limite | limite |
| j3041_10 | 99 | 69,4 | 67,0 | 84 | 70 | limite | limite |
| j3045_6 | 129 | 89,1 | 89,0 | 92 | 89 | limite | limite |
| j3014_2 | 53 | 46,8 | 46,0 | 50 | 49 | limite | limite |
| j3030_2 | 68 | 65,0 | 65,0 | 68 | 68 | ótimo | ótimo |

- **Correção:** onde o HiGHS provou o ótimo (j301_1, j3030_2), o valor bate com a referência nas duas versões; todas as 20 soluções passaram no verificador independente; nenhum limitante inferior ultrapassou o ótimo.
- **Força da formulação:** com o mesmo tempo, a precedência **desagregada** dá limitantes inferiores bem melhores (ex.: 84 contra 70 em j3041_10), embora tenha cerca de 4 a 9 vezes mais restrições. A relaxação linear (LP) das duas é parecida e fica longe do ótimo nas instâncias com recurso escasso — o ganho da desagregada aparece durante o branch-and-bound. É um resultado que pode entrar no artigo.
- **HiGHS não é o solver da Etapa 5:** ele fechou só 2 das 10 instâncias em 60 s. A tabela da Etapa 5 usa Gurobi com 600 s.

## O decoder do RCPSP

O vetor de chaves tem **uma chave por atividade real** (n = 30 no J30). As atividades fictícias de início e fim são implícitas.

1. **Lista de prioridade:** a cada passo, entre as atividades elegíveis (todas as predecessoras já na lista), escolhe a de **menor chave**. O resultado é sempre uma ordenação topológica.
2. **SSGS:** cada atividade é programada no menor instante ≥ término das predecessoras em que há recurso suficiente durante toda a duração. Gera cronogramas ativos, sempre factíveis.
3. **FBI (opcional, ligado por padrão):** justificação dupla — passo para trás na rede invertida e passo para frente —, repetida enquanto o makespan melhora (Valls et al., 2005).

Opções de compilação (no topo de `Problem.h`, ou via `-D` no compilador):

| Macro | Padrão | Efeito |
|---|---|---|
| `RCPSP_FBI` | 1 | aplica forward-backward improvement no decoder |
| `RCPSP_FBI_MAXIT` | 5 | máximo de iterações de FBI por decodificação |
| `RCPSP_STOP_AT_TARGET` | 1 | encerra a execução ao atingir max(lower bound, alvo de `targets.txt`) |
| `RCPSP_TIEBREAK` | 0 | soma ao makespan um termo de desempate < 1 (soma normalizada dos términos) |

## Como compilar e rodar

Requisitos: `g++` com suporte a C++20 e OpenMP.

- **Linux / WSL:** `sudo apt install g++ make`
- **macOS:** o clang da Apple não traz OpenMP; use `brew install gcc` e compile com `make CCC=g++-14` (ajuste a versão).
- **Windows:** use o WSL, ou MinGW-w64 com OpenMP.

```bash
cd rko/Program
make rebuild
./runTest ../Instances/RCPSP/test-debug.csv 9 0 1     # RKO completo, modo debug (imprime na tela)
```

Argumentos: `./runTest <cenario.csv> <K> <T> <D>`

- `K`: metaheurística — 0 BRKGA, 1 SA, 2 GRASP, 3 ILS, 4 VNS, 5 PSO, 6 GA, 7 LNS, 8 BRKGA-CS, **9 RKO (todas em paralelo)**
- `T`: 0 = parâmetros fixos (`ParametersOffline.txt`), 1 = ajuste online por Q-Learning (`ParametersOnline.txt`)
- `D`: 1 = debug (tela, semente fixa), 0 = execução (arquivos em `Results/`, semente pelo relógio)

O cenário é um CSV com cabeçalho e uma linha por instância: `caminho relativo a Instances/`, `tempo máximo (s)`, `nº de execuções`. **O arquivo não pode terminar com quebra de linha**: o laço `while (!feof(...))` do `main.cpp` executaria a última instância duas vezes. O `tools/experiments.py scenario` já gera no formato certo.

Cenários prontos em `rko/Instances/RCPSP/`:

| Arquivo | Uso |
|---|---|
| `test-debug.csv` | teste rápido: `j301_1.sm` e a mesma instância em `.dzn` (2 s cada) |
| `valid-j30.csv` | validação: seleção de 10 instâncias, 5 s, 3 execuções |
| `exp-j30.csv` | proposta para o experimento final: seleção de 10 instâncias, 10 s, 10 execuções |

### Saídas (modo `D = 0`)

| Arquivo | Conteúdo |
|---|---|
| `Results/Results_<MH>.csv` | gerado pelo RKO: makespan de cada execução, melhor, média, tempos |
| `Results/Solutions_<MH>.txt` | melhor cronograma (instantes de início) e verificação de factibilidade |
| `Results/Stats_<MH>.csv` | **gerado pelo `Problem.h`**: por execução, `cmax`, `lb`, `alvo`, nº de cronogramas gerados, **cronogramas até o melhor**, tempo até o melhor e tempo total |

O `tools/experiments.py summary` também **confere a consistência** entre os três arquivos: makespan por execução em `Results_` vs `Stats_`, e melhor makespan vs cronograma salvo em `Solutions_`. Qualquer divergência aparece como `INCONSISTENTE` e invalida o resultado.

`schedules_to_best` permite comparar com a literatura, que usa orçamento em número de cronogramas (1.000 / 5.000 / 50.000), mesmo com o RKO parando por tempo.

## Fluxo de experimentos

```bash
# 1) referência (já gerada em results/; refazer só se necessário)
python3 tools/reference_cpsat.py rko/Instances/RCPSP/j30 --time 20 --out results/reference_j30.csv

# 2) alvos de parada
python3 tools/experiments.py targets results/reference_j30.csv results/reference_j60.csv

# 3) cenário (seleção de 10 instâncias J30, 10 s, 10 execuções)
python3 tools/experiments.py scenario --set selecao_j30 --time 10 --runs 10 --out rko/Instances/RCPSP/exp-j30.csv

# 4) rodar (a partir de rko/Program)
./runTest ../Instances/RCPSP/exp-j30.csv 9 0 0      # RKO
./runTest ../Instances/RCPSP/exp-j30.csv 0 0 0      # BRKGA

# 5) resumo com RPD
python3 tools/experiments.py summary --ref results/reference_j30.csv \
    --stats "rko/Results/Stats_*.csv" --out results/summary_j30.csv
```

`pip install ortools` é necessário apenas para o passo 1.

## Seleção de instâncias (J30)

`selecao_j30` (em `tools/experiments.py`) = `j301_1` (exemplo da Etapa 3) + 9 instâncias dos grupos mais difíceis do J30, uma por grupo: a de maior tempo de prova no CP-SAT entre as com ótimo provado.

| Instância | NC | RF | RS | Ótimo | LB trivial |
|---|---|---|---|---|---|
| j301_1 | 1,5 | 0,25 | 0,2 | 43 | 38 |
| j309_2 | 1,5 | 0,75 | 0,2 | 92 | 63 |
| j3013_1 | 1,5 | 1,00 | 0,2 | 58 | 48 |
| j3025_4 | 1,8 | 0,75 | 0,2 | 81 | 53 |
| j3029_8 | 1,8 | 1,00 | 0,2 | 80 | 65 |
| j3037_7 | 2,1 | 0,50 | 0,2 | 92 | 54 |
| j3041_10 | 2,1 | 0,75 | 0,2 | 99 | 67 |
| j3045_6 | 2,1 | 1,00 | 0,2 | 129 | 89 |
| j3014_2 | 1,5 | 1,00 | 0,5 | 53 | 46 |
| j3030_2 | 1,8 | 1,00 | 0,5 | 68 | 65 |

Justificativa: nas 120 instâncias com RS = 1,0, o ótimo coincide com o lower bound trivial (caminho crítico / recurso); com RS = 0,7, a diferença média por grupo fica entre 0,3 e 2,5 unidades. Nesses casos todos os métodos atingem o ótimo de imediato, sem contraste. Com RS = 0,2, a diferença média vai de 5 a 29 unidades. A diferença entre ótimo e LB trivial por grupo está em `results/reference_j30.csv`.

## Validação (feita em 2 núcleos, tempos apenas indicativos)

- **Parser:** `j301_1.sm` e `J30_1_1.dzn` produzem dados idênticos (C++ e Python); o LB de caminho crítico (38) bate com o `MPM-Time` do cabeçalho da PSPLIB.
- **Referência:** o CP-SAT provou o ótimo de 475 das 480 instâncias J30 e de 409 das 480 J60 em ≤ 20 s cada; os 10 ótimos do grupo 1 do J30 conferem com os valores publicados na PSPLIB. Nas 71 J60 sem prova, a diferença média entre o limitante superior e o inferior é de 17 unidades; para elas, usar como referência o melhor valor conhecido da PSPLIB (`j60hrs.sm`). O `targets.txt` só contém ótimos provados, então a parada por alvo nunca encerra uma execução num valor não ótimo.
- **Decoder:** em 120 execuções (RKO, BRKGA, ILS e GA × 10 instâncias × 3, 3 s cada), todos os cronogramas passaram na verificação de precedência e recurso, nenhum makespan ficou abaixo do ótimo, e o makespan reportado pelo RKO, o registrado pelo decoder e o da solução final salva coincidiram em todos os casos. Nesse hardware (2 núcleos), os quatro métodos empataram: ótimo em 19–21 das 30 execuções, RPD médio de 0,46% a 0,56%; as diferenças só devem aparecer com mais tempo/núcleos e no J60.
- **Variantes do decoder** (FBI e desempate, 3 instâncias difíceis × 3 execuções): resultado inconclusivo nessa escala. O FBI chega ao melhor com menos cronogramas, mas cada cronograma custa cerca de 3× mais. Vale repetir com 10 execuções na máquina final — é um resultado que pode entrar no artigo.
- **Custo fixo do framework:** a criação do pool inicial (20 soluções + busca local) consome cerca de 20 mil decodificações antes das metaheurísticas começarem, mesmo quando o alvo é atingido logo no início.

## Como o `Problem.h` interage com o framework

- **Melhor solução:** toda melhoria vista pelo decoder vira a `bestSolution` do RKO, com chaves e makespan coerentes. Sem isso, uma metaheurística podia avaliar uma solução melhor e ser interrompida (fim do tempo ou alvo) antes de registrá-la, e o RKO reportava um valor pior do que o melhor cronograma encontrado.
- **Pool:** o decoder **nunca** altera o pool de soluções. Uma versão anterior inseria a solução no pool ao atingir o alvo; isso reordenava o pool enquanto a busca local da criação do pool segurava uma referência a uma posição, deixando chaves e makespan trocados (corrigido).
- **Criação do pool:** roda fora da região paralela, e ao final o `main` faz `bestSolution = pool[0]`. Por isso, melhorias dessa fase ficam pendentes e são sincronizadas na primeira decodificação das metaheurísticas, onde também se aplica a parada por alvo.

## Cuidados metodológicos

- **Threads:** o RKO usa **9 threads** mesmo com uma só metaheurística (K < 9 roda 9 cópias dela, compartilhando o pool de soluções). Todos os experimentos finais rodam **na mesma máquina**, com CPU e nº de threads reportados — inclusive as threads do CPLEX/Gurobi.
- **Sementes:** no modo `D = 0`, a semente vem do relógio, e o paralelismo torna as execuções não determinísticas. As "sementes fixas" da Etapa 4 não se aplicam ao RKO como está; reporta-se média, desvio-padrão e nº de execuções.
- **Parada por alvo:** com `RCPSP_STOP_AT_TARGET`, o "tempo até o melhor" passa a ser *tempo até o ótimo*. É um critério padrão (time-to-target), mas deve ser declarado no artigo.
- **Valores de referência:** `results/reference_*.csv` vêm do CP-SAT. Os ótimos `OPTIMAL` são provados; mesmo assim, conferir com `j30opt.sm` / `j60hrs.sm` da PSPLIB antes do artigo.
- **Nome das instâncias:** o "j30_17" da Etapa 3 é o arquivo `j301_1.sm` (`j30_17.bas` é o nome da base geradora). Usar `j301_1` no artigo.

## Experimento das metaheurísticas (GA × BRKGA × RKO)

Um único comando roda os três métodos nas seleções J30 (10 instâncias) e J60 (5 instâncias de recurso escasso, com ótimo provado), com o mesmo decoder, o mesmo tempo e as mesmas 9 threads:

```bash
python3 tools/run_metaheuristics.py              # J30 10 s, J60 30 s, 10 execuções (pior caso ~75 min)
python3 tools/run_metaheuristics.py --fbi 0      # mesmo experimento com o decoder só com SSGS (sem FBI)
```

Saída em `results/mh_<data>/`: `summary.csv`, `comparison.md` (tabela pronta), `machine.txt` (CPU e configuração) e os logs. A checagem de consistência roda automaticamente.

### Orçamento fixo de cronogramas (Etapa 6)

```bash
python3 tools/run_metaheuristics.py --budget 50000            # com FBI
python3 tools/run_metaheuristics.py --budget 50000 --fbi 0    # só SSGS
systemd-inhibit --what=sleep:idle bash tools/rodada_etapa6.sh # as duas + Gurobi no J60 + commit/push
```

Com `--budget N`, cada execução para após N cronogramas (decodificações), somados entre as 9 threads; o tempo vira só um teto de segurança (`--time-cap`, 120 s). O orçamento é passado ao `Problem.h` pela variável de ambiente `RCPSP_MAX_EVALS`. Cronogramas avaliados além do limite não contam: o decoder devolve um valor ruim e nenhuma metaheurística os registra. O `Stats_<MH>.csv` ganha três colunas:

- `budget`: o orçamento usado;
- `ssgs_calls`: chamadas ao SSGS. Sem FBI, é igual ao número de cronogramas; com FBI, cada cronograma faz 1 + 2 SSGS por iteração do FBI (cerca de 5 por cronograma);
- `pool_schedules`: cronogramas gastos na criação do pool do RKO, comum a todos os métodos (cerca de 10.800 no J30 e 21.600 no J60). Por isso orçamentos como 5.000 não são viáveis neste framework.

**O que conta como um cronograma.** Um cronograma é uma chamada ao decodificador: o contador `nEvals` do `Problem.h` soma 1 por decodificação, com ou sem FBI, e o `tools/ga_proprio.py` conta da mesma forma. Com FBI, cada chamada faz em média de 5 a 6 passagens do SSGS (coluna `ssgs_calls`); nas execuções que esgotam os 50.000 cronogramas, isso dá em média de 264 mil a 337 mil passagens, conforme o método e o conjunto. O conjunto de elite consome ~10.800 chamadas no J30 (22% do orçamento) e ~21.600 no J60 (43%), em todos os métodos de chaves aleatórias, inclusive GA e BRKGA isolados. O AG4 conta cronogramas do mesmo jeito, mas não tem conjunto de elite. Consequências: o orçamento não equivale ao de Kolisch e Hartmann (2006), que contam cada passagem do SSGS, e, sob orçamento fixo, a comparação com e sem FBI favorece o FBI (a versão com FBI faz 5 a 6 vezes mais passagens). O critério por tempo é o que isola o efeito do FBI: no J60, ele reduz o RPD de 1,7–2,1% para 0,9–1,0% (p < 0,01).

O "GA" aqui é o algoritmo genético do framework RKO (chaves aleatórias + o mesmo decoder), não o GA com lista de atividades descrito na Etapa 4. A comparação mede a **estratégia de busca** com a representação fixa. A versão `--fbi 0` mostra quanto do desempenho vem do decoder (FBI) e quanto da busca.

### AG da Etapa 4 (`tools/ga_proprio.py`, "AG4")

Implementação em Python do AG da proposta, sobre `tools/heuristics.py` (SSGS, FBI, regras de prioridade, verificador):

- lista de atividades topológica; população inicial com LFT, MTS, GRPW e maior duração + listas aleatórias;
- torneio (m = 3), cruzamento de um ponto (pc = 0,9, dois filhos), mutação por reinserção entre a última predecessora e a primeira sucessora (pm por posição), elitismo de 1;
- parada por orçamento de cronogramas ou ótimo conhecido; cada decodificação conta 1 cronograma, com ou sem FBI, como no `Problem.h`;
- `--fbi melhor` (FBI só no melhor de cada geração, a proposta), `todos` (como o decoder do RKO) ou `nenhum`;
- `--calibrar`: grade população {30, 50, 100} × pm {0,02; 0,05; 0,10}, 5.000 cronogramas, nas 3 instâncias de `calibracao_j30` (fora do experimento); grava `escolha.txt`;
- sementes fixas por instância e execução; 4 processos em paralelo (`--workers`); grava `Stats_AG4.csv` no formato do RKO, então `summary` e `tools/stats_mh.py --methods GA BRKGA RKO AG4` funcionam sem mudança.

`tools/rodada_ag4.sh` faz a calibração e as rodadas 5.000/50.000 (FBI no melhor), 50.000 com FBI em todos e 50.000 sem FBI, e compara com as rodadas `mh_20261103_0825_b50000` e `mh_20261103_0828_b50000_semFBI` (mesmas 15 instâncias).
