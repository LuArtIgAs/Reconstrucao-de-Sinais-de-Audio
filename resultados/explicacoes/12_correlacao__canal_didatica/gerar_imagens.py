"""Imagens de Correlacao2D._correlacionar_canal_didatica."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

import time  # noqa: E402

img = np.array([[1, 2, 3, 0], [4, 5, 6, 1], [7, 8, 9, 2]], float)
k = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], float)
pad = Correlacao2D.zero_padding(img, 3, 3)
saida = Correlacao2D._correlacionar_canal_didatica(img, k)
i, j = 1, 1
fig, axs = plt.subplots(1, 4, figsize=(19, 4.6), gridspec_kw={"width_ratios": [6, 3, 3, 4]})
anotar_matriz(axs[0], pad, fmt="{:.0f}", cmap="Blues", vlim=(0, 12)); axs[0].set_title("01a — padded (5x6)\nvermelho = janela de (i=1, j=1)")
axs[0].add_patch(mpatches.Rectangle((j - .5, i - .5), 3, 3, fill=False, ec="red", lw=3))
anotar_matriz(axs[1], k, fmt="{:.0f}"); axs[1].set_title("01b — kernel h(u,v)")
prod = k * pad[i:i + 3, j:j + 3]
anotar_matriz(axs[2], prod, fmt="{:.0f}"); axs[2].set_title(f"01c — h · janela\nsoma = {prod.sum():.0f}")
anotar_matriz(axs[3], saida, fmt="{:.0f}"); axs[3].add_patch(mpatches.Rectangle((j - .5, i - .5), 1, 1, fill=False, ec="red", lw=3))
axs[3].set_title(f"01d — saida[{i},{j}] = {saida[i, j]:.0f}")
fig.suptitle("01 — Um pixel de saída = soma dos produtos peso × pixel da janela")
salvar(fig, P, "01_um_pixel_de_saida.png")

fig, axs = plt.subplots(3, 4, figsize=(15, 9))
for n, a in enumerate(axs.ravel()):
    ii, jj = divmod(n, 4)
    a.imshow(pad, cmap="Blues", vmin=0, vmax=12)
    a.add_patch(mpatches.Rectangle((jj - .5, ii - .5), 3, 3, fill=False, ec="red", lw=2.5))
    a.set_title(f"(i={ii}, j={jj}) → {saida[ii, jj]:.0f}", fontsize=10); a.set_xticks([]); a.set_yticks([])
fig.suptitle("02 — Os 2 laços externos (i, j): a janela varre a imagem com padding")
salvar(fig, P, "02_varredura.png")

tempos = []
tamanhos = [16, 32, 48, 64]
for n in tamanhos:
    x = np.random.rand(n, n); t0 = time.perf_counter(); Correlacao2D._correlacionar_canal_didatica(x, np.ones((3, 3))); tempos.append(time.perf_counter() - t0)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot([n * n for n in tamanhos], tempos, "o-"); ax.set_xlabel("pixels (H·W)"); ax.set_ylabel("tempo (s)")
ax.set_title("03 — Custo cresce linearmente com H·W·kh·kw (kernel 3x3)"); ax.grid(alpha=.3)
salvar(fig, P, "03_custo.png")
