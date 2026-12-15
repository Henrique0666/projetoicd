# Predicting Cardiac Diseases in Children (Grupo G)

Gonçalo Bexiga e Henrique Oliveira, Introdução à Ciência de Dados, FCUP 2026/27

## Como ler

* **`relatorio_grupoG.pdf`:** o relatório final (capa, índice, secções numeradas, tabelas e figuras com legenda). Segue a mesma numeração de secções do notebook.
* **`notebooks/projeto_icd_cardiopatias.ipynb`:** o notebook **com o código** (já executado), com a mesma numeração de secções do relatório: qualquer tabela ou gráfico do relatório pode ser encontrado aqui junto do código que o produz.
* `notebooks/projeto_icd_cardiopatias_com_codigo.html`: a versão com código, em HTML, para consultar sem Jupyter.
* `apresentacao/gerar_figuras.py`: script que gera as figuras dos diapositivos (a apresentação em PDF é submetida em separado).
* `relatorio/`: o relatório em HTML, as figuras e os scripts que geram o PDF (`extrair_figuras.py`, `gerar_pdf.py`).

## Como executar

    python -m venv venv && ./venv/bin/pip install -r requirements.txt
    cd notebooks
    ../venv/bin/jupyter nbconvert --to notebook --execute --inplace projeto_icd_cardiopatias.ipynb

* Os dados originais estão em `data/raw/UCMF(5).xls`; o notebook escreve os dados limpos em `data/processed/`.
* A primeira execução demora cerca de 25 minutos (validação cruzada aninhada); os resultados ficam em cache em `data/cache/` e as execuções seguintes demoram poucos minutos.
