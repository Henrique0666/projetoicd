#!/bin/sh
# Recria os ficheiros de entrega a partir do notebook executado e dos diapositivos.
set -e
cd "$(dirname "$0")/.."
CHROME=${CHROME_BIN:-$(command -v google-chrome-stable || command -v google-chrome || command -v chromium || true)}
WEASYPRINT=${WEASYPRINT_BIN:-$(command -v weasyprint || true)}
if [ -z "$CHROME" ] && [ -z "$WEASYPRINT" ]; then
  echo "Chrome/Chromium ou WeasyPrint não encontrado para gerar os PDFs." >&2
  exit 1
fi
T=$(mktemp -d); D="$T/grupoG"
mkdir -p "$D/notebooks" "$D/apresentacao" "$D/data/raw"
cp notebooks/projeto_icd_cardiopatias.ipynb "$D/notebooks/"
./venv/bin/python relatorio/extrair_figuras.py
if [ -n "$CHROME" ]; then
  CHROME_BIN="$CHROME" ./venv/bin/python relatorio/gerar_pdf.py relatorio/relatorio_grupoG.pdf
else
  echo "Aviso: sem Chrome, o relatório PDF não foi gerado de novo (usa-se relatorio/relatorio_grupoG.pdf)." >&2
fi
cp relatorio/relatorio_grupoG.pdf "$D/"
./venv/bin/jupyter nbconvert --to html notebooks/projeto_icd_cardiopatias.ipynb --output-dir "$D/notebooks" --output projeto_icd_cardiopatias_com_codigo
cp apresentacao/gerar_figuras.py "$D/apresentacao/"
mkdir -p "$D/relatorio" && cp -r relatorio/relatorio.html relatorio/extrair_figuras.py relatorio/gerar_pdf.py relatorio/figuras "$D/relatorio/"
cp "data/raw/UCMF(5).xls" "$D/data/raw/"
cp requirements.txt "$D/"
cp entrega/LEIA-ME.md "$D/"
rm -f entrega/grupoG_relatorio_e_codigo.zip
./venv/bin/python -c "
import shutil,sys; shutil.make_archive('entrega/grupoG_relatorio_e_codigo','zip',sys.argv[1],'grupoG')" "$T"
if [ -n "$CHROME" ]; then
  "$CHROME" --headless=new --no-pdf-header-footer --print-to-pdf=entrega/apresentacao_grupoG.pdf file://"$PWD/apresentacao/slides.html" 2>/dev/null
  "$CHROME" --headless=new --no-pdf-header-footer --print-to-pdf=docs/guiao/guiao_apresentacao.pdf file://"$PWD/docs/guiao/guiao_apresentacao.html" 2>/dev/null
else
  "$WEASYPRINT" apresentacao/slides.html entrega/apresentacao_grupoG.pdf
  "$WEASYPRINT" docs/guiao/guiao_apresentacao.html docs/guiao/guiao_apresentacao.pdf
fi
rm -rf "$T"
./venv/bin/python -c "import zipfile; [print(i.filename, i.file_size) for i in zipfile.ZipFile('entrega/grupoG_relatorio_e_codigo.zip').infolist()]"
