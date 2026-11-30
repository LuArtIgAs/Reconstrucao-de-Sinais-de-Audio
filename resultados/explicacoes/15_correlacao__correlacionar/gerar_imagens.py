"""Imagens de Correlacao2D.correlacionar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

from scipy.ndimage import correlate  # noqa: E402  (só para validar)

c = recorte_shapes(160)
k = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 1]], float)
fig, axs = plt.subplots(1, 3, figsize=(15, 5))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("01a — entrada")
anotar_matriz(axs[1], k, fmt="{:.0f}", cmap="Greens", vlim=(0, 1)); axs[1].set_title("01b — kernel com 1 no canto inferior-direito")
axs[2].imshow(Correlacao2D.correlacionar(c, k), cmap="gray"); axs[2].set_title("01c — correlacionar: imagem desloca\n1 px para CIMA-ESQUERDA")
axs[0].axis("off"); axs[2].axis("off")
salvar(fig, P, "01_deslocamento_revela_a_definicao.png")

kernels = {"média 3x3": Kernels.media(3), "gauss 5x5": Kernels.gaussiano(5, 1.2), "sobel_x": Kernels.sobel_x(), "laplaciano": Kernels.laplaciano(), "média 1x4 (par)": Kernels.media(1, 4)}
fig, axs = plt.subplots(2, 5, figsize=(21, 8))
for n, (nome, kk) in enumerate(kernels.items()):
    o = Correlacao2D.correlacionar(c, kk)
    ref = correlate(c, kk, mode="constant", cval=0.0)
    axs[0, n].imshow(o, cmap="gray"); axs[0, n].set_title(nome); axs[0, n].axis("off")
    im = axs[1, n].imshow(o - ref, cmap="coolwarm", vmin=-1e-9, vmax=1e-9); axs[1, n].axis("off")
    axs[1, n].set_title(f"− scipy.ndimage.correlate\nmax |dif| = {np.abs(o - ref).max():.1e}")
fig.suptitle("02 — Resultado e validação contra scipy (só para conferir, o projeto não usa scipy aqui)")
salvar(fig, P, "02_validacao_scipy.png")

fig, ax = plt.subplots(figsize=(10, 3)); ax.axis("off")
o = Correlacao2D.correlacionar(c, Kernels.sobel_x())
ax.text(0, .9, f"entrada: shape {c.shape}, faixa [{c.min():.0f}, {c.max():.0f}]\n"
        f"saída sobel_x: shape {o.shape}, faixa [{o.min():.0f}, {o.max():.0f}]  ← negativos e > 255 preservados\n\n"
        "Mesmo tamanho da entrada; nenhum recorte de faixa. Quem converte para exibir é para_uint8.",
        family="monospace", fontsize=11, va="top")
ax.set_title("03 — Saída: mesmo shape, float64, sem clip")
salvar(fig, P, "03_saida_sem_clip.png")
