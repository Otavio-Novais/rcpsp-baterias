"""AG proprio, como proposto na Etapa 4 (Hartmann, 1998): lista de atividades + SSGS.

- Individuo: lista de atividades topologica; o SSGS transforma a lista em cronograma.
- Populacao inicial: regras de prioridade (LFT, MTS, GRPW, maior duracao) + listas aleatorias.
- Aptidao: f = 1 / (1 + Cmax) (equivale a minimizar Cmax).
- Selecao por torneio (m), cruzamento de um ponto (pc), mutacao por reinsercao (pm por posicao),
  elitismo de 1 individuo.
- Parada: orcamento de cronogramas ou otimo conhecido (como o RKO).

Modos de FBI (--fbi):
  melhor  FBI so no melhor individuo de cada geracao (opcional na Etapa 4; e a versao da proposta)
  todos   FBI em todo cronograma, como o decodificador do RKO (comparacao justa com o RKO com FBI)
  nenhum  so SSGS (comparacao com o RKO sem FBI)

Contagem: cada decodificacao conta 1 cronograma, com ou sem FBI, como o Problem.h do RKO.
Sementes fixas (Etapa 4): a execucao r da instancia i usa a semente "<seed>-<i>-<r>".

Calibracao (--calibrar, Etapa 4): populacao {30, 50, 100} x pm {0,02; 0,05; 0,10}, 5.000 cronogramas,
nas 3 instancias de calibracao_j30 (fora do experimento), 10 execucoes com sementes proprias; adota-se a
combinacao de menor makespan medio (empate: a da Tabela 1, 50 e 0,05). Grava escolha.txt ("pop pm").

Uso (da raiz do repositorio):
  python3 tools/ga_proprio.py --calibrar                       # escolhe populacao e mutacao
  python3 tools/ga_proprio.py                                  # proposta: 5.000 cronogramas, FBI no melhor
  python3 tools/ga_proprio.py --budget 50000 --fbi todos       # mesmo orcamento e decoder do RKO
  python3 tools/ga_proprio.py --first 2 --runs 2               # teste rapido

Saida: results/ag4_<data>_b<orcamento>_<modo>/ com Stats_AG4.csv (formato do RKO), summary.csv e
machine.txt. Para comparar com GA, BRKGA e RKO, use tools/stats_mh.py --methods ... AG4.
"""
from __future__ import annotations

import argparse
import csv
import os
import platform
import random
import sys
import time
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import experiments as ex  # noqa: E402
import heuristics as h  # noqa: E402
import psplib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MH = "AG4"
FIELDS = ["instance", "mh", "run", "cmax", "lb", "target", "schedules", "schedules_to_best",
          "time_to_best", "time_total", "budget", "ssgs_calls", "pool_schedules"]


class AG:
    def __init__(self, inst: psplib.Instance, rng: random.Random, a, target: int | None):
        self.inst, self.rng, self.a, self.target = inst, rng, a, target
        self.rank = {j: i for i, j in enumerate(inst.topo_order())}
        self.evals = 0
        self.best = None            # (cmax, inicios)
        self.t0 = time.perf_counter()
        self.evals_to_best, self.time_to_best = 0, 0.0

    # ------------------------------------------------------------------ avaliacao
    def done(self) -> bool:
        return self.evals >= self.a.budget or (
            self.target is not None and self.best is not None and self.best[0] <= self.target)

    def _record(self, c: int, st: list[int]):
        if self.best is None or c < self.best[0]:
            self.best = (c, st)
            self.evals_to_best, self.time_to_best = self.evals, time.perf_counter() - self.t0

    def evaluate(self, lst: list[int]) -> int:
        st = h.ssgs(self.inst, lst)
        if self.a.fbi == "todos":
            st = h.fbi(self.inst, st)
        self.evals += 1
        c = h.makespan(self.inst, st)
        self._record(c, st)
        return c

    # ------------------------------------------------------------------ operadores
    def random_list(self) -> list[int]:
        """Escolhe ao acaso, a cada passo, uma atividade cujas predecessoras ja estao na lista."""
        inst = self.inst
        indeg = [len(p) for p in inst.pred]
        elig = [j for j in range(inst.J) if indeg[j] == 0]
        out = []
        while elig:
            j = elig.pop(self.rng.randrange(len(elig)))
            out.append(j)
            for s in inst.succ[j]:
                indeg[s] -= 1
                if indeg[s] == 0:
                    elig.append(s)
        return out

    def tournament(self, pop):
        return min(self.rng.sample(pop, self.a.tour))[1]

    def crossover(self, father: list[int], mother: list[int]) -> list[int]:
        """Um ponto: as q primeiras do pai e as demais na ordem da mae (sempre topologica)."""
        q = self.rng.randint(1, len(father) - 1)
        head = father[:q]
        seen = set(head)
        return head + [j for j in mother if j not in seen]

    def mutate(self, lst: list[int]) -> list[int]:
        """Reinsercao: cada atividade, com prob. pm, vai para outra posicao entre a ultima
        predecessora e a primeira sucessora (preserva a ordem topologica)."""
        inst = self.inst
        for j in list(lst):
            if self.rng.random() >= self.a.pm:
                continue
            old = lst.index(j)
            lst.pop(old)
            pos = {a: i for i, a in enumerate(lst)}
            lo = max((pos[p] + 1 for p in inst.pred[j]), default=0)
            hi = min((pos[s] for s in inst.succ[j]), default=len(lst))
            choices = [x for x in range(lo, hi + 1) if x != old]
            lst.insert(self.rng.choice(choices) if choices else old, j)
        return lst

    # ------------------------------------------------------------------ laco principal
    def run(self):
        inst, a = self.inst, self.a
        rules = h.priority_rules(inst)
        pop = []
        for name in ("LFT", "MTS", "GRPW", "LPT"):
            if len(pop) < a.pop and not self.done():
                lst = h.priority_list(inst, rules[name])
                pop.append((self.evaluate(lst), lst))
        while len(pop) < a.pop and not self.done():
            lst = self.random_list()
            pop.append((self.evaluate(lst), lst))

        while not self.done():
            elite = min(pop)
            nxt = [elite]                                        # elitismo de 1
            while len(nxt) < a.pop and not self.done():
                f, m = self.tournament(pop), self.tournament(pop)
                kids = ([self.crossover(f, m), self.crossover(m, f)] if self.rng.random() < a.pc
                        else [f[:], m[:]])
                for k in kids:
                    if len(nxt) >= a.pop or self.done():
                        break
                    self.mutate(k)
                    nxt.append((self.evaluate(k), k))
            pop = nxt
            if a.fbi == "melhor" and not self.done():
                self.fbi_on_best(pop)
        return self.best

    def fbi_on_best(self, pop):
        """FBI no melhor da geracao (conta 1 cronograma). Se melhorar, o melhor individuo passa a
        ser a lista ordenada pelos inicios do cronograma justificado."""
        i = min(range(len(pop)), key=lambda x: pop[x][0])
        c0, lst = pop[i]
        st = h.fbi(self.inst, h.ssgs(self.inst, lst))
        self.evals += 1
        c = h.makespan(self.inst, st)
        self._record(c, st)
        if c < c0:
            new = sorted(range(self.inst.J), key=lambda j: (st[j], self.rank[j]))
            pop[i] = (c, new)


# ---------------------------------------------------------------------------- execucao
def one_run(task):
    rel, run, a, target, lb = task
    inst = psplib.read(ex.INST_DIR / rel)
    rng = random.Random(f"{a.seed}-{rel}-{run}")
    ag = AG(inst, rng, a, target)
    c, st = ag.run()
    assert c == h.makespan(inst, st) and h.check_schedule(inst, st), f"cronograma invalido em {rel}"
    return {"instance": f"RCPSP/{rel}", "mh": MH, "run": run, "cmax": c, "lb": lb,
            "target": target if target is not None else "", "schedules": ag.evals,
            "schedules_to_best": ag.evals_to_best, "time_to_best": round(ag.time_to_best, 3),
            "time_total": round(time.perf_counter() - ag.t0, 3), "budget": a.budget,
            "ssgs_calls": "", "pool_schedules": ""}


def calibrate(a):
    """Grade da Etapa 4: populacao x mutacao, orcamento fixo, menor makespan medio."""
    ref = ex.read_reference([str(ROOT / "results/reference_j30.csv")])
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out = ROOT / "results" / f"ag4_{stamp}_calibracao"
    out.mkdir(parents=True, exist_ok=True)
    grid = [(p, m) for p in (30, 50, 100) for m in (0.02, 0.05, 0.10)]
    insts = ex.SETS["calibracao_j30"]
    print(f"calibracao: {len(grid)} combinacoes x {len(insts)} instancias x {a.runs} execucoes, "
          f"5.000 cronogramas, FBI {a.fbi}", flush=True)
    rows = []
    with Pool(a.workers) as pool:
        for pop, pm in grid:
            b = argparse.Namespace(**{**vars(a), "pop": pop, "pm": pm, "budget": 5000, "seed": f"calib-{a.seed}"})
            tasks = [(rel, run, b, int(ref[Path(rel).name]["ub"]), 0) for rel in insts for run in range(1, a.runs + 1)]
            cm = [r["cmax"] for r in pool.map(one_run, tasks)]
            mean = sum(cm) / len(cm)
            rows.append({"pop": pop, "pm": pm, "cmax_medio": round(mean, 3)})
            print(f"  populacao {pop:3d}, pm {pm:.2f}: makespan medio {mean:.2f}", flush=True)
    with open(out / "calibracao.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["pop", "pm", "cmax_medio"])
        w.writeheader()
        w.writerows(rows)
    best = min(rows, key=lambda r: (r["cmax_medio"], (r["pop"], r["pm"]) != (50, 0.05)))
    (out / "escolha.txt").write_text(f"{best['pop']} {best['pm']}\n")
    print(f"escolhido: populacao {best['pop']}, pm {best['pm']} -> {out / 'escolha.txt'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", nargs="+", default=["selecao_j30", "selecao_j60"], choices=sorted(ex.SETS))
    ap.add_argument("--first", type=int, default=0, help="so as N primeiras instancias de cada conjunto")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--budget", type=int, default=5000, help="cronogramas por execucao (Etapa 4: 5.000)")
    ap.add_argument("--fbi", choices=["melhor", "todos", "nenhum"], default="melhor")
    ap.add_argument("--pop", type=int, default=50)
    ap.add_argument("--tour", type=int, default=3)
    ap.add_argument("--pc", type=float, default=0.9)
    ap.add_argument("--pm", type=float, default=0.05)
    ap.add_argument("--seed", default="2026")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--calibrar", action="store_true", help="calibra populacao e mutacao (Etapa 4)")
    a = ap.parse_args()
    if a.calibrar:
        return calibrate(a)

    ref = ex.read_reference([str(ROOT / "results/reference_j30.csv"), str(ROOT / "results/reference_j60.csv")])
    tasks = []
    for s in a.sets:
        for rel in (ex.SETS[s][:a.first] if a.first else ex.SETS[s]):
            r = ref[Path(rel).name]
            target = int(r["ub"]) if r["status"] == "OPTIMAL" else None
            tasks += [(rel, run, a, target, int(r["lb_cpm"])) for run in range(1, a.runs + 1)]

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out = ROOT / "results" / f"ag4_{stamp}_b{a.budget}_{a.fbi}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "machine.txt").write_text(
        f"data: {datetime.now().isoformat(timespec='seconds')}\nCPU: {platform.processor() or platform.machine()}\n"
        f"threads logicas: {os.cpu_count()}\nprocessos: {a.workers}\nsistema: {platform.platform()}\n"
        f"perfil de energia: {ex.power_profile()}\n"
        f"metodo: AG da Etapa 4 (lista de atividades + SSGS), Python\nconjuntos: {' '.join(a.sets)}\n"
        f"execucoes: {a.runs}\norcamento: {a.budget} cronogramas\nFBI: {a.fbi}\npopulacao: {a.pop}\n"
        f"torneio: {a.tour}\npc: {a.pc}\npm: {a.pm}\nsemente base: {a.seed}\nparada no otimo conhecido\n")
    print(f"AG4: {len(tasks)} execucoes, orcamento {a.budget}, FBI {a.fbi}, {a.workers} processos", flush=True)

    t0 = time.time()
    rows = []
    with Pool(a.workers) as pool, open(out / f"Stats_{MH}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for i, row in enumerate(pool.imap(one_run, tasks), 1):
            w.writerow(row)
            f.flush()
            rows.append(row)
            if i % a.runs == 0:
                print(f"[{time.time() - t0:6.0f}s] {row['instance']}: melhor {min(int(x['cmax']) for x in rows[-a.runs:])}",
                      flush=True)

    ex.cmd_summary(argparse.Namespace(ref=[str(ROOT / "results/reference_j30.csv"),
                                           str(ROOT / "results/reference_j60.csv")],
                                      stats=[str(out / f"Stats_{MH}.csv")], out=str(out / "summary.csv")))
    print(f"\nresultados em {out} (tempo total {(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()
