"""Imagens de AnalisadorAudio.salvar_intermediarias (e _plotar_pipeline_sinal)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

import tempfile  # noqa: E402
from PIL import Image  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    pasta = A.salvar_intermediarias(RES[0], d)
    arquivos = sorted(pasta.glob("*.png"))
    fig, axs = plt.subplots(3, 3, figsize=(18, 10))
    for a, arq in zip(axs.ravel(), arquivos):
        a.imshow(Image.open(arq)); a.set_title(arq.name, fontsize=10); a.axis("off")
    fig.suptitle("01 — Os 9 arquivos gravados em intermediarias/normal/")
    salvar(fig, P, "01_nove_arquivos.png")
    fig, ax = plt.subplots(figsize=(10, 12)); ax.imshow(Image.open(pasta / "09_pipeline_completo.png")); ax.axis("off")
    ax.set_title("02 — 09_pipeline_completo.png (_plotar_pipeline_sinal)")
    salvar(fig, P, "02_pipeline_completo.png")
