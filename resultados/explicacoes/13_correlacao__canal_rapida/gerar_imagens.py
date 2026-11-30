"""Imagens de Correlacao2D._correlacionar_canal_rapida."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

import time  # noqa: E402

c = shapes_cinza()[90:310, 410:645]  # quadrado preto com o losango branco
k = Kernels.sobel_x()
pad = Correlacao2D.zero_padding(c, 3, 3)
H, W = c.shape
fig, axs = plt.subplots(3, 3, figsize=(13, 12))
for u in range(3):
    for v in range(3):
        termo = k[u, v] * pad[u:u + H, v:v + W]
        a = axs[u, v]
        a.imshow(termo, cmap="coolwarm", vmin=-510, vmax=510)
        a.set_title(f"h[{u},{v}] = {k[u, v]:+.0f}  ×  padded[{u}:{u}+H, {v}:{v}+W]", fontsize=9)
        a.axis("off")
fig.suptitle("01 — Os 9 termos: cada peso multiplica a imagem INTEIRA deslocada de (u, v)\n"
             "(vermelho = positivo, azul = negativo, cinza = 0; a coluna do meio é toda zero)")
salvar(fig, P, "01_os_nove_termos.png")

saida = Correlacao2D._correlacionar_canal_rapida(c, k)
fig, axs = plt.subplots(1, 3, figsize=(15, 5))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("02a — entrada")
axs[1].imshow(-pad[0:H, 0:W] + pad[0:H, 2:2 + W], cmap="coolwarm", vmin=-510, vmax=510)
axs[1].set_title("02b — soma parcial da linha u=0\n(−1·esq + 1·dir)")
v = np.abs(saida).max()
axs[2].imshow(saida, cmap="coolwarm", vmin=-v, vmax=v); axs[2].set_title("02c — saida = soma dos 9 termos (sobel_x)")
for a in axs: a.axis("off")
salvar(fig, P, "02_soma_final.png")

x = np.random.rand(48, 48)
d = Correlacao2D._correlacionar_canal_didatica(x, Kernels.gaussiano(5, 1))
r = Correlacao2D._correlacionar_canal_rapida(x, Kernels.gaussiano(5, 1))
tam = [16, 32, 48, 64]; td = []; tr = []
for n in tam:
    y = np.random.rand(n, n)
    t0 = time.perf_counter(); Correlacao2D._correlacionar_canal_didatica(y, np.ones((3, 3))); td.append(time.perf_counter() - t0)
    t0 = time.perf_counter(); Correlacao2D._correlacionar_canal_rapida(y, np.ones((3, 3))); tr.append(time.perf_counter() - t0)
fig, axs = plt.subplots(1, 2, figsize=(14, 4.5))
im = axs[0].imshow(d - r, cmap="coolwarm"); fig.colorbar(im, ax=axs[0], fraction=.046)
axs[0].set_title(f"03a — didática − rápida (48x48, gauss 5x5)\nmax |dif| = {np.abs(d - r).max():.1e}")
axs[1].semilogy([n * n for n in tam], td, "o-", label="didática"); axs[1].semilogy([n * n for n in tam], tr, "s-", label="rápida")
axs[1].set_xlabel("pixels"); axs[1].set_ylabel("tempo (s, log)"); axs[1].legend(); axs[1].grid(alpha=.3)
axs[1].set_title(f"03b — tempo: rápida ≈ {td[-1] / tr[-1]:.0f}x mais rápida em 64x64")
salvar(fig, P, "03_equivalencia_e_velocidade.png")
