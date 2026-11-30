"""Imagens de Kernels.sobel_x e Kernels.sobel_y."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, axs = plt.subplots(1, 2, figsize=(10, 4.5))
anotar_matriz(axs[0], Kernels.sobel_x(), fmt="{:.0f}", fonte=14); axs[0].set_title("sobel_x  (soma = 0)\nesquerda negativa, direita positiva")
anotar_matriz(axs[1], Kernels.sobel_y(), fmt="{:.0f}", fonte=14); axs[1].set_title("sobel_y  (soma = 0)\ncima negativo, baixo positivo")
fig.suptitle("01 — Os kernels")
salvar(fig, P, "01_kernels.png")

fig, axs = plt.subplots(1, 3, figsize=(13, 4))
anotar_matriz(axs[0], np.array([[1], [2], [1]], float), fmt="{:.0f}", cmap="Greens", vlim=(0, 3)); axs[0].set_title("suavização\n[1 2 1]ᵀ")
anotar_matriz(axs[1], np.array([[-1, 0, 1]], float), fmt="{:.0f}", fonte=14); axs[1].set_title("diferença\n[−1 0 1]")
anotar_matriz(axs[2], Kernels.sobel_x(), fmt="{:.0f}", fonte=14); axs[2].set_title("= sobel_x\n(produto externo)")
fig.suptitle("02 — Sobel = suaviza numa direção × deriva na outra")
salvar(fig, P, "02_decomposicao.png")

s = shapes_cinza()
gx = Correlacao2D.correlacionar(s, Kernels.sobel_x()); gy = Correlacao2D.correlacionar(s, Kernels.sobel_y())
fig, axs = plt.subplots(1, 3, figsize=(18, 4.2))
axs[0].imshow(s, cmap="gray"); axs[0].set_title("03a — Shapes (cinza)")
v = np.abs(gx).max()
im = axs[1].imshow(gx, cmap="coolwarm", vmin=-v, vmax=v); axs[1].set_title("03b — sobel_x: bordas VERTICAIS\n(vermelho = escuro→claro, azul = claro→escuro)")
axs[2].imshow(gy, cmap="coolwarm", vmin=-v, vmax=v); axs[2].set_title("03c — sobel_y: bordas HORIZONTAIS")
fig.colorbar(im, ax=axs[1:], fraction=.02)
for a in axs: a.axis("off")
salvar(fig, P, "03_efeito_na_imagem.png")
