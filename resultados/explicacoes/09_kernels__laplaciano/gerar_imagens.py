"""Imagens de Kernels.laplaciano."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, ax = plt.subplots(figsize=(4.5, 4.5))
anotar_matriz(ax, Kernels.laplaciano(), fmt="{:.0f}", fonte=16); ax.set_title("01 — laplaciano()  (soma = 0)")
salvar(fig, P, "01_kernel.png")

x = np.arange(60); f = np.where(x < 30, 50.0, 200.0)
f_s = np.convolve(f, np.ones(7) / 7, mode="same"); f_s[:3] = 50; f_s[-3:] = 200
d1 = np.gradient(f_s); d2 = np.convolve(f_s, [1, -2, 1], mode="same"); d2[0] = d2[-1] = 0
fig, axs = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
axs[0].plot(f_s, "k"); axs[0].set_title("02a — perfil de uma borda (escuro → claro)")
axs[1].plot(d1, "b"); axs[1].set_title("02b — 1ª derivada (Sobel): um pico na borda")
axs[2].plot(d2, "r"); axs[2].axhline(0, color="gray", lw=.6); axs[2].set_title("02c — 2ª derivada (Laplaciano, [1 −2 1]): par +/− com cruzamento por zero NA borda")
for a in axs: a.grid(alpha=.3)
salvar(fig, P, "02_segunda_derivada_1d.png")

c = recorte_shapes(200)
lap = Correlacao2D.correlacionar(c, Kernels.laplaciano())
v = np.abs(lap).max()
fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("03a — entrada")
im = axs[1].imshow(lap, cmap="coolwarm", vmin=-v, vmax=v); axs[1].set_title("03b — resposta com sinal\n(borda dupla +/−)")
axs[2].imshow(np.abs(lap), cmap="gray"); axs[2].set_title("03c — |resposta|: contornos finos,\nresponde igual em todas as direções")
fig.colorbar(im, ax=axs[1], fraction=.046)
for a in axs: a.axis("off")
salvar(fig, P, "03_efeito_na_imagem.png")
