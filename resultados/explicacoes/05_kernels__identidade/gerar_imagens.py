"""Imagens de Kernels.identidade."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, axs = plt.subplots(1, 3, figsize=(13, 4.3))
for a, t in zip(axs, [1, 3, 5]):
    anotar_matriz(a, Kernels.identidade(t), fmt="{:.0f}", cmap="Greens", vlim=(0, 1))
    a.set_title(f"identidade({t})  centro=({t // 2},{t // 2})")
fig.suptitle("01 — O kernel: 1 no centro, 0 no resto")
salvar(fig, P, "01_kernel.png")

c = recorte_shapes(200)
saida = Correlacao2D.correlacionar(c, Kernels.identidade(3))
fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("02a — entrada")
axs[1].imshow(saida, cmap="gray"); axs[1].set_title("02b — correlacionar(entrada, identidade(3))")
im = axs[2].imshow(saida - c, cmap="coolwarm", vmin=-1, vmax=1)
axs[2].set_title(f"02c — diferença  (max |dif| = {np.abs(saida - c).max():.1e})"); fig.colorbar(im, ax=axs[2], fraction=.046)
for a in axs: a.axis("off")
salvar(fig, P, "02_efeito_na_imagem.png")
