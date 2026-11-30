"""Imagens de FiltroEspacial.aplicar (e do parâmetro didatica)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
F = FiltroEspacial()


c = recorte_shapes(64)
emboss = np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]], float)
r = FiltroEspacial(didatica=False).aplicar(c, emboss)
d = FiltroEspacial(didatica=True).aplicar(c, emboss)
fig, axs = plt.subplots(1, 4, figsize=(18, 4.5))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("01a — entrada (64x64)")
anotar_matriz(axs[1], emboss, fmt="{:.0f}"); axs[1].set_title("01b — kernel qualquer ('relevo')")
axs[2].imshow(r, cmap="gray"); axs[2].set_title("01c — aplicar(imagem, kernel)")
im = axs[3].imshow(r - d, cmap="coolwarm", vmin=-1e-9, vmax=1e-9); axs[3].set_title(f"01d — didatica=False − didatica=True\nmax |dif| = {np.abs(r - d).max():.1e}")
for a in (axs[0], axs[2], axs[3]): a.axis("off")
salvar(fig, P, "01_kernel_arbitrario.png")

fig, ax = plt.subplots(figsize=(12, 3.2)); ax.axis("off")
ax.text(0, .95, "FiltroEspacial (fachada)                 Kernels (fábrica)          Correlacao2D (motor)\n"
        "─────────────────────────                ─────────────────          ────────────────────\n"
        "media(img, h, w)        ── escolhe ──►   Kernels.media(h, w)   ─┐\n"
        "gaussiano(img, t, s)    ── escolhe ──►   Kernels.gaussiano(t,s) ├──► aplicar ──► correlacionar(img, k, didatica)\n"
        "sobel(img)       cinza ── escolhe ──►   sobel_x, sobel_y       │\n"
        "laplaciano(img)  cinza ── escolhe ──►   laplaciano()          ─┘",
        family="monospace", fontsize=10, va="top")
ax.set_title("02 — Onde aplicar fica na arquitetura")
salvar(fig, P, "02_arquitetura.png")
