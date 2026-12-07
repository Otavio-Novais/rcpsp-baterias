"""Testes estatisticos do experimento das metaheuristicas (com e sem FBI).

Uso: python3 tools/stats_mh.py results/mh_<data> results/mh_<data>_semFBI [--out results/analise_mh.md]
     python3 tools/stats_mh.py results/mh_A,results/ag4_B results/mh_A_semFBI,results/ag4_B_nenhum \
             --methods GA BRKGA RKO AG4      # junta pastas (separadas por virgula) e inclui o AG4

- Friedman sobre o RPD medio por instancia (blocos = instancias), por conjunto (J30, J60, todas)
- Wilcoxon pareado (por instancia) entre pares de metodos, com correcao de Holm
- Mann-Whitney por metodo: com FBI x sem FBI (todas as execucoes)

C* (referencia do RPD) = melhor solucao conhecida por instancia: min(ub do CP-SAT, menor makespan
de qualquer execucao das pastas passadas, com e sem FBI). No J60 o CP-SAT nao prova o otimo em
todas as instancias, e sem isso o RPD ficaria negativo onde a metaheuristica acha makespan menor.
"""
from __future__ import annotations

import argparse
import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
METHODS = ["GA", "BRKGA", "RKO"]


def load_ref():
    ref = {}
    for f in ("reference_j30.csv", "reference_j60.csv"):
        for r in csv.DictReader(open(ROOT / "results" / f)):
            ref[r["instance"]] = (int(r["ub"]), int(r["lb_cpm"]))
    return ref


def num(v):
    return int(v) if v not in (None, "") else None


def load(dirs: str, ref):
    """Execucoes por (instancia, metodo). dirs: pasta ou pastas separadas por virgula (str ou Path).
    O "rpd" daqui usa o ub do CP-SAT; set_rpd o recalcula com o C* de todas as pastas."""
    dirs = str(dirs)
    runs = defaultdict(list)
    for m in METHODS:
        f = next((Path(d) / f"Stats_{m}.csv" for d in dirs.split(",") if (Path(d) / f"Stats_{m}.csv").exists()), None)
        if f is None:
            sys.exit(f"Stats_{m}.csv nao encontrado em {dirs}")
        for r in csv.DictReader(open(f)):
            name = r["instance"].split("/")[-1]
            c = int(r["cmax"])
            ub, cpm = ref[name]
            runs[(name, m)].append({"c": c, "rpd": 100 * (c - ub) / ub, "cpm": 100 * (c - cpm) / cpm,
                                    "sched": int(r["schedules"]),
                                    "tt": float(r["time_total"]), "ttb": float(r["time_to_best"]),
                                    "ssgs": num(r.get("ssgs_calls")), "pool": num(r.get("pool_schedules")),
                                    "budget": num(r.get("budget"))})
    return runs


def set_rpd(ref, *Rs):
    """C* = min(ub, menor makespan de qualquer execucao em Rs); RPD = 100 (c - C*) / C*."""
    best = {i: ub for i, (ub, _) in ref.items()}
    for R in Rs:
        for (i, _), xs in R.items():
            best[i] = min(best[i], *(x["c"] for x in xs))
    for R in Rs:
        for (i, _), xs in R.items():
            for x in xs:
                x["rpd"] = 100 * (x["c"] - best[i]) / best[i]
    return best


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


def block(R, insts, title):
    L = [f"### {title}", "", "| Conjunto | " + " | ".join(f"{m} RPD médio / no ótimo" for m in METHODS) + " | Friedman p |",
         "|---|" + "---:|" * len(METHODS) + "---:|"]
    present = [f for f in ("J30", "J60") if any(i.startswith(f) for i in insts)]
    for sub, flt in (("J30", "J30"), ("J60", "J60"), ("Todas", "")):
        if (flt and flt not in present) or (not flt and len(present) < 2):
            continue  # conjunto ausente, ou "Todas" repetiria o unico conjunto presente
        I = [i for i in insts if i.startswith(flt)]
        means = {m: [st.mean(x["rpd"] for x in R[(i, m)]) for i in I] for m in METHODS}
        hits = {m: sum(x["rpd"] == 0 for i in I for x in R[(i, m)]) for m in METHODS}
        p = stats.friedmanchisquare(*means.values()).pvalue
        L.append(f"| {sub} | " + " | ".join(f"{st.mean(means[m]):.2f}% / {hits[m]}/{10 * len(I)}" for m in METHODS)
                 + f" | {p:.3f} |")
    base = ["GA", "BRKGA", "RKO"]
    pairs = [p for p in [("RKO", "GA"), ("RKO", "BRKGA"), ("GA", "BRKGA")] if set(p) <= set(METHODS)]
    pairs += [(m, o) for m in METHODS if m not in base for o in METHODS if o != m and (o in base or o < m)]
    ps = []
    for a, b in pairs:
        ma = [st.mean(x["rpd"] for x in R[(i, a)]) for i in insts]
        mb = [st.mean(x["rpd"] for x in R[(i, b)]) for i in insts]
        ps.append(stats.wilcoxon(ma, mb).pvalue if any(x != y for x, y in zip(ma, mb)) else 1.0)
    adj = holm(ps)
    L += ["", f"Desvio médio em relação ao limitante do caminho crítico (CPM), medida usual da literatura: " +
          ", ".join(f"{m} {st.mean(x['cpm'] for i in insts for x in R[(i, m)]):.2f}%" for m in METHODS) + "."]
    L += ["", f"Wilcoxon pareado por instância ({len(insts)} instâncias), p bruto → p ajustado (Holm): " +
          "; ".join(f"{a}×{b}: {p:.3f} → {q:.3f}" for (a, b), p, q in zip(pairs, ps, adj)), ""]
    tot = {m: (sum(x["sched"] for i in insts for x in R[(i, m)]), sum(x["tt"] for i in insts for x in R[(i, m)]))
           for m in METHODS}
    if all(t > 0 for _, t in tot.values()):
        L.append("Cronogramas avaliados por segundo (9 threads): " +
                 ", ".join(f"{m} {c / t:,.0f}".replace(",", ".") for m, (c, t) in tot.items()) + ".")
    # passagens do SSGS e conjunto de elite, so para os metodos cujo CSV traz as colunas
    runs = {m: [x for i in insts for x in R[(i, m)]] for m in METHODS}
    ssgs = [m for m in METHODS if all(x["ssgs"] is not None for x in runs[m])]
    if ssgs:
        L.append("Passagens do SSGS por cronograma (média): " + ", ".join(
            f"{m} {sum(x['ssgs'] for x in runs[m]) / sum(x['sched'] for x in runs[m]):.2f}"
            for m in ssgs) + ".")
    pool = [m for m in METHODS if all(x["pool"] is not None and x["budget"] for x in runs[m])]
    if pool:
        L.append("Conjunto de elite: % do orçamento: " + ", ".join(
            f"{m} {100 * st.mean(x['pool'] / x['budget'] for x in runs[m]):.1f}%"
            for m in pool) + ".")
    return L


def main():
    global METHODS
    ap = argparse.ArgumentParser()
    ap.add_argument("com_fbi")
    ap.add_argument("sem_fbi")
    ap.add_argument("--out")
    ap.add_argument("--methods", nargs="+", default=METHODS)
    a = ap.parse_args()
    METHODS = a.methods
    ref = load_ref()
    C, S = load(a.com_fbi, ref), load(a.sem_fbi, ref)
    best = set_rpd(ref, C, S)
    # so as instancias presentes para todos os metodos, com e sem FBI (blocos completos)
    insts = sorted(set.intersection(*({i for (i, m) in R if m == mm} for R in (C, S) for mm in METHODS)))
    L = ["## Análise estatística das metaheurísticas", "",
         "C* = melhor solução conhecida (CP-SAT ou metaheurísticas). Um cronograma = uma chamada ao decodificador; "
         "com FBI, cada chamada faz várias passagens do SSGS, então o orçamento não equivale ao de Kolisch e "
         "Hartmann (2006).", ""]
    melhorou = sorted(i for i in insts if best[i] < ref[i][0])
    if melhorou:
        L += [f"Em {len(melhorou)} instância(s) as metaheurísticas acharam makespan menor que o do CP-SAT, "
              "e esse passa a ser o C*: " + ", ".join(f"{i} ({ref[i][0]} → {best[i]})" for i in melhorou) + ".", ""]
    L += block(C, insts, "Decoder com FBI") + [""] + block(S, insts, "Decoder sem FBI (só SSGS)") + [""]
    L += ["### Efeito do FBI (Mann-Whitney, todas as execuções)", "",
          "| Método | J30 com / sem FBI | p | J60 com / sem FBI | p |", "|---|---:|---:|---:|---:|"]
    for m in METHODS:
        row = f"| {m} |"
        for flt in ("J30", "J60"):
            x = [r["rpd"] for i in insts if i.startswith(flt) for r in C[(i, m)]]
            y = [r["rpd"] for i in insts if i.startswith(flt) for r in S[(i, m)]]
            row += (f" {st.mean(x):.2f}% / {st.mean(y):.2f}% | {stats.mannwhitneyu(x, y).pvalue:.4f} |" if x
                    else " -- | -- |")
        L.append(row)
    md = "\n".join(L) + "\n"
    print(md)
    if a.out:
        Path(a.out).write_text(md)


if __name__ == "__main__":
    sys.exit(main())
