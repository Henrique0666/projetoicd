# Predicting Cardiac Diseases in Children (ICD)

Projeto prático da unidade curricular de **Introdução à Ciência de Dados (ICD)**, Mestrado em Inteligência Artificial (FCUP/FEUP, Universidade do Porto).

**Grupo G:** Gonçalo Bexiga e Henrique Oliveira  
**Entrega:** 15 de dezembro de 2026  
**Apresentação:** 16 de dezembro de 2026

---

## Objetivo

Identificar as variáveis mais importantes para distinguir crianças com patologia cardíaca (`NORMAL X ANORMAL`) e comparar modelos de classificação (árvore de decisão, SVM, redes bayesianas e outros), a partir de 17 873 registos de consultas de cardiologia pediátrica do Real Hospital Português (Recife, Brasil).

## Principais resultados

* Depois do pré-processamento ficam **9 231 crianças dos 2 aos 19 anos** (35,1% anormais). Seguindo as indicações da docente, o `MOTIVO2` e os registos sem peso ou altura foram removidos, os modelos que aceitam valores em falta (árvore, Random Forest, redes bayesianas) usam-nos sem preenchimento, e as métricas são calculadas sobre as previsões juntas.
* O **sopro** explica 62% da incerteza do diagnóstico (informação mútua normalizada); sozinho dá AUC 0,91.
* Seguem-se o **motivo da consulta**, a **frequência cardíaca** e a **2.ª bulha (B2)**. **Sem sopro, a B2 é o sinal mais importante.**
* A importância aparente do peso e da altura é sobretudo um **efeito da idade**; sexo, IMC e tensão arterial quase não interessam.
* Comparámos 6 modelos (árvore de decisão, SVM, Naive Bayes, TAN, regressão logística, Random Forest) com validação cruzada aninhada. Melhor AUC: **0,948** com todas as crianças (Random Forest; a regressão logística fica a 0,006) e **0,71** nas crianças sem sopro.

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
    │   ├── guiao/                               # guião da apresentação: o que dizer, perguntas prováveis, conceitos (PDF)
    │   └── explicacao/                          # documento interno antigo (anterior à simplificação)
    ├── AGENTS.md
    ├── requirements.txt
    └── README.md

## Como executar

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    jupyter nbconvert --to notebook --execute --inplace notebooks/projeto_icd_cardiopatias.ipynb

* A **primeira execução demora cerca de 25 minutos** (validação cruzada aninhada das SVM); os resultados ficam em `data/cache/` e as execuções seguintes demoram poucos minutos.
* As figuras da apresentação geram-se depois de executar o notebook: `python apresentacao/gerar_figuras.py`.
* Os PDFs (apresentação e guião) foram gerados a partir do HTML com o Chrome em modo *headless* (`--print-to-pdf`).

## Estrutura do relatório

1. **Dados em bruto:** tipos de variáveis (escala de medida), auditoria de qualidade (omissos e o seu mecanismo, erro sistemático da IDADE, valores impossíveis, categorias inconsistentes, duplicados) e lista de alterações.
2. **Pré-processamento:** idade recalculada pelas datas, critério de inclusão (≥ 2 anos), faixas etárias do Paper #2, limpeza fisiológica (limites + regra 3×IQR por idade), remoção do `MOTIVO2` e dos registos sem peso ou altura, IMC por percentis da DGS e tensão arterial pelo *Fourth Report*.
3. **Descrição dos dados limpos:** distribuições por classe, confundimento pela idade, correlações, grupo excluído.
4. **Análise:** bivariada (testes e medidas de efeito), informação mútua (univariada e mRMR), *clustering* com distância de Gower e k-medoides, seleção de variáveis (filtro, *embedded*, *wrapper*, consenso, *odds ratios*), modelos preditivos com validação cruzada aninhada, interpretação (árvore, rede bayesiana TAN, SHAP).
5. **Discussão e conclusões:** comparação com o fluxograma clínico e com o Paper #2, escolha do modelo, limitações e referências.

## Organização do trabalho no git

Cada secção foi desenvolvida num *branch* próprio (`seccao1`, `correcoes-seccao2`, `seccao3`, `seccao4-*`, `seccao5`, `revisao`, `apresentacao`, `documentacao`, `indicacoes-professora`, `entrega-final`, `simplificacao`) e integrada no `main` com *merge* explícito.
