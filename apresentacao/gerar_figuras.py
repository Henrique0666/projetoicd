"""Gera as figuras da apresentação (apresentacao/figuras/) a partir dos dados limpos e dos
resultados da validação cruzada guardados em cache pelo notebook (data/cache/).
Correr a partir da raiz do repositório depois de executar o notebook:  venv/bin/python apresentacao/gerar_figuras.py"""
import glob
import warnings
from pathlib import Path

import joblib
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import mutual_info_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier, plot_tree

warnings.filterwarnings("ignore")
RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "apresentacao" / "figuras"
OUT.mkdir(parents=True, exist_ok=True)
ALVO = "NORMAL X ANORMAL"
AZUL, VERMELHO, LARANJA, CINZA = "#4C72B0", "#C44E52", "#DD8452", "#8C8C8C"
sns.set_theme(style="whitegrid", font_scale=1.25)
plt.rcParams.update({"figure.dpi": 150, "savefig.bbox": "tight", "axes.titleweight": "bold", "font.family": "Fira Sans"})

df = pd.read_csv(RAIZ / "data/processed/ucmf_cleaned.csv")
y = df[ALVO].eq("Anormal")
NUM = ["IDADE", "Peso", "Altura", "IMC", "FC", "PA SISTOLICA", "PA DIASTOLICA", "PRESSAO_PULSO"]
CAT = ["SEXO", "SOPRO", "B2", "PULSOS", "HDA 1", "MOTIVO1", "FAIXA_ETARIA", "IMC_CAT", "PPA_CAT"]

# 1. Erro sistemático da IDADE (dados em bruto)
raw = pd.read_excel(RAIZ / "data/raw/UCMF(5).xls")
def parse_data(s, ano_max=2012):
    texto = s.where(s.map(lambda v: isinstance(v, str)))
    d = pd.to_datetime(texto, format="%d/%m/%y", errors="coerce")
    d = d.where(d.dt.year <= ano_max, d - pd.DateOffset(years=100))
    serie = pd.to_numeric(s.where(s.map(lambda v: isinstance(v, (int, float)))), errors="coerce")
    return d.fillna(pd.to_datetime("1899-12-30") + pd.to_timedelta(serie, unit="D"))
idade_reg = pd.to_numeric(raw["IDADE"], errors="coerce")
idade_dat = (parse_data(raw["Atendimento"]) - parse_data(raw["DN"])).dt.days / 365.25
c = pd.DataFrame({"reg": idade_reg, "dat": idade_dat}).dropna()
c = c[(c["dat"] > 0.5) & (c["reg"] > 0) & (c["dat"] < 20)].sample(3000, random_state=42)
fig, ax = plt.subplots(figsize=(6.2, 5.2))
ax.scatter(c["dat"], c["reg"], s=5, alpha=0.4, color=AZUL, label="registos")
ax.plot([0, 20], [0, 20], color=VERMELHO, lw=1.5, label="y = x")
ax.plot([0, 20], [0, 20 * 1.0377], color="black", lw=1, ls="--", label="y = 1,0377 x")
ax.set(xlabel="idade calculada pelas datas (anos)", ylabel="IDADE registada (anos)", xlim=(0, 20), ylim=(0, 21))
ax.set_title("A IDADE do Excel está sempre 3,8% acima")
ax.legend(loc="upper left")
fig.savefig(OUT / "01_idade.png"); plt.close(fig)

# 2. % anormal por categoria do exame físico
linhas = []
for var, cats in [("SOPRO", ["Ausente", "Sistólico", "Contínuo", "Diastólico"]),
                  ("B2", ["Normal", "Desdob fixo", "Hiperfonética", "Única"]),
                  ("PULSOS", ["Normais", "Amplos", "Femorais diminuídos", "Diminuídos"])]:
    for cat in cats:
        m = df[var].eq(cat)
        linhas.append({"var": var, "cat": f"{var}: {cat}", "pct": 100 * y[m].mean(), "n": m.sum()})
t = pd.DataFrame(linhas)
fig, ax = plt.subplots(figsize=(8.5, 6.2))
cores = [AZUL if v == "SOPRO" else (LARANJA if v == "B2" else "#55A868") for v in t["var"]]
ax.barh(t["cat"], t["pct"], color=cores)
for i, r in t.iterrows():
    ax.text(r["pct"] + 1, i, f"{r['pct']:.0f}%  (n={r['n']})", va="center", fontsize=11)
ax.axvline(100 * y.mean(), color="black", ls="--", lw=1)
ax.text(100 * y.mean() + 1, len(t) - 0.4, f"taxa global {100 * y.mean():.0f}%", fontsize=10)
ax.invert_yaxis(); ax.set_xlim(0, 125); ax.set_xlabel("% de crianças com patologia")
ax.set_title("Exame físico: % de casos anormais por categoria")
fig.savefig(OUT / "02_exame_fisico.png"); plt.close(fig)

# 3. Confundimento pela idade (altura vs idade por classe)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
sns.boxplot(x=df[ALVO], y=df["Altura"], order=["Normal", "Anormal"], palette={"Normal": AZUL, "Anormal": VERMELHO},
            hue=df[ALVO], legend=False, ax=axes[0], fliersize=1)
axes[0].set(xlabel="", title="Altura: os doentes parecem mais baixos…")
ano = df["IDADE"].floordiv(2) * 2
med = df.groupby([ano, df[ALVO]])["Altura"].median().unstack()
axes[1].plot(med.index + 1, med["Normal"], marker="o", color=AZUL, label="Normal")
axes[1].plot(med.index + 1, med["Anormal"], marker="o", color=VERMELHO, label="Anormal")
axes[1].set(xlabel="idade (anos)", ylabel="altura mediana (cm)", title="…mas, na mesma idade, têm a mesma altura")
axes[1].legend()
fig.savefig(OUT / "03_confundimento_idade.png"); plt.close(fig)

# 4. Informação mútua normalizada (com e sem sopro)
def disc(s):
    return (pd.qcut(s, 10, duplicates="drop") if s.name in NUM else s).astype("object").fillna("Omisso").astype(str)
def mi_norm(d, cols):
    hy = -(d[ALVO].value_counts(normalize=True) * np.log(d[ALVO].value_counts(normalize=True))).sum()
    return pd.Series({c: mutual_info_score(disc(d[c]), d[ALVO]) / hy for c in cols}).sort_values(ascending=False)
mi_t = mi_norm(df, NUM + CAT)
ss = df[df["SOPRO"].eq("Ausente")]
mi_s = mi_norm(ss, [c for c in NUM + CAT if c != "SOPRO"])
fig, axes = plt.subplots(1, 2, figsize=(13, 5.8))
for ax, s, cor, tit in [(axes[0], mi_t.head(10), AZUL, "Todas as crianças"), (axes[1], mi_s.head(10), LARANJA, "Só crianças sem sopro")]:
    ax.barh(s.index[::-1], s.values[::-1], color=cor)
    for i, v in enumerate(s.values[::-1]):
        ax.text(v * 1.02, i, f"{v:.3f}".replace(".", ","), va="center", fontsize=10)
    ax.set_title(tit); ax.set_xlabel("informação mútua normalizada"); ax.set_xlim(0, s.max() * 1.25)
fig.suptitle("Fração da incerteza do diagnóstico explicada por cada variável (top 10)", fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "04_informacao_mutua.png"); plt.close(fig)

# 5. Resultados da validação cruzada aninhada (cache do notebook)
# A cache pode ter resultados de versões anteriores dos dados: usamos só os que têm o tamanho dos dados atuais
# e, havendo vários, o mais recente.
res = {}
n_sem_sopro = int(df["SOPRO"].eq("Ausente").sum())
MODELOS = ["Regressão logística", "Árvore de decisão", "SVM (RBF)", "Rede bayesiana (Naive Bayes)",
           "Random Forest"]
for f in sorted(glob.glob(str(RAIZ / "data/cache/joblib/*/validacao_cruzada_aninhada/*/output.pkl")), key=os.path.getmtime):
    r = joblib.load(f)
    if set(r["oof"]) - {"Baseline: regra do sopro", "Baseline: classe maioritária"} != set(MODELOS):
        continue   # resultados de versões anteriores (com outros modelos)
    if len(r["y"]) == len(df) and "Baseline: regra do sopro" in r["oof"]:
        res["todos"] = r
    elif len(r["y"]) == n_sem_sopro:
        res["sem_sopro"] = r
auc = pd.DataFrame({k: {m: roc_auc_score(r["y"], r["oof"][m]) for m in MODELOS} for k, r in res.items()})
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
for ax, k, tit, lim in [(axes[0], "todos", "Todas as crianças", (0.88, 0.96)),
                        (axes[1], "sem_sopro", "Só crianças sem sopro", (0.55, 0.75))]:
    s = auc[k].reindex(MODELOS)
    cores = [VERMELHO if m in ("Árvore de decisão", "SVM (RBF)", "Rede bayesiana (Naive Bayes)") else CINZA
             for m in MODELOS]
    ax.barh(MODELOS, s.values, color=cores)
    for i, v in enumerate(s.values):
        ax.text(v + (lim[1] - lim[0]) * 0.01, i, f"{v:.3f}".replace(".", ","), va="center", fontsize=11)
    if k == "todos":
        auc_regra = roc_auc_score(res[k]["y"], res[k]["oof"]["Baseline: regra do sopro"])
        ax.axvline(auc_regra, color="black", ls="--", lw=1.2)
        ax.text(auc_regra + 0.0015, 5.95, f"regra do sopro (AUC {auc_regra:.3f})".replace(".", ","), fontsize=10)
        ax.set_ylim(6.3, -0.6)
    ax.set_xlim(*lim); ax.set_title(tit); ax.set_xlabel("AUC-ROC (validação cruzada aninhada 10×3)")
fig.tight_layout()
fig.savefig(OUT / "05_auc_modelos.png"); plt.close(fig)

# 5a. Percentagem de acerto e sensibilidade (mesmas previsões e limiar de Bayes do notebook), para o slide do acerto
for k in ["todos", "sem_sopro"]:
    r = res[k]; yy = np.asarray(r["y"])
    print(f"\nAcerto ({k}): sempre Normal {1 - yy.mean():.3f}")
    for m, p in r["oof"].items():
        lim = 0.5 if m.startswith("Baseline") else np.asarray(r["limiar"])
        pr = (np.asarray(p) > lim).astype(int)
        print(f"  {m:30s} acerto {(pr == yy).mean():.3f}  sensibilidade {pr[yy == 1].mean():.3f}")

# 5b. Curvas ROC (mesmas previsões da validação cruzada aninhada), com a AUC na legenda
from sklearn.metrics import roc_curve
ESTILO = {"Árvore de decisão": dict(color=VERMELHO, lw=2.2),
          "SVM (RBF)": dict(color=LARANJA, lw=2.2),
          "Rede bayesiana (Naive Bayes)": dict(color="#8172B3", lw=2.2),
          "Random Forest": dict(color="#55A868", lw=2.2),
          "Regressão logística": dict(color=AZUL, lw=2.2)}
fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
for ax, k, tit in [(axes[0], "todos", "Todas as crianças"), (axes[1], "sem_sopro", "Só crianças sem sopro")]:
    r = res[k]
    for m in sorted(MODELOS, key=lambda m: -auc.loc[m, k]):
        fpr, tpr, _ = roc_curve(r["y"], r["oof"][m])
        ax.plot(fpr, tpr, label=f"{m}: {auc.loc[m, k]:.3f}".replace(".", ","), **ESTILO[m])
    if "Baseline: regra do sopro" in r["oof"]:
        pr, yy = np.asarray(r["oof"]["Baseline: regra do sopro"]), np.asarray(r["y"])
        ax.scatter(((pr == 1) & (yy == 0)).sum() / (yy == 0).sum(), ((pr == 1) & (yy == 1)).sum() / yy.sum(),
                   color="black", marker="X", s=110, zorder=5, label="regra do sopro")
    ax.plot([0, 1], [0, 1], color="#BBBBBB", lw=1, ls="--", label="acaso: 0,5")
    ax.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="1 − especificidade (falsos alarmes)", ylabel="sensibilidade", title=tit)
    ax.legend(loc="lower right", fontsize=13, title="AUC", title_fontsize=13)
    for eixo in (ax.xaxis, ax.yaxis):
        eixo.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
fig.tight_layout()
fig.savefig(OUT / "08_curvas_roc.png"); plt.close(fig)

# 6. Árvore de decisão simplificada (3 níveis) para o diapositivo
X = pd.DataFrame({"tem sopro": df["SOPRO"].ne("Ausente").astype(int),
                  "B2 alterada": df["B2"].fillna("Normal").ne("Normal").astype(int),
                  "FC (bpm)": df["FC"],   # omissos tratados pela própria árvore
                  "IDADE (anos)": df["IDADE"],
                  "pulsos alterados": df["PULSOS"].fillna("Normais").ne("Normais").astype(int)})
arv = DecisionTreeClassifier(max_depth=3, min_samples_leaf=50, random_state=42).fit(X, y)
fig, ax = plt.subplots(figsize=(19, 7.2))
plot_tree(arv, feature_names=X.columns, class_names=["Normal", "Anormal"], filled=True, rounded=True,
          proportion=True, impurity=False, precision=2, label="root", fontsize=14, ax=ax)
import re
import matplotlib.colors as mcolors
for t in ax.texts:
    # rótulos em português; nas variáveis 0/1, "X <= 0.5" lê-se "X?" (esquerda = não, direita = sim)
    txt = t.get_text().replace("samples", "crianças").replace("value", "[normal, anormal]").replace("class", "classe")
    txt = txt.replace("True", "não").replace("False", "sim")
    for v in ["tem sopro", "B2 alterada", "pulsos alterados"]:
        txt = txt.replace(f"{v} <= 0.5", f"{v}?")
    t.set_text(txt)
    # cores iguais às dos slides: vermelho = anormal, azul = normal (mais forte = mais puro)
    m = re.search(r"\[([\d.]+), ([\d.]+)\]", txt)
    if t.get_bbox_patch() is not None and m:
        p_anormal = float(m.group(2))
        cor, p = (VERMELHO, p_anormal) if p_anormal >= 0.5 else (AZUL, 1 - p_anormal)
        rgb = np.array(mcolors.to_rgb(cor))
        t.get_bbox_patch().set_facecolor(1 - 0.7 * (p - 0.5) / 0.5 * (1 - rgb))
ax.set_title("Árvore de decisão com 3 níveis (ilustrativa): sopro, depois B2, depois FC", fontsize=15)
fig.savefig(OUT / "06_arvore.png"); plt.close(fig)
# 7. Figura que só existe no notebook (SHAP): lidas das saídas do notebook executado
import base64, json
celulas = {c.get("id"): c for c in json.load(open(RAIZ / "notebooks/projeto_icd_cardiopatias.ipynb"))["cells"]}
def figura_do_notebook(id_celula, destino, n=0):
    imgs = [o["data"]["image/png"] for o in celulas[id_celula].get("outputs", []) if "image/png" in o.get("data", {})]
    (OUT / destino).write_bytes(base64.b64decode(imgs[n]))
figura_do_notebook("cc8a1769", "07_shap.png")          # SHAP (Random Forest), importância média
print("AUC por cenário:\n", auc.round(3))
print("figuras em", OUT)
