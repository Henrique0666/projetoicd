# Predicting Cardiac Diseases in Children — Grupo G

Gonçalo Bexiga e Henrique Oliveira · Introdução à Ciência de Dados, FCUP 2026/27

## Como ler

* **`relatorio_grupoG.html`** — o relatório: o notebook com o texto, as tabelas e os gráficos, **sem o código**, para se poder seguir o raciocínio sem os detalhes de implementação. Abre em qualquer navegador.
* **`notebooks/projeto_icd_cardiopatias.ipynb`** — o mesmo relatório **com o código** (já executado). A secção e a ordem das células são as mesmas do HTML, por isso qualquer tabela ou gráfico do relatório pode ser encontrado aqui junto do código que o produz.
* `notebooks/projeto_icd_cardiopatias_com_codigo.html` — a versão com código, em HTML, para consultar sem Jupyter.
* `apresentacao/gerar_figuras.py` — script que gera as figuras dos diapositivos (a apresentação em PDF é submetida em separado).

## Como executar

    python -m venv venv && ./venv/bin/pip install -r requirements.txt
    cd notebooks
    PYTHONHASHSEED=0 ../venv/bin/jupyter nbconvert --to notebook --execute --inplace projeto_icd_cardiopatias.ipynb

* Os dados originais estão em `data/raw/UCMF(5).xls`; o notebook escreve os dados limpos em `data/processed/`.
* A primeira execução demora ~30 minutos (validação cruzada aninhada); os resultados ficam em cache em `data/cache/` e as execuções seguintes demoram ~4 minutos.
* `PYTHONHASHSEED=0` só é necessário para reproduzir exatamente a estrutura da rede bayesiana aprendida por *Hill Climbing* (ver Secção 4.5.2).
