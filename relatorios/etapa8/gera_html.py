#!/usr/bin/env python3
"""Versão HTML do artigo (Etapa 8), para ler no navegador (GitHub Pages).

Uso, da raiz do repositório:
    python3 relatorios/etapa8/gera_html.py <pasta de saída>

Gera <saída>/artigo.html, as figuras em <saída>/artigo/ e o algoritmo como imagem.
Precisa de pandoc (3.x), pdflatex, pdftocairo (poppler) e Pillow. Não altera o artigo.tex:
adapta uma cópia (ambientes do modelo SBPO, citações, figuras) e passa ao pandoc.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

AQUI = Path(__file__).resolve().parent
TITULO = "Sequenciamento da produção de baterias para veículos elétricos via RCPSP: modelo tempo-indexado e Random-Key Optimizer"
AUTORES = "Cristian Madeira, Otávio Novais e Thaís Melo"
FILIACAO = "Universidade Federal de São Paulo (UNIFESP), São José dos Campos, SP"
SITE = "https://otavio-novais.github.io/rcpsp-baterias/"
REPO = "https://github.com/Otavio-Novais/rcpsp-baterias"


def entre(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i) + len(b)]


def algoritmo_png(tex, destino):
    """Compila só o Algoritmo 1, com o preâmbulo do artigo, e recorta a margem branca."""
    pre = tex[:tex.index(r"\begin{document}")]
    pre = re.sub(r"\\usepackage\{sbpo-template\}|\\usepackage\{fancyhdr\}|\\pagestyle\{fancy\}|\\fancy\w+.*|"
                 r"\\renewcommand\{\\headrulewidth\}.*|\\setlength\\headheight.*|\\addtolength\{\\textheight\}.*|"
                 r"\\setlength\{\\headsep\}.*|\\setlength\{\\footskip\}.*|\\usepackage\[square\]\{natbib\}|\\let\\cite\\citep", "", pre)
    alg = entre(tex, r"\begin{algorithm}", r"\end{algorithm}").replace("[!tb]", "[H]", 1)
    doc = pre.replace(r"\documentclass[a4paper,11pt]{article}", r"\documentclass[11pt]{article}"
                      "\n\\usepackage[paperwidth=16cm,paperheight=12cm,margin=4mm]{geometry}")
    doc += "\\pagestyle{empty}\n\\begin{document}\n" + alg + "\n\\end{document}\n"
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "alg.tex").write_text(doc, encoding="utf8")
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "alg.tex"], cwd=t,
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["pdftocairo", "-png", "-r", "220", "-singlefile", "alg.pdf", "alg"], cwd=t, check=True)
        im = Image.open(Path(t) / "alg.png").convert("RGB")
    caixa = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    m = 12
    im.crop((caixa[0] - m, caixa[1] - m, caixa[2] + m, caixa[3] + m)).save(destino, optimize=True)


def adapta(tex):
    """Cópia do .tex que o pandoc entende: corpo do artigo, macros e resumo como seções."""
    macros = "\n".join(re.findall(r"^\\newcommand.*$", tex, re.M))
    corpo = tex[tex.index(r"\begin{resumo}"):tex.index(r"\bibliographystyle")]
    corpo = (corpo.replace(r"\begin{resumo}", r"\section*{Resumo}").replace(r"\end{resumo}", "")
             .replace(r"\begin{abstract}", r"\section*{Abstract}").replace(r"\end{abstract}", "")
             .replace(r"\begin{palchaves}", r"\textbf{Palavras-chave:} ").replace(r"\end{palchaves}", "")
             .replace(r"\begin{keywords}", r"\textbf{Keywords:} ").replace(r"\end{keywords}", ""))
    corpo = re.sub(r"\\cite\{", r"\\citep{", corpo)  # no PDF, \cite = \citep
    # o MathML do pandoc não numera equações: o número vai numa coluna própria do align, depois
    # da última usada (todas as linhas com o mesmo número de &), e nas remissões vira texto
    rotulos = re.findall(r"\\label\{(eq:[^}]+)\}", corpo)
    for bloco in re.findall(r"\\begin\{align\}.*?\\end\{align\}", corpo, re.S):
        linhas = bloco.split("\\\\")
        cols = max(l.count("&") for l in linhas) + 2
        novo = []
        for l in linhas:
            m = re.search(r"\\label\{(eq:[^}]+)\}", l)
            if m:
                l = l.replace(m.group(0), "&" * (cols - l.count("&")) + f"\\qquad\\text{{({rotulos.index(m.group(1)) + 1})}}")
            novo.append(l)
        corpo = corpo.replace(bloco, "\\\\".join(novo))
    for n, rot in enumerate(rotulos, 1):
        corpo = corpo.replace(f"\\eqref{{{rot}}}", f"({n})")
    corpo = corpo.replace(r"\ref{alg:decoder}", "1")
    corpo = re.sub(r"\\cmidrule(\([a-z]*\))?\{[0-9-]+\}", "", corpo)  # o pandoc o leria como texto
    corpo = re.sub(r"\\includegraphics(\[[^]]*\])?\{figuras/([^}]+)\.pdf\}", r"\\includegraphics{artigo/\2.svg}", corpo)
    alg = entre(corpo, r"\begin{algorithm}", r"\end{algorithm}")
    corpo = corpo.replace(alg, "\\begin{figure}\n\\includegraphics{artigo/algoritmo1.png}\n\\end{figure}\n")
    return f"\\documentclass{{article}}\n{macros}\n\\begin{{document}}\n{corpo}\n\\section*{{Referências}}\n\\end{{document}}\n"


def numera(html):
    """Põe "Tabela N." e "Figura N." nas legendas, na ordem do texto, como no PDF."""
    n = {"table": 0, "figure": 0}
    nome = {"table": "Tabela", "figure": "Figura"}

    def rotulo(m):
        tipo = m.group(1)
        n[tipo] += 1
        return m.group(0) + f'<span class="rotulo">{nome[tipo]} {n[tipo]}.</span> '
    html = re.sub(r"<(table)[^>]*>\s*<caption>(?:<p>)?", rotulo, html)
    return re.sub(r"<(figure)[^>]*>(?:(?!</figure>).)*?<figcaption>(?:<p>)?", rotulo, html, flags=re.S)


PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="Artigo (formato SBPO): modelo tempo-indexado com Gurobi e Random-Key Optimizer no RCPSP da produção de baterias. {autores}.">
<style>
  :root {{ --tinta: #0B1437; --tinta2: #44507A; --papel: #F2F4F8; --laranja: #E46600; --azul: #1E36C9; --grade: #D3D9E6; }}
  * {{ box-sizing: border-box; }}
  html {{ background: var(--papel); color: var(--tinta); }}
  body {{ margin: 0; font: 18px/1.65 Charter, "Bitstream Charter", "Sitka Text", Cambria, Georgia, serif; }}
  .barra {{ position: sticky; top: 0; z-index: 2; background: var(--tinta); color: var(--papel);
    font: 500 15px/1.3 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  .barra div {{ max-width: 46rem; margin: auto; padding: 10px 20px; display: flex; gap: 18px; flex-wrap: wrap; }}
  .barra a {{ color: var(--papel); }}
  main {{ max-width: 46rem; margin: auto; padding: 32px 20px 80px; }}
  header h1 {{ font: 700 clamp(26px, 4.4vw, 36px)/1.2 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; margin: 8px 0 14px; }}
  header p {{ margin: 0; color: var(--tinta2); }}
  .autores {{ font-weight: 600; color: var(--tinta); }}
  h2, h3 {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; line-height: 1.25; margin: 2em 0 .6em; }}
  h2 {{ font-size: 25px; border-top: 1px solid var(--grade); padding-top: 1.2em; }}
  h3 {{ font-size: 20px; }}
  a {{ color: var(--azul); text-underline-offset: 3px; }}
  a:focus-visible {{ outline: 2px solid var(--laranja); outline-offset: 2px; }}
  p {{ hyphens: auto; }}
  figure {{ margin: 2em 0; text-align: center; }}
  figure img {{ max-width: 100%; height: auto; background: #fff; }}
  figure img[src$=".svg"] {{ width: 100%; max-width: 640px; }}
  figcaption, caption {{ font: 15px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: var(--tinta2); text-align: left; margin-top: .6em; }}
  caption {{ caption-side: top; margin: 0 0 .6em; }}
  .rotulo {{ font-weight: 700; color: var(--tinta); }}
  .tabela {{ overflow-x: auto; margin: 2em 0; }}
  table {{ border-collapse: collapse; margin: auto; font: 15px/1.4 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    font-variant-numeric: tabular-nums; }}
  th, td {{ padding: 5px 10px; border-bottom: 1px solid var(--grade); vertical-align: top; }}
  thead th {{ border-bottom: 2px solid var(--tinta); text-align: left; }}
  math[display="block"] {{ overflow-x: auto; overflow-y: hidden; padding: 4px 0; }}
  mtext {{ white-space: nowrap; }}
  mtd {{ padding-top: .25em; padding-bottom: .25em; }}
  #refs > div {{ margin: 0 0 .7em; padding-left: 1.5em; text-indent: -1.5em; font-size: 16px; }}
  .pdf {{ font: 15px system-ui, sans-serif; color: var(--tinta2); }}
</style>
</head>
<body>
<nav class="barra" aria-label="Navegação"><div>
  <a href="./">Slides</a>
  <a href="etapa8-artigo.pdf">PDF do artigo</a>
  <a href="{repo}">Repositório</a>
</div></nav>
<main>
<header>
  <h1>{titulo}</h1>
  <p class="autores">{autores}</p>
  <p>{filiacao}</p>
  <p class="pdf">Versão para leitura no navegador do artigo no formato SBPO. A versão de referência é o <a href="etapa8-artigo.pdf">PDF</a>.</p>
</header>
{corpo}
</main>
</body>
</html>
"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    saida = Path(sys.argv[1]).resolve()
    figs = saida / "artigo"
    figs.mkdir(parents=True, exist_ok=True)
    tex = (AQUI / "artigo.tex").read_text(encoding="utf8")

    for nome in re.findall(r"\\includegraphics(?:\[[^]]*\])?\{figuras/([^}]+)\.pdf\}", tex):
        subprocess.run(["pdftocairo", "-svg", str(AQUI / "figuras" / f"{nome}.pdf"), str(figs / f"{nome}.svg")], check=True)
    algoritmo_png(tex, figs / "algoritmo1.png")
    shutil.copy(AQUI / "artigo.pdf", saida / "etapa8-artigo.pdf")

    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "web.tex"
        src.write_text(adapta(tex), encoding="utf8")
        corpo = subprocess.run(["pandoc", str(src), "-f", "latex", "-t", "html5", "--mathml", "--citeproc", "--shift-heading-level-by=1", "--number-sections",
                                "--bibliography", str(AQUI / "referencias.bib"), "-M", "lang=pt-BR",
                                "-M", "link-citations=true", "--wrap=none"],
                               check=True, capture_output=True, text=True).stdout
    corpo = numera(corpo).replace("<mtable>", '<mtable displaystyle="true">')
    corpo = re.sub(r"<table", '<div class="tabela"><table', corpo).replace("</table>", "</table></div>")
    corpo = corpo.replace('src="artigo/algoritmo1.png"',
                          'src="artigo/algoritmo1.png" alt="Algoritmo 1: decodificador de chaves aleatórias para o RCPSP, '
                          'com lista de prioridades, SSGS e até cinco ciclos de FBI"')
    (saida / "artigo.html").write_text(PAGINA.format(titulo=TITULO, autores=AUTORES, filiacao=FILIACAO,
                                                     repo=REPO, corpo=corpo), encoding="utf8")
    print(f"{saida / 'artigo.html'}: {len(corpo):,} caracteres de conteúdo")


if __name__ == "__main__":
    main()
