"""Imagens de Correlacao2D.convolucionar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

from scipy.ndimage import convolve  # noqa: E402

k = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]], float)
fig, axs = plt.subplots(1, 2, figsize=(9, 4.3))
anotar_matriz(axs[0], k, fmt="{:.0f}", cmap="Purples", vlim=(0, 12)); axs[0].set_title("kernel h")
anotar_matriz(axs[1], k[::-1, ::-1], fmt="{:.0f}", cmap="Purples", vlim=(0, 12)); axs[1].set_title("h[::-1, ::-1] (girado 180°)")
fig.suptitle("01 — Convolução = correlação com o kernel girado 180°")
salvar(fig, P, "01_rotacao_180.png")

imp = np.zeros((7, 7)); imp[3, 3] = 1
fig, axs = plt.subplots(1, 3, figsize=(14, 4.5))
anotar_matriz(axs[0], imp, fmt="{:.0f}", cmap="Greys", vlim=(0, 1), fonte=8); axs[0].set_title("02a — impulso (1 no centro)")
anotar_matriz(axs[1], Correlacao2D.correlacionar(imp, k), fmt="{:.0f}", cmap="Purples", vlim=(0, 12), fonte=8); axs[1].set_title("02b — correlacionar: kernel aparece GIRADO")
anotar_matriz(axs[2], Correlacao2D.convolucionar(imp, k), fmt="{:.0f}", cmap="Purples", vlim=(0, 12), fonte=8); axs[2].set_title("02c — convolucionar: kernel aparece IGUAL")
fig.suptitle("02 — Resposta ao impulso")
salvar(fig, P, "02_resposta_ao_impulso.png")

c = recorte_shapes(160)
fig, axs = plt.subplots(2, 3, figsize=(15, 9))
for n, (nome, kk) in enumerate({"sobel_x (antissimétrico)": Kernels.sobel_x(), "gauss (simétrico)": Kernels.gaussiano(5, 1), "média 1x4 (par)": Kernels.media(1, 4)}.items()):
    cr = Correlacao2D.correlacionar(c, kk); cv = Correlacao2D.convolucionar(c, kk)
    v = np.abs(cr).max()
    axs[0, n].imshow(cr - cv, cmap="coolwarm", vmin=-v, vmax=v); axs[0, n].set_title(f"{nome}\ncorrelação − convolução (max {np.abs(cr - cv).max():.1f})")
    axs[1, n].imshow(cv - convolve(c, kk, mode="constant"), cmap="coolwarm", vmin=-1e-9, vmax=1e-9)
    axs[1, n].set_title(f"convolução − scipy.convolve\nmax {np.abs(cv - convolve(c, kk, mode='constant')).max():.1e}")
for a in axs.ravel(): a.axis("off")
fig.suptitle("03 — Simétrico: tanto faz. Antissimétrico: sinal inverte. Par: âncora muda (padding (k−1)//2)")
salvar(fig, P, "03_quando_faz_diferenca.png")
