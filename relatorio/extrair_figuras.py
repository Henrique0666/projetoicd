"""Copia para relatorio/figuras/ os gráficos do notebook executado usados no relatório."""
import base64, json, pathlib, shutil

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DEST = RAIZ / "relatorio" / "figuras"
# id da célula do notebook -> nomes dos ficheiros (um por imagem, pela ordem de saída)
CELULAS = {
    "0e4314df": ["bruto_boxplots.png", None],
    "d46be1eb": ["bruto_omissao_pas.png"],
    "7e293e92": ["bruto_idade.png"],
    "5ccceaeb": ["limpo_numericas.png"],
    "8a859ec9": [None, "limpo_spearman.png"],
    "0e415a3a": ["bivariada_efeitos.png"],
    "591a16b4": ["rf_permutacao.png"],
    "39472d9b": ["wrapper.png"],
    "e6a893be": ["curvas_roc_pr.png"],
    "54c34335": [None, "shap_sem_sopro.png"],
}
DEST.mkdir(parents=True, exist_ok=True)
nb = json.loads((RAIZ / "notebooks" / "projeto_icd_cardiopatias.ipynb").read_text())
for cel in nb["cells"]:
    nomes = CELULAS.get(cel.get("id"))
    if not nomes:
        continue
    imgs = [o["data"]["image/png"] for o in cel.get("outputs", []) if "image/png" in o.get("data", {})]
    for nome, img in zip(nomes, imgs):
        if nome:
            (DEST / nome).write_bytes(base64.b64decode(img))
# figuras mais limpas, geradas para os diapositivos (apresentacao/gerar_figuras.py)
for f in ["02_exame_fisico", "03_confundimento_idade", "04_informacao_mutua", "06_arvore", "07_shap"]:
    shutil.copy(RAIZ / "apresentacao" / "figuras" / f"{f}.png", DEST / f"{f}.png")
print("figuras em", DEST)
