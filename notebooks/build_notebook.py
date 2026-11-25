"""Gera notebooks/projeto_icd_cardiopatias.ipynb a partir das células definidas aqui.

Uso: venv/bin/python notebooks/build_notebook.py
Editar o conteúdo aqui (ou diretamente no notebook, depois de gerado).
"""
from pathlib import Path

import nbformat as nbf

cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip("\n")))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip("\n")))


# =============================================================================
# Capa
# =============================================================================
md(r"""
# Predicting Cardiac Diseases in Children

**Introdução à Ciência de Dados — FCUP 2026/2027 · Grupo G**

Objetivo: identificar, com métodos de *feature importance*, as variáveis mais preditivas de patologia cardíaca
(`NORMAL X ANORMAL`) em crianças e adolescentes (0–19 anos) observados no Real Hospital Português (Recife, Brasil),
e construir e comparar modelos preditivos (Árvores de Decisão, SVM, Redes Bayesianas).

O trabalho segue as fases do CRISP-DM e a estrutura pedida no enunciado:

1. Dados em bruto
2. Pré-processamento
3. Descrição básica dos dados pré-processados
4. Análise (bivariada, multivariada, modelos preditivos, comparação)
5. Discussão e conclusões

Referência principal: Ferreira *et al.*, *Knowledge on Heart Condition of Children based on Demographic and
Physiological Features*, IEEE CBMS 2013 (`docs/papers/`), que analisou 7199 crianças deste mesmo hospital.
""")

code(r"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*xlrd.*")  # o ficheiro é .xls antigo; xlrd continua a ser o leitor adequado
pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 160)
sns.set_theme(style="whitegrid", context="notebook")

RANDOM_STATE = 42
DATA_RAW = Path("../data/raw/UCMF(5).xls")
DATA_PROCESSED = Path("../data/processed")
""")

# =============================================================================
# 1. Dados em bruto
# =============================================================================
md(r"""
---
# 1. Dados em bruto

Nesta secção os dados são analisados **tal como foram recebidos**, sem qualquer correção. O objetivo é
(i) classificar cada variável quanto ao seu tipo, (ii) fazer uma auditoria de qualidade e uma análise
preliminar que revele inconsistências, ruído, valores omissos e duplicados, e (iii) chegar a uma lista
justificada das alterações a efetuar no pré-processamento.

## 1.1 Leitura e visão geral
""")

code(r"""
raw = pd.read_excel(DATA_RAW)
print("Folhas do ficheiro:", pd.ExcelFile(DATA_RAW).sheet_names)
print("Dimensão:", raw.shape)
raw.head()
""")

code(r"""
# Tipos com que o pandas leu cada coluna e tipos Python efetivamente presentes em cada célula.
# Colunas com mais de um tipo Python indicam valores mal formatados (texto em colunas numéricas, datas como números...).
tipos = pd.DataFrame({
    "dtype pandas": raw.dtypes.astype(str),
    "tipos presentes": raw.apply(lambda s: ", ".join(sorted({type(v).__name__ for v in s.dropna()}))),
    "valores distintos": raw.nunique(),
    "exemplo": raw.apply(lambda s: s.dropna().iloc[0] if s.notna().any() else None),
})
tipos
""")

md(r"""
Observações imediatas:

* `IDADE`, `FC`, `Atendimento` e `DN` misturam tipos (números e texto) — sinal de erros de introdução ou de exportação do Excel.
* `Peso`, `Altura`, `IMC` e as pressões arteriais foram lidas como numéricas, mas isso não garante que os valores sejam plausíveis.
* As restantes variáveis são categóricas (texto).

## 1.2 Dicionário de dados e tipo de cada variável

Como lembrado nas aulas, **o tipo de escala de medida não é o mesmo que o `dtype` do pandas**: é ele que determina
que estatísticas, medidas de (dis)semelhança e métodos podem ser aplicados a cada variável.
""")

md(r"""
| Variável | Descrição | Tipo (escala) | Observações |
|---|---|---|---|
| `ID` | identificador anonimizado do paciente | nominal (identificador) | sem valor preditivo; a remover |
| `Peso` | peso (kg) | numérica contínua, **razão** | zero absoluto com significado |
| `Altura` | altura (cm) | numérica contínua, **razão** | |
| `IMC` | índice de massa corporal (kg/m²) | numérica contínua, **razão** | derivada de `Peso` e `Altura`; em crianças interpreta-se por **percentil para a idade e sexo** |
| `Atendimento` | data da consulta | temporal, **intervalar** | diferenças entre datas têm significado; razões não |
| `DN` | data de nascimento | temporal, **intervalar** | |
| `IDADE` | idade (anos) | numérica contínua, **razão** | derivável de `Atendimento − DN`; em pediatria agrupa-se em faixas etárias (ordinal) |
| `Convenio` | seguro de saúde | nominal | elevada cardinalidade; sem relação clínica esperada |
| `PULSOS` | caracterização dos pulsos | nominal | ex.: normais, amplos, femorais diminuídos |
| `PA SISTOLICA` | pressão arterial sistólica (mmHg) | numérica contínua, **razão** | |
| `PA DIASTOLICA` | pressão arterial diastólica (mmHg) | numérica contínua, **razão** | |
| `PPA` | classificação da pressão arterial (a partir de PAS/PAD, sexo, idade e altura) | **ordinal** | Normal < Pré-hipertensão < HAS-1 < HAS-2 |
| `NORMAL X ANORMAL` | ausência/presença de patologia cardíaca | **binária** (variável alvo) | |
| `B2` | tipo de segunda bulha cardíaca | nominal | normal, hiperfonética, desdobramento fixo, única |
| `SOPRO` | tipo de sopro | nominal | ausente, sistólico, diastólico, contínuo |
| `FC` | frequência cardíaca (bpm) | numérica discreta, **razão** | |
| `HDA 1` | história da doença atual 1 (sintoma principal) | nominal | |
| `HDA2` | história da doença atual 2 | nominal | |
| `SEXO` | sexo do paciente | binária (nominal) | |
| `MOTIVO1` | primeiro motivo de encaminhamento | nominal | códigos numéricos no texto são rótulos, não números |
| `MOTIVO2` | segundo motivo de encaminhamento | nominal | os códigos dependem de `MOTIVO1` (subcategoria) |
""")

md(r"""
## 1.3 Auditoria de qualidade dos dados

### 1.3.1 Valores omissos

Contamos como omisso apenas o que o Excel deixou vazio. Valores como `#VALUE!` ou `Não Calculado` são
tratados mais abaixo, porque **não são o mesmo tipo de ausência**.
""")

code(r"""
omissos = pd.DataFrame({
    "n omissos": raw.isna().sum(),
    "% omissos": (raw.isna().mean() * 100).round(1),
}).sort_values("% omissos", ascending=False)

fig, ax = plt.subplots(figsize=(8, 6))
sns.barplot(x=omissos["% omissos"], y=omissos.index, ax=ax, color="steelblue")
ax.axvline(50, color="red", ls="--", label="50%")
ax.set_xlabel("% de valores omissos")
ax.set_ylabel("")
ax.set_title("Valores omissos por variável (dados em bruto)")
ax.legend()
plt.tight_layout()
plt.show()
omissos.T
""")

md(r"""
Os omissos raramente acontecem por acaso. Para perceber o **mecanismo** (MCAR, MAR ou MNAR — Rubin, 1976) vemos
quais variáveis faltam **em conjunto** (a ideia de um *UpSet plot*) e se a ausência depende de outras variáveis.
""")

code(r"""
cols_na = omissos.index[omissos["n omissos"] > 0].drop("HDA2")  # HDA2 está quase sempre em falta
padroes = (raw[cols_na].isna()
           .apply(lambda r: " + ".join(c for c in cols_na if r[c]) or "(nenhum omisso)", axis=1)
           .value_counts())
padroes.head(12).to_frame("n linhas")
""")

code(r"""
clinicas = ["NORMAL X ANORMAL", "SOPRO", "B2", "PULSOS", "MOTIVO1"]
sem_exame = raw[clinicas].isna().all(axis=1)
print(f"Registos sem nenhuma das variáveis clínicas {clinicas}: {sem_exame.sum()}")
print(f"Registos sem variável alvo: {raw['NORMAL X ANORMAL'].isna().sum()}")
""")

code(r"""
# A ausência de pressão arterial depende da idade? (pressão arterial não é medida rotineiramente em bebés)
idade_num = pd.to_numeric(raw["IDADE"], errors="coerce")
faixa = pd.cut(idade_num, [0, 1, 2, 6, 10, 14, 19], right=False,
               labels=["<1", "1-2", "2-6", "6-10", "10-14", "14-19"])
(raw["PA SISTOLICA"].isna().groupby(faixa, observed=True).mean().mul(100).round(1)
 .to_frame("% PAS omissa").T)
""")

md(r"""
* 773 registos não têm **nenhuma** das variáveis clínicas (`NORMAL X ANORMAL`, `SOPRO`, `B2`, `PULSOS`, `MOTIVO1`):
  são registos de consulta **sem exame registado**. No total, 1168 registos não têm a variável alvo e, por isso,
  não servem para aprendizagem supervisionada.
* A pressão arterial falta em ~43% dos casos, mas a ausência é **fortemente dependente da idade** (quase sempre falta
  nos bebés). Os omissos são **MAR**, não MCAR: imputar com a média global seria errado.
* `HDA2` falta em 96% dos registos — é uma segunda queixa, que só existe quando há duas. Aqui a ausência tem significado
  ("sem segunda queixa"), mas a variável é demasiado esparsa para ser útil.

### 1.3.2 Valores não numéricos em variáveis numéricas
""")

code(r"""
def nao_numericos(s):
    # Valores que não podem ser convertidos para número.
    conv = pd.to_numeric(s, errors="coerce")
    return s[conv.isna() & s.notna()]

for col in ["IDADE", "FC", "Peso", "Altura", "IMC", "PA SISTOLICA", "PA DIASTOLICA"]:
    nn = nao_numericos(raw[col])
    print(f"{col:14s} {len(nn):4d} valores não numéricos", dict(nn.value_counts().head(8)) if len(nn) else "")
""")

md(r"""
* `IDADE` tem 120 erros `#VALUE!` — o cálculo da fórmula falhou no Excel (tipicamente por uma data inválida).
* `FC` tem 16 valores escritos como **intervalos** (`"80-90"`, `"156 a 168"`). Uma hipótese razoável é substituí-los
  pelo ponto médio quando o intervalo é estreito; em alternativa, considerá-los omissos.

### 1.3.3 Datas

As datas foram exportadas com **ano em dois dígitos** (`dd/mm/aa`) e algumas foram guardadas como o
**número de série do Excel** (dias desde 30/12/1899). Ler `aa` sem cuidado é perigoso: o pandas interpreta
`66` como 2066.
""")

code(r"""
def parse_data(s, ano_max=2012):
    # Converte datas dd/mm/aa (texto) ou número de série do Excel para datetime.
    # Anos de dois dígitos posteriores a `ano_max` são levados para o século XX.
    texto = s.where(s.map(lambda v: isinstance(v, str)))
    d = pd.to_datetime(texto, format="%d/%m/%y", errors="coerce")
    d = d.where(d.dt.year <= ano_max, d - pd.DateOffset(years=100))
    serie = pd.to_numeric(s.where(s.map(lambda v: isinstance(v, (int, float)))), errors="coerce")
    d_excel = pd.to_datetime("1899-12-30") + pd.to_timedelta(serie, unit="D")
    return d.fillna(d_excel)

for col in ["Atendimento", "DN"]:
    texto = raw[col].map(lambda v: isinstance(v, str)).sum()
    numero = raw[col].map(lambda v: isinstance(v, (int, float)) and not pd.isna(v)).sum()
    print(f"{col}: {texto} em texto dd/mm/aa, {numero} como número de série do Excel, {raw[col].isna().sum()} omissos")

atend = parse_data(raw["Atendimento"])
dn = parse_data(raw["DN"])
print("\nAno de atendimento:")
print(atend.dt.year.value_counts().sort_index().to_string())
""")

md(r"""
O hospital registou consultas sobretudo entre **2003 e 2010**. Datas de atendimento anteriores a 2003 (incluindo 1923)
são erros de introdução. Vamos agora comparar a `IDADE` registada com a idade calculada a partir das datas.
""")

code(r"""
idade_calc = (atend - dn).dt.days / 365.25
comp = pd.DataFrame({"IDADE": idade_num, "idade_calc": idade_calc}).dropna()
comp["razao"] = comp["IDADE"] / comp["idade_calc"]

validos = comp[(comp["idade_calc"] > 0.5) & (comp["IDADE"] > 0)]
print(f"Idade calculada negativa (nascimento depois da consulta): {(idade_calc < 0).sum()}")
print(f"IDADE registada negativa: {(idade_num < 0).sum()}   |   IDADE > 19 anos: {(idade_num > 19).sum()}")
print(f"Razão IDADE / idade_calc (idade_calc > 0.5): mediana = {validos['razao'].median():.4f}, "
      f"IQR = [{validos['razao'].quantile(.25):.4f}, {validos['razao'].quantile(.75):.4f}]")

fig, ax = plt.subplots(figsize=(6, 5))
amostra = validos.sample(3000, random_state=RANDOM_STATE)
ax.scatter(amostra["idade_calc"], amostra["IDADE"], s=4, alpha=.4)
ax.plot([0, 20], [0, 20], color="red", lw=1, label="y = x")
ax.set_xlim(0, 20); ax.set_ylim(0, 22)
ax.set_xlabel("idade calculada a partir das datas (anos)")
ax.set_ylabel("IDADE registada")
ax.set_title("IDADE registada vs. idade calculada")
ax.legend()
plt.show()
""")

md(r"""
A `IDADE` registada está **sistematicamente ~3.7% acima** da idade calculada a partir das datas (razão mediana ≈ 1.037,
com dispersão muito pequena). Isto sugere que a idade foi calculada no Excel com uma fórmula diferente da usual
(por exemplo, dividindo os dias por ~352 em vez de 365.25). Há ainda idades negativas, idades acima de 19 anos e
nascimentos posteriores à consulta.

**Decisão a tomar no pré-processamento:** recalcular a idade a partir de `Atendimento − DN` (quando as duas datas são
plausíveis) em vez de confiar na coluna `IDADE`.

### 1.3.4 Valores impossíveis ou suspeitos nas variáveis numéricas

Como referência de plausibilidade usamos os limites observados no estudo de Ferreira *et al.* (2013) sobre este hospital
(crianças com ≥ 2 anos) e o conhecimento clínico pediátrico. Valores **impossíveis** (peso negativo, altura zero)
são erros; valores **raros mas possíveis** (uma criança com 150 kg) são investigados, não apagados automaticamente.
""")

code(r"""
num = pd.DataFrame({
    "Peso": raw["Peso"],
    "Altura": raw["Altura"],
    "IMC": raw["IMC"],
    "IDADE": idade_num,
    "PA SISTOLICA": raw["PA SISTOLICA"],
    "PA DIASTOLICA": raw["PA DIASTOLICA"],
    "FC": pd.to_numeric(raw["FC"], errors="coerce"),
})
num.describe(percentiles=[.01, .25, .5, .75, .99]).T.round(1)
""")

code(r"""
regras = {
    "Peso <= 0": raw["Peso"] <= 0,
    "Peso > 150 kg": raw["Peso"] > 150,
    "Altura == 0": raw["Altura"] == 0,
    "Altura entre 0 e 40 cm": (raw["Altura"] > 0) & (raw["Altura"] < 40),
    "Altura > 200 cm": raw["Altura"] > 200,
    "IMC == 0": raw["IMC"] == 0,
    "IMC > 60": raw["IMC"] > 60,
    "IDADE < 0": idade_num < 0,
    "IDADE > 19": idade_num > 19,
    "PAS < 50 mmHg": raw["PA SISTOLICA"] < 50,
    "PAS > 200 mmHg": raw["PA SISTOLICA"] > 200,
    "PAD < 20 mmHg": raw["PA DIASTOLICA"] < 20,
    "PAD >= PAS": raw["PA DIASTOLICA"] >= raw["PA SISTOLICA"],
    "FC < 40 bpm": num["FC"] < 40,
    "FC > 220 bpm": num["FC"] > 220,
}
pd.Series({k: int(v.sum()) for k, v in regras.items()}, name="n registos").to_frame()
""")

md(r"""
* `Peso = 0` e `Altura = 0` (milhares de casos) são, quase certamente, **"não medido" codificado como zero** — são
  omissos disfarçados, não valores reais. O mesmo se aplica a `IMC = 0`.
* Os restantes casos (peso negativo, PAS de 990 ou 10 mmHg, FC de 9288 bpm) são erros de introdução evidentes
  (provavelmente um dígito a mais ou a menos).

O `IMC` é uma variável derivada, por isso podemos verificar se é coerente com `Peso / Altura²`:
""")

code(r"""
imc_calc = raw["Peso"] / (raw["Altura"] / 100) ** 2
ok = (raw["Peso"] > 0) & (raw["Altura"] > 0) & raw["IMC"].notna() & (raw["IMC"] > 0)
dif = (raw.loc[ok, "IMC"] - imc_calc[ok]).abs()
print(f"IMC registado disponível e com Peso/Altura válidos: {ok.sum()} casos")
print(f"|IMC registado - IMC calculado| <= 1: {(dif <= 1).mean():.1%}   |   > 5: {(dif > 5).sum()} casos")
print(f"Casos com Peso e Altura válidos mas IMC em falta ou zero: "
      f"{((raw['Peso'] > 0) & (raw['Altura'] > 0) & ~ok).sum()}")
print("Valores distintos de IMC (amostra):", sorted(raw["IMC"].dropna().unique())[:15])
""")

md(r"""
O IMC registado é **coerente** com `Peso / Altura²`, mas está **arredondado à unidade**, e falta exatamente nos casos em
que peso ou altura são zero (isto é, não foram medidos). Ainda assim há IMC entre 2 e 9 (26 casos), fisiologicamente
implausíveis, que resultam de alturas ou pesos errados. É preferível **recalculá-lo** a partir de `Peso` e `Altura`
(ganhando resolução) e, depois, classificá-lo por **percentil para a idade e sexo**
(tabelas da DGS em `docs/imc_sandra.pdf`): em crianças, um IMC de 18 pode ser normal aos 12 anos e obesidade aos 4.

### 1.3.5 Inconsistências nas variáveis categóricas
""")

code(r"""
categoricas = ["NORMAL X ANORMAL", "SEXO", "SOPRO", "B2", "PULSOS", "PPA", "HDA 1", "HDA2", "MOTIVO1", "MOTIVO2"]
for col in categoricas:
    print(f"--- {col}")
    print(raw[col].value_counts(dropna=False).to_string(), "\n")
""")

md(r"""
Problemas encontrados:

| Variável | Problema | Exemplo |
|---|---|---|
| `NORMAL X ANORMAL` | grafias diferentes para a mesma classe | `Anormal` / `anormal`; `Normal` / `Normais` |
| `SEXO` | grafias diferentes; categoria `Indeterminado` (1417 casos) | `M` / `Masculino` / `masculino`; `F` / `Feminino` |
| `SOPRO` | maiúsculas/minúsculas e acentos | `Sistólico` / `sistólico`; `Contínuo` / `contínuo` |
| `PULSOS` | maiúsculas/minúsculas e espaços | `Normais` / `NORMAIS`; `Diminuídos ` (espaço final) |
| `PPA` | erro do Excel e categoria de "não calculado" | `#VALUE!` (1496), `Não Calculado` (9081) |
| `MOTIVO2` | os códigos numéricos repetem-se entre categorias distintas | `5 - Cirurgia` e `5 - Atividade física` |

`Indeterminado` em `SEXO` é invulgar. Cruzando com o alvo:
""")

code(r"""
pd.crosstab(raw["SEXO"].fillna("(vazio)"), raw["NORMAL X ANORMAL"].fillna("(vazio)"), margins=True)
""")

md(r"""
Mais de metade dos `Indeterminado` (748 de 1417) está nos registos sem variável alvo: parece ser o **valor por omissão
do sistema** quando o formulário ficou por preencher, e não um sexo realmente indeterminado. Depois de removidos os
registos sem alvo, os restantes `Indeterminado` serão tratados como sexo desconhecido.
""")

code(r"""
# Relação entre PPA e a disponibilidade das pressões arteriais
pd.crosstab(raw["PPA"].fillna("(vazio)"), raw["PA SISTOLICA"].notna().map({True: "PAS registada", False: "PAS em falta"}))
""")

md(r"""
* `Não Calculado` aparece **também em 2495 casos com PAS registada**, e `#VALUE!` em 352 casos com PAS. Nestes casos a
  `PPA` pode ser **recalculada** com as tabelas pediátricas de pressão arterial (`docs/blood_pressure_children.pdf`),
  que dependem de sexo, idade e percentil de altura.
* Quando a PAS está em falta, `PPA` não pode ser calculada — aqui `Não Calculado` é, de facto, um omisso.

### 1.3.6 Registos duplicados
""")

code(r"""
sem_id = raw.drop(columns="ID")
dup_total = sem_id.duplicated(keep=False)
print(f"Linhas exatamente iguais (com ID): {raw.duplicated().sum()}")
print(f"Linhas iguais ignorando o ID: {sem_id.duplicated().sum()} cópias extra "
      f"({dup_total.sum()} linhas envolvidas)")

vazias = sem_id[["NORMAL X ANORMAL", "SOPRO", "B2", "MOTIVO1"]].isna().all(axis=1)
print(f"...das quais com o exame clínico todo vazio: {(sem_id.duplicated() & vazias).sum()}")
raw[dup_total].sort_values(["DN", "Atendimento", "Peso"]).head(6)
""")

md(r"""
O `ID` é único por linha, mas há **1020 linhas que repetem integralmente outra linha** (exceto o ID). Parte destas
são registos quase vazios (sem exame), que se tornam "iguais" por terem quase tudo em falta; as restantes são
provavelmente o mesmo atendimento introduzido duas vezes. Duplicados inflacionam a importância dos casos repetidos e,
se ficarem em lados diferentes de uma divisão treino/teste, enviesam a avaliação dos modelos.

## 1.4 Análise preliminar (dados em bruto)

### 1.4.1 Variável alvo
""")

code(r"""
alvo = raw["NORMAL X ANORMAL"].fillna("(omisso)")
fig, ax = plt.subplots(figsize=(6, 3))
vc = alvo.value_counts()
sns.barplot(x=vc.values, y=vc.index, ax=ax, color="steelblue")
for i, v in enumerate(vc.values):
    ax.text(v, i, f" {v} ({v / len(alvo):.1%})", va="center")
ax.set_xlabel("n registos"); ax.set_ylabel("")
ax.set_title("NORMAL X ANORMAL (dados em bruto)")
ax.set_xlim(0, vc.max() * 1.3)
plt.show()
""")

md(r"""
Entre os casos com alvo conhecido, ~40% são anormais: as classes estão **moderadamente desequilibradas**. Por isso a
*accuracy* (ou a taxa de erro) não chega para avaliar os modelos — um classificador que diga sempre "Normal" acerta ~60%
sem detetar um único doente. Vamos usar sensibilidade, especificidade, AUC-ROC e curvas Precision-Recall.

### 1.4.2 Distribuição das variáveis numéricas
""")

code(r"""
fig, axes = plt.subplots(len(num.columns), 2, figsize=(12, 3 * len(num.columns)),
                         gridspec_kw={"width_ratios": [2, 1]})
for (col, s), (ax_h, ax_b) in zip(num.items(), axes):
    s = s.dropna()
    sns.histplot(s, bins=60, ax=ax_h, color="steelblue")
    ax_h.set_title(f"{col}: histograma (n = {len(s)})")
    sns.boxplot(x=s, ax=ax_b, color="lightsteelblue", fliersize=2)
    ax_b.set_title(f"{col}: boxplot")
plt.tight_layout()
plt.show()
""")

md(r"""
Nos dados em bruto os gráficos são dominados pelos erros: a escala do `IMC`, da `PA SISTOLICA` e da `FC` é esmagada por
meia dúzia de valores absurdos (848, 990, 9288), e o pico em zero de `Peso`, `Altura` e `IMC` corresponde aos "não medidos".
Para ver a forma real das distribuições, repetimos os gráficos **apenas dentro de limites plausíveis** (só para visualização;
nada é removido aqui).
""")

code(r"""
limites_visuais = {"Peso": (0.5, 150), "Altura": (40, 200), "IMC": (8, 50), "IDADE": (0, 19),
                   "PA SISTOLICA": (50, 200), "PA DIASTOLICA": (20, 130), "FC": (40, 220)}

fig, axes = plt.subplots(2, 4, figsize=(16, 7))
for ax, (col, (lo, hi)) in zip(axes.flat, limites_visuais.items()):
    s = num[col]
    s = s[(s > lo) & (s <= hi)]
    sns.histplot(s, bins=40, kde=True, ax=ax, color="steelblue")
    ax.axvline(s.mean(), color="red", lw=1, label=f"média {s.mean():.1f}")
    ax.axvline(s.median(), color="black", lw=1, ls="--", label=f"mediana {s.median():.1f}")
    ax.set_title(f"{col} em [{lo}, {hi}]  (n = {len(s)})")
    ax.legend(fontsize=8)
axes.flat[-1].axis("off")
plt.tight_layout()
plt.show()
""")

md(r"""
* `Peso` e `IDADE` têm **assimetria positiva** (muitas crianças pequenas, cauda longa até à adolescência); a média fica
  acima da mediana.
* `Altura` é bimodal: bebés (~50–80 cm) e crianças em idade escolar.
* `PA SISTOLICA`, `PA DIASTOLICA` e `IMC` mostram **preferência por valores redondos** (100, 110, 60, 70 mmHg; IMC inteiro):
  as medições foram arredondadas, o que reduz a resolução destas variáveis.
* `FC` é aproximadamente simétrica, centrada em ~90 bpm, como esperado para a idade.

### 1.4.3 Variáveis categóricas
""")

code(r"""
cats_plot = ["SEXO", "SOPRO", "B2", "PULSOS", "PPA", "HDA 1", "MOTIVO1", "MOTIVO2"]
fig, axes = plt.subplots(4, 2, figsize=(14, 16))
for ax, col in zip(axes.flat, cats_plot):
    vc = raw[col].fillna("(omisso)").value_counts().head(12)
    sns.barplot(x=vc.values, y=vc.index.astype(str), ax=ax, color="steelblue")
    ax.set_title(col); ax.set_xlabel("n registos"); ax.set_ylabel("")
plt.tight_layout()
plt.show()
""")

md(r"""
### 1.4.4 Primeira relação com o alvo

Mesmo antes de limpar os dados, a tabela de contingência entre `SOPRO` e o alvo já mostra a associação que o estudo de
Ferreira *et al.* (2013) identificou como dominante:
""")

code(r"""
ct = pd.crosstab(raw["SOPRO"].str.lower().str.strip(),
                 raw["NORMAL X ANORMAL"].str.capitalize().replace({"Normais": "Normal"}),
                 margins=True, margins_name="Total")
ct["% Anormal"] = (ct["Anormal"] / ct["Total"] * 100).round(1)
ct
""")

md(r"""
Quase todas as crianças com sopro sistólico têm patologia, enquanto entre as que não têm sopro a patologia é rara.
Esta associação será quantificada (informação mútua, χ², V de Cramér) na secção 4.

## 1.5 Alterações a efetuar no pré-processamento

| # | Problema | Decisão proposta | Justificação |
|---|---|---|---|
| 1 | `ID` não tem significado clínico | remover | identificador; não generaliza |
| 2 | 1020 linhas duplicadas (exceto ID) | remover duplicados | evitam pesos artificiais e fugas entre treino e teste |
| 3 | 1168 registos sem variável alvo (773 sem nenhum exame) | remover | sem alvo não servem para aprendizagem supervisionada |
| 4 | Grafias diferentes (`SEXO`, alvo, `SOPRO`, `PULSOS`) | normalizar categorias | mesma categoria escrita de formas diferentes |
| 5 | Datas com ano de 2 dígitos e em número de série do Excel | converter com regra de século explícita | evitar datas no futuro (2066) |
| 6 | `IDADE` inconsistente (+3.7%), negativa, > 19, `#VALUE!` | recalcular a partir das datas; filtrar 0–19 anos | coluna derivada com fórmula errada |
| 7 | Crianças < 2 anos | avaliar a remoção (como no paper de referência) | o IMC só é interpretável a partir dos 2 anos |
| 8 | `Peso`/`Altura`/`IMC` = 0 ou impossíveis | tratar como omissos | "não medido" codificado como zero |
| 9 | `IMC` arredondado à unidade e por vezes implausível | recalcular de `Peso`/`Altura` e classificar por percentil (DGS) | IMC pediátrico depende de idade e sexo |
| 10 | PAS/PAD/FC com erros de digitação | tratar valores fora dos limites fisiológicos como omissos | erros evidentes, não outliers reais |
| 11 | `FC` em intervalos (`"80-90"`) | ponto médio ou omisso | 16 casos |
| 12 | `PPA` com `#VALUE!`/`Não Calculado` | recalcular com as tabelas pediátricas quando há PAS/PAD | recupera informação perdida pelo Excel |
| 13 | `HDA2` com 96% de omissos | remover | demasiado esparsa |
| 14 | `Convenio` (439 categorias, 30% omissos) | remover | sem relação clínica esperada; alta cardinalidade |
| 15 | `MOTIVO2` com códigos ambíguos | combinar com `MOTIVO1` para criar rótulos únicos | desambiguar categorias |
| 16 | Variáveis contínuas | criar versões categóricas clínicas (faixa etária, percentil de IMC, classe de PA) | intervalos usados em cardiologia pediátrica |
""")

# =============================================================================
nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3 (venv)", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
}
out = Path(__file__).with_name("projeto_icd_cardiopatias.ipynb")
nbf.write(nb, out)
print(f"Notebook escrito em {out} ({len(cells)} células)")
