"""Imagens de AnalisadorAudio._imagem_diagnostico_textos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


fig, axs = plt.subplots(3, 2, figsize=(16, 10))
for k, r in enumerate(RES):
    axs[k, 0].imshow(r.roi.roi_plot); axs[k, 0].set_title(f"{r.roi.rotulo} — roi_plot", fontsize=10)
    axs[k, 1].imshow(A._imagem_diagnostico_textos(r)); axs[k, 1].set_title("diagnóstico: azul = curva, vermelho = removido", fontsize=10)
for a in axs.ravel(): a.axis("off")
salvar(fig, P, "01_diagnostico.png")
