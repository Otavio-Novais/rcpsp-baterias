"""Gera os graficos da apresentacao revisada (estilo do deck) a partir dos CSVs em results/.

Uso (raiz do repositorio): python3 graficos/slides/gera_graficos_slides.py

Grava graficos/slides/fig_slide_*.png e imprime os valores plotados. Os dados vem de
graficos/gera_graficos.py (mesmas rodadas e funcoes das figuras do artigo); aqui muda so a leitura:
um "cronograma" e uma chamada ao decodificador (com FBI, 5 a 6 passagens do SSGS), o criterio por
tempo e o que mede o FBI sem vies, e o RKO para ao atingir o otimo conhecido.

Fontes: Barlow e Barlow Condensed (Google Fonts, OFL). Se nao estiverem instaladas, aponte
BARLOW_DIR para uma pasta com os .ttf (Barlow-Medium, Barlow-SemiBold, BarlowCondensed-Medium,
BarlowCondensed-SemiBold); sem elas, usa DejaVu Sans e avisa.

Tamanho: polegadas = pixels do espaco no slide / 100, exportado a 200 dpi (a imagem tem o dobro
dos pixels). Assim 16 pt ~ 22 px no slide, o minimo legivel no projetor.
"""
import csv
import os
import statistics as st
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter  # noqa: E402
from scipy import stats  # noqa: E402

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
import gera_graficos as base  # noqa: E402  (carrega ex, R, rko, rpd: mesmos dados das figuras do artigo)
from gera_graficos import DEC, GRUPOS, METHODS, R, br, ex, rko, rpd  # noqa: E402

ROOT = base.ROOT
ORC = "results/mh_20261103_0825_b50000"  # rodada de 50.000 chamadas com FBI (15 instancias)
LIMITE = {"J30": 10, "J60": 30}  # tempo maximo por execucao no criterio por tempo (s)

# ---------------------------------------------------------------- estilo do deck
PAPEL, TINTA, TINTA2, GRADE = "#F2F4F8", "#0B1437", "#44507A", "#D3D9E6"
COR = {"Gurobi": "#1E36C9", "RKO": "#E46600", "GA": "#56618F", "BRKGA": "#A7B0CE"}
TXT, TIT = 16, 18  # pt; 16 pt ~ 22 px no slide


def fontes():
    """Registra Barlow (do sistema ou de BARLOW_DIR) e devolve as familias (texto, titulos)."""
    pasta = os.environ.get("BARLOW_DIR")
    if pasta:
        for f in Path(pasta).glob("*.ttf"):
            font_manager.fontManager.addfont(str(f))
    nomes = {f.name for f in font_manager.fontManager.ttflist}
    if {"Barlow", "Barlow Condensed"} <= nomes:
        return "Barlow", "Barlow Condensed"
    print("AVISO: fontes Barlow nao encontradas (defina BARLOW_DIR); usando DejaVu Sans")
    return "DejaVu Sans", "DejaVu Sans"


FONTE, CONDENSADA = fontes()
plt.rcParams.update({
    "font.family": FONTE, "font.weight": 500, "font.size": TXT, "axes.titlesize": TIT,
    "axes.labelsize": TXT, "legend.fontsize": TXT, "xtick.labelsize": TXT, "ytick.labelsize": TXT,
    "text.color": TINTA, "axes.labelcolor": TINTA, "xtick.color": TINTA, "ytick.color": TINTA,
    "axes.edgecolor": TINTA2, "axes.linewidth": 1.0, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRADE, "grid.linewidth": 1.0,
    "axes.axisbelow": True, "figure.facecolor": PAPEL, "axes.facecolor": PAPEL, "savefig.facecolor": PAPEL,
    "legend.frameon": False, "lines.linewidth": 2.0, "xtick.major.size": 5, "ytick.major.size": 5,
})
ROTULO = {"family": CONDENSADA, "weight": 600, "size": TXT}  # rotulos de valor
TITULO = {"family": CONDENSADA, "weight": 600, "size": TIT}  # titulos dos paineis


def num(v, _=None):
    """Numero com virgula decimal e ponto de milhar (0,1  1  1.000)."""
    s = f"{v:,.10g}" if v >= 1 else f"{v:g}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def salva(fig, nome):
    fig.savefig(OUT / f"{nome}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> graficos/slides/{nome}.png")


# ---------------------------------------------------------------- 1: qualidade x tempo (slide 9)
def fig_qualidade_tempo():
    print("\nQualidade x tempo (RPD medio %, tempo medio s)")
    fig, ax = plt.subplots(figsize=(10.6, 6.43))
    forma = {"J30": "o", "J60": "s"}
    # posicao do rotulo de valor (deslocamento em pt, alinhamento), escolhida para nao sobrepor
    pos = {("J30", "Gurobi"): ((0, 16), "center", "bottom"), ("J60", "Gurobi"): ((-16, 0), "right", "center"),
           ("J30", "tempo"): ((0, -16), "center", "top"), ("J60", "tempo"): ((0, 16), "center", "bottom"),
           ("J30", "orc"): ((16, 0), "left", "center"), ("J60", "orc"): ((16, 0), "left", "center")}
    for g in GRUPOS:
        E = [e for e in ex if e["grupo"] == g]
        pts = [("Gurobi", st.mean(e["t"] for e in E), st.mean(rpd(e["cmax"], e["ref"]) for e in E))]
        for k in ("tempo", "orc"):
            pts.append((k, st.mean(rko((k, "fbi"), e["inst"])[3] for e in E),
                        st.mean(rko((k, "fbi"), e["inst"])[1] for e in E)))
        for serie, t, q in pts:
            c = COR["Gurobi"] if serie == "Gurobi" else COR["RKO"]
            ax.plot(t, q, forma[g], ms=13, color=c, mfc=PAPEL if serie == "orc" else c, mew=2.2, zorder=4)
            off, ha, va = pos[(g, serie)]
            ax.annotate(f"{br(q)}% · {br(t, 1 if t >= 1 else 2)} s", (t, q), xytext=off,
                        textcoords="offset points", ha=ha, va=va, color=TINTA, **ROTULO, zorder=5)
            print(f"  {g} {serie:7s} RPD {br(q):>5s}%  tempo {br(t):>7s} s")
            if serie == "tempo":  # sem a parada no otimo conhecido, o RKO usaria o tempo todo
                lim = LIMITE[g]
                ax.plot([t, lim], [q, q], ls=(0, (4, 3)), color=COR["RKO"], lw=2, zorder=3)
                ax.scatter([lim], [q], s=13 ** 2, marker=forma[g], facecolors=PAPEL, edgecolors=COR["RKO"],
                           linewidths=2.2, linestyles=(0, (2, 1.5)), zorder=4)  # vazado e tracejado
                txt = "sem parar no ótimo: até 10 s" if g == "J30" else "até 30 s"
                ax.annotate(txt, (lim, q), xytext=(16, 0) if g == "J60" else (0, 16), textcoords="offset points",
                            ha="left" if g == "J60" else "center", va="center" if g == "J60" else "bottom",
                            color=COR["RKO"], **ROTULO, zorder=5)
    ax.set_xscale("log")
    ax.set_xlim(0.1, 1000)
    ax.set_ylim(0, 6)
    ax.xaxis.set_major_locator(FixedLocator([0.1, 1, 10, 100, 1000]))
    ax.xaxis.set_major_formatter(FuncFormatter(num))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_major_formatter(FuncFormatter(num))
    ax.set_xlabel("Tempo médio por execução (s, escala log)")
    ax.set_ylabel("RPD médio (%)")
    h = [Line2D([], [], ls="", marker=forma[g], ms=12, color=TINTA2, mfc=PAPEL, mew=2, label=g) for g in GRUPOS]
    h += [Line2D([], [], ls="", marker="o", ms=12, color=COR["Gurobi"], label="Gurobi 600 s"),
          Line2D([], [], ls="", marker="o", ms=12, color=COR["RKO"], label="RKO, tempo"),
          Line2D([], [], ls="", marker="o", ms=12, color=COR["RKO"], mfc=PAPEL, mew=2, label="RKO, 50.000 chamadas")]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5, handletextpad=0.3,
              columnspacing=1.2)
    salva(fig, "fig_slide_qualidade_tempo")


# ---------------------------------------------------------------- 2: estrategia de busca (slide 10)
def fig_busca():
    print("\nEstrategia de busca: RPD medio (%) nas 15 instancias, GA BRKGA RKO | Friedman p")
    insts = [e["inst"] for e in ex]
    paineis = {"tempo": ("Por tempo (10 s / 30 s) · eixo 0–3,5%", 3.5, 1.0, None),
               "orc": ("50.000 chamadas ao decodificador · eixo 0–14%", 14, 0.45,
                       "favorece o FBI: 5 a 6 passagens do SSGS por chamada")}
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 6.05), layout="constrained")
    w = 0.27
    for ax, (crit, (titulo, ymax, alfa, nota)) in zip(axs, paineis.items()):
        ticks = []
        for gx, dec in enumerate(DEC):
            D = R[(crit, dec)]
            med = {m: [st.mean(x["rpd"] for x in D[(i, m)]) for i in insts] for m in METHODS}
            p = stats.friedmanchisquare(*med.values()).pvalue
            for j, m in enumerate(METHODS):
                x = gx + (j - 1) * w
                v = st.mean(med[m])
                ax.bar(x, v, w, color=COR[m], alpha=alfa, edgecolor=PAPEL, linewidth=2, zorder=2)
                jit = [(k % 5 - 2) * w / 9 for k in range(len(insts))]
                ax.scatter([x + d for d in jit], med[m], s=30, facecolor=PAPEL, edgecolor=TINTA2, lw=1.2, zorder=3)
                # valor logo abaixo da barra, sob o eixo: nao disputa espaco com os pontos das instancias
                ax.text(x, -0.015, br(v), transform=ax.get_xaxis_transform(), ha="center", va="top",
                        color=TINTA, **ROTULO)
                if max(med[m]) > ymax:
                    print(f"  AVISO: {crit} {dec} {m}: instancia com {br(max(med[m]))}% fora do eixo 0-{ymax}")
            ticks.append(f"{DEC[dec]}\nFriedman p = {br(p, 3)}")
            print(f"  {crit:5s} {DEC[dec]:10s} " + " ".join(br(st.mean(med[m])) for m in METHODS) + f" | {br(p, 3)}")
        ax.set_xticks(range(len(DEC)), ticks)
        ax.tick_params(axis="x", length=0, pad=34)  # espaco para a linha de valores
        ax.set_xlim(-0.55, 1.55)
        ax.set_ylim(0, ymax)
        ax.yaxis.set_major_formatter(FuncFormatter(num))
        ax.set_title(titulo, loc="left", color=TINTA, pad=34, **TITULO)  # mesma altura nos dois paineis
        if nota:
            ax.text(0, 1.02, nota, transform=ax.transAxes, color=TINTA2, size=TXT, va="bottom")
    axs[0].set_ylabel("RPD médio (%)")
    h = [plt.Rectangle((0, 0), 1, 1, color=COR[m], label=m) for m in METHODS]
    h.append(Line2D([], [], ls="", marker="o", ms=7, color=TINTA2, mfc=PAPEL, mew=1.2, label="média de cada instância"))
    fig.legend(handles=h, loc="outside upper center", ncol=4)
    salva(fig, "fig_slide_busca")


# ---------------------------------------------------------------- 3: RPD por instancia (slide 14, apendice)
def fig_instancias():
    print("\nRPD por instancia (%): Gurobi | RKO tempo medio | RKO 50.000 medio")
    n = {g: sum(e["grupo"] == g for e in ex) for g in GRUPOS}
    # J30 e J60 lado a lado: empilhados, as 15 linhas nao caberiam com texto legivel no projetor
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 6.2), layout="constrained")
    for ax, g in zip(axs, GRUPOS):
        E = [e for e in ex if e["grupo"] == g]
        for y, e in enumerate(E):
            gu = rpd(e["cmax"], e["ref"])
            ax.plot(gu, y - 0.3, "D", ms=8, color=COR["Gurobi"], mfc=COR["Gurobi"] if e["otimo"] else PAPEL,
                    mew=2, zorder=3)
            for dy, k, cheio in ((0, "tempo", True), (0.3, "orc", False)):
                lo, m, hi, _ = rko((k, "fbi"), e["inst"])
                ax.plot([lo, hi], [y + dy] * 2, color=COR["RKO"], lw=2, solid_capstyle="round", zorder=2)
                ax.plot(m, y + dy, "o", ms=8, color=COR["RKO"], mfc=COR["RKO"] if cheio else PAPEL, mew=2, zorder=3)
            print(f"  {e['nome']:9s} {br(gu):>6s} {br(rko(('tempo', 'fbi'), e['inst'])[1]):>6s} "
                  f"{br(rko(('orc', 'fbi'), e['inst'])[1]):>6s}")
        ax.set_yticks(range(n[g]), [e["nome"] for e in E])
        ax.set_ylim(n[g] - 0.5, -0.5)
        ax.tick_params(axis="y", length=0)
        ax.set_title(g, loc="left", color=TINTA, **TITULO)
        ax.axvline(0, color=TINTA2, lw=1.2, zorder=1)
        ax.set_xlim(left=-0.5)
        ax.xaxis.set_major_formatter(FuncFormatter(num))
        ax.set_xlabel("RPD em relação ao ótimo (%)")
    h = [Line2D([], [], ls="", marker="D", ms=10, color=COR["Gurobi"], mew=2, label="Gurobi 600 s, ótimo provado"),
         Line2D([], [], ls="", marker="D", ms=10, color=COR["Gurobi"], mfc=PAPEL, mew=2,
                label="Gurobi 600 s, limite de tempo"),
         Line2D([], [], marker="o", ms=10, color=COR["RKO"], lw=2, label="RKO, tempo (10 s / 30 s)"),
         Line2D([], [], marker="o", ms=10, color=COR["RKO"], mfc=PAPEL, mew=2, lw=2, label="RKO, 50.000 chamadas")]
    fig.legend(handles=h, loc="outside upper center", ncol=2)
    fig.text(0.5, -0.01, "RKO: ponto = média das 10 execuções; traço = melhor a pior execução",
             ha="center", va="top", color=TINTA2, size=TXT)
    salva(fig, "fig_slide_instancias")


# ---------------------------------------------------------------- 4: uso do orcamento (slide 15, apendice)
def fig_orcamento():
    print(f"\nOrcamento de 50.000 chamadas com FBI ({ORC}): conjunto de elite e passagens do SSGS por chamada")
    linhas = [r for m in METHODS for r in csv.DictReader(open(ROOT / ORC / f"Stats_{m}.csv"))]
    elite, ssgs = {}, {}
    for g in GRUPOS:
        G = [r for r in linhas if f"/{g.lower()}/" in r["instance"]]
        elite[g] = 100 * st.mean(int(r["pool_schedules"]) / int(r["budget"]) for r in G)
        ssgs[g] = {m: sum(int(r["ssgs_calls"]) for r in G if r["mh"] == m) /
                   sum(int(r["schedules"]) for r in G if r["mh"] == m) for m in METHODS}
        print(f"  {g}: elite {br(elite[g], 1)}% do orcamento; passagens do SSGS por chamada: "
              + ", ".join(f"{m} {br(v)}" for m, v in ssgs[g].items()))
    fig, ax = plt.subplots(figsize=(16.64, 3.6))
    for y, g in enumerate(GRUPOS):
        e = elite[g]
        ax.barh(y, e, color=COR["BRKGA"], height=0.62, edgecolor=PAPEL, linewidth=2)
        ax.barh(y, 100 - e, left=e, color=COR["RKO"], height=0.62, edgecolor=PAPEL, linewidth=2)
        ax.text(e / 2, y, f"elite {br(e, 0)}%", ha="center", va="center", color=TINTA, **ROTULO)
        ax.text(e + (100 - e) / 2, y, f"busca {br(100 - e, 0)}%", ha="center", va="center", color=TINTA, **ROTULO)
        vs = sorted(ssgs[g].values())
        ax.annotate(f"{br(vs[0], 1)} a {br(vs[-1], 1)} passagens do SSGS por chamada", (1.0, y),
                    xycoords=("axes fraction", "data"), xytext=(18, 0), textcoords="offset points",
                    va="center", color=TINTA2, size=TXT)
    ax.set_yticks(range(len(GRUPOS)), GRUPOS)
    ax.set_ylim(len(GRUPOS) - 0.5, -0.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0", "12.500", "25.000", "37.500", "50.000"])
    ax.set_xlabel("Chamadas ao decodificador (orçamento de 50.000, com FBI)")
    ax.grid(False)
    salva(fig, "fig_slide_orcamento")


if __name__ == "__main__":
    fig_qualidade_tempo()
    fig_busca()
    fig_instancias()
    fig_orcamento()
