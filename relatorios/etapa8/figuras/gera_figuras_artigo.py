"""Versoes compactas das Figuras 1 e 4 para o artigo (paineis J30 e J60 lado a lado).

Usa os mesmos dados e o mesmo codigo de graficos/gera_graficos.py do repositorio
rcpsp-baterias; muda apenas a disposicao dos paineis, para caber no limite de paginas.

Uso: python3 gera_figuras_artigo.py <raiz do repositorio rcpsp-baterias> <pasta de saida>
"""
import importlib.util
import sys
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
saida = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(repo / "tools"))
spec = importlib.util.spec_from_file_location("gera_graficos", repo / "graficos" / "gera_graficos.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
plt = g.plt
plt.rcParams["font.family"] = "DejaVu Sans"  # mesma fonte das figuras do repositorio


def paineis_lado_a_lado():
    n = {gr: sum(e["grupo"] == gr for e in g.ex) for gr in g.GRUPOS}
    fig, axs = plt.subplots(1, 2, figsize=(g.LARGURA, 0.29 * max(n.values()) + 1.25), layout="constrained")
    for ax, gr in zip(axs, g.GRUPOS):
        E = [e for e in g.ex if e["grupo"] == gr]
        ax.set_yticks(range(len(E)), [e["nome"] for e in E])
        ax.set_ylim(len(E) - 0.5, -0.5)
        ax.grid(axis="y", visible=False)
        ax.set_title(gr, loc="left", fontweight="bold", color=g.TINTA)
        ax.axvline(0, color=g.TINTA2, lw=0.9, zorder=1)
    return fig, axs, n


def salva(fig, nome):
    ax = fig.axes[-1]
    rotulo = ax.get_xlabel()
    ax.set_xlabel("")
    fig.supxlabel(rotulo, fontsize=8.5, color=g.TINTA2)
    if nome.startswith("fig4"):  # folga a direita para as anotacoes nao encostarem nos marcadores
        for a in fig.axes:
            a.set_xlim(right=a.get_xlim()[1] + 4)
    fig.savefig(saida / f"{nome}_compacta.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"  -> {saida / (nome + '_compacta.pdf')}")


g.paineis_por_instancia = paineis_lado_a_lado
g.salva = salva
g.fig1()
g.fig4()
