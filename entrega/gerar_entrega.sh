#!/bin/sh
# Recria os ficheiros de entrega a partir do notebook executado e dos diapositivos.
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d); D="$T/grupoG"
mkdir -p "$D/notebooks" "$D/apresentacao" "$D/data/raw"
cp notebooks/projeto_icd_cardiopatias.ipynb "$D/notebooks/"
./venv/bin/jupyter nbconvert --to html --no-input notebooks/projeto_icd_cardiopatias.ipynb --output-dir "$D" --output relatorio_grupoG
./venv/bin/jupyter nbconvert --to html notebooks/projeto_icd_cardiopatias.ipynb --output-dir "$D/notebooks" --output projeto_icd_cardiopatias_com_codigo
cp apresentacao/gerar_figuras.py "$D/apresentacao/"
cp "data/raw/UCMF(5).xls" "$D/data/raw/"
cp requirements.txt "$D/"
cp entrega/LEIA-ME.md "$D/"
rm -f entrega/grupoG_relatorio_e_codigo.zip
./venv/bin/python -c "
import shutil,sys; shutil.make_archive('entrega/grupoG_relatorio_e_codigo','zip',sys.argv[1],'grupoG')" "$T"
(cd apresentacao && google-chrome-stable --headless=new --no-pdf-header-footer --print-to-pdf=../entrega/apresentacao_grupoG.pdf slides.html 2>/dev/null)
rm -rf "$T"
./venv/bin/python -c "import zipfile; [print(i.filename, i.file_size) for i in zipfile.ZipFile('entrega/grupoG_relatorio_e_codigo.zip').infolist()]"
