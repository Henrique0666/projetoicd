"""Gera relatorio/relatorio_grupoG.pdf a partir de relatorio/relatorio.html com o Chrome.

Faz duas passagens: a primeira serve para saber em que página fica cada título
e a segunda escreve esses números no índice.
"""
import json, os, re, shutil, subprocess, sys, tempfile, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
FONTE = AQUI / "relatorio.html"
SAIDA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "relatorio_grupoG.pdf"
CHROME = os.environ.get("CHROME_BIN") or shutil.which("google-chrome-stable") or shutil.which("google-chrome") or shutil.which("chromium")


def render(html, pdf):
    subprocess.run([CHROME, "--headless=new", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    html.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)


def paginas(pdf):
    texto = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return [[l.strip() for l in p.splitlines()] for p in texto.split("\f")]


html = FONTE.read_text(encoding="utf-8")
titulos = re.findall(r'<h([123]) id="([^"]+)">(.*?)</h\1>', html)
with tempfile.TemporaryDirectory() as t:
    pdf1 = pathlib.Path(t) / "passo1.pdf"
    render(FONTE, pdf1)
    pags = paginas(pdf1)
    mapa, atual = {}, 2          # o índice está na página 2
    for _, ident, texto in titulos:
        texto = re.sub("<[^>]+>", "", texto).strip()
        for i in range(atual, len(pags)):
            if texto in pags[i]:
                mapa[ident] = i + 1
                atual = i
                break
        else:
            print("título não encontrado:", texto)
    tmp = AQUI / ".relatorio_paginas.html"
    tmp.write_text(html.replace("<script>", f"<script>window.PAGINAS = {json.dumps(mapa)};</script>\n<script>", 1), encoding="utf-8")
    try:
        render(tmp, SAIDA)
    finally:
        tmp.unlink()
print(f"{SAIDA}: {len(pags) - 1} páginas")
