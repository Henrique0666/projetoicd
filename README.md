# Predicting Cardiac Diseases in Children — ICD

Projeto prático da unidade curricular de **Introdução à Ciência de Dados (ICD)**, Mestrado em Inteligência Artificial (FCUP/FEUP, Universidade do Porto).

**Grupo G:** Gonçalo Bexiga, Henrique Oliveira · **Entrega:** 15 de dezembro de 2026 · **Apresentação:** 16 de dezembro de 2026

---

## Objetivo

Identificar as variáveis mais importantes para distinguir crianças com patologia cardíaca (`NORMAL X ANORMAL`) e comparar modelos de classificação (árvore de decisão, SVM, redes bayesianas e outros), a partir de 17 873 registos de consultas de cardiologia pediátrica do Real Hospital Português (Recife, Brasil).

## Principais resultados

* Depois do pré-processamento ficam **9 231 registos de crianças dos 2 aos 19 anos** (35,1% anormais). Seguindo as indicações da docente, o `MOTIVO2` e os registos sem peso ou altura foram removidos, os modelos que toleram omissos (árvores, *ensembles*, redes bayesianas) usam-nos sem imputação e as métricas são calculadas sobre as previsões agregadas.
* O **sopro** explica 62% da incerteza do diagnóstico (informação mútua normalizada 0,62; 0,61 no Paper #2); sozinho dá AUC 0,91.
* Seguem-se o **motivo da consulta**, a **frequência cardíaca** e a **2.ª bulha (B2)**. **Sem sopro, a B2 é o sinal mais importante.**
* A importância aparente do peso e da altura é sobretudo um **efeito da idade**; sexo, IMC e tensão arterial quase não interessam.
* Melhor AUC (validação cruzada aninhada): **0,948** com todas as variáveis (Random Forest; regressão logística 0,942, diferença clinicamente desprezável) e **≈ 0,71** nas crianças sem sopro. Os resultados da SVM do Paper #2 são reproduzidos (93% de acerto, sensibilidade 0,84, especificidade 0,98).

## Estrutura do repositório

    projetoicd/
    ├── data/
    │   ├── raw/UCMF(5).xls                      # dados originais (nunca alterados)
    │   ├── processed/ucmf_cleaned.csv           # dados limpos (9 231 crianças, 2-19 anos), exportados pela Secção 2
    │   ├── processed/ucmf_menores2_cleaned.csv  # grupo < 2 anos (análise de sensibilidade)
    │   └── cache/                               # cache da validação cruzada (não versionada)
    ├── notebooks/
    │   └── projeto_icd_cardiopatias.ipynb       # RELATÓRIO: código + explicações + resultados
    ├── apresentacao/
    │   ├── slides.html                          # diapositivos (fonte)
    │   ├── gerar_figuras.py                     # gera as figuras dos diapositivos
    │   └── figuras/
    ├── entrega/                                 # ficheiros a submeter no Moodle
    │   ├── grupoG_relatorio_e_codigo.zip        # relatório (HTML sem código) + notebook + script + dados + instruções
    │   ├── apresentacao_grupoG.pdf              # apresentação: submetida EM SEPARADO, só em PDF
    │   └── gerar_entrega.sh                     # recria os ficheiros acima
    ├── docs/
    │   ├── t1-V1.pdf                            # enunciado
    │   ├── imc_sandra.pdf, blood_pressure_children.pdf, fluxoConsultaCardiologica.pdf, ...
    │   ├── papers/                              # Paper #2 (CBMS 2013) e artigo sobre qualidade de dados clínicos
    │   ├── aulas/                               # slides e exercícios das aulas
    │   └── explicacao/                          # documento interno: todas as decisões, alternativas e porquês (PDF)
    ├── AGENTS.md
    ├── requirements.txt
    └── README.md

## Como executar

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    PYTHONHASHSEED=0 jupyter nbconvert --to notebook --execute --inplace notebooks/projeto_icd_cardiopatias.ipynb

* `PYTHONHASHSEED=0` torna reprodutível a estrutura da rede bayesiana aprendida por *Hill Climbing* (o pgmpy desempata estruturas com o mesmo BIC pela ordem de iteração de conjuntos).
* A **primeira execução demora ~20–30 minutos** (validação cruzada aninhada das SVM); os resultados ficam em `data/cache/` e as execuções seguintes demoram ~4 minutos.
* As figuras da apresentação geram-se depois de executar o notebook: `python apresentacao/gerar_figuras.py`.
* Os PDFs (apresentação e documento explicativo) foram gerados a partir do HTML com o Chrome em modo *headless* (`--print-to-pdf`).

## Estrutura do relatório

1. **Dados em bruto** — tipos de variáveis (escala de medida), auditoria de qualidade (omissos e o seu mecanismo, erro sistemático da IDADE, valores impossíveis, categorias inconsistentes, duplicados) e lista de alterações.
2. **Pré-processamento** — idade recalculada pelas datas, critério de inclusão (≥ 2 anos), faixas etárias do Paper #2, limpeza fisiológica (limites + regra 3×IQR por idade), remoção do `MOTIVO2` e dos registos sem peso ou altura, IMC por percentis da DGS e tensão arterial pelo *Fourth Report*.
3. **Descrição dos dados limpos** — distribuições por classe, confundimento pela idade, correlações, grupo excluído.
4. **Análise** — bivariada (testes e medidas de efeito), informação mútua (univariada e mRMR), *clustering* com distância de Gower, seleção de atributos (filtro, *embedded*, *wrapper*, consenso, *odds ratios*), modelos preditivos com validação cruzada aninhada, interpretação (árvore, rede bayesiana, SHAP, limiar de decisão).
5. **Discussão e conclusões** — comparação com o fluxograma clínico e com o Paper #2, escolha do modelo, limitações e referências.

## Organização do trabalho no git

Cada secção foi desenvolvida num *branch* próprio (`seccao1`, `correcoes-seccao2`, `seccao3`, `seccao4-*`, `seccao5`, `revisao`, `apresentacao`, `documentacao`, `indicacoes-professora`) e integrada no `main` com *merge* explícito.
