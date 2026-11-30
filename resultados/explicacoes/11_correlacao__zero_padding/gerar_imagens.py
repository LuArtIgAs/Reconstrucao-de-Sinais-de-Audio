"""Imagens de Correlacao2D.zero_padding."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


img = np.arange(1, 21, dtype=float).reshape(4, 5)
fig, axs = plt.subplots(1, 4, figsize=(19, 4.8), gridspec_kw={"width_ratios": [5, 7, 8, 8]})
anotar_matriz(axs[0], img, fmt="{:.0f}", cmap="Blues", vlim=(0, 25)); axs[0].set_title("01a — imagem 4x5")
for a, (kh, kw, pt, pl, t) in zip(axs[1:], [(3, 3, None, None, "kernel 3x3"), (4, 4, None, None, "kernel 4x4 (par)"),
                                           (4, 4, 1, 1, "kernel 4x4, pad_top=pad_left=1\n(usado na convolução)")]):
    p = Correlacao2D.zero_padding(img, kh, kw, pad_top=pt, pad_left=pl)
    anotar_matriz(a, p, fmt="{:.0f}", cmap="Blues", vlim=(0, 25), fonte=9)
    ptop = kh // 2 if pt is None else pt; plft = kw // 2 if pl is None else pl
    a.add_patch(mpatches.Rectangle((plft - .5, ptop - .5), 5, 4, fill=False, ec="red", lw=2.5))
    a.set_title(f"{t}\nshape {p.shape} = (4+{kh}-1, 5+{kw}-1)\ntopo={ptop}, esq={plft}, baixo={kh - 1 - ptop}, dir={kw - 1 - plft}")
fig.suptitle("01 — Moldura de zeros (vermelho = posição da imagem original)")
salvar(fig, P, "01_moldura_numerica.png")

c = recorte_shapes(120)
p = Correlacao2D.zero_padding(c, 31, 31)
fig, axs = plt.subplots(1, 3, figsize=(15, 5))
axs[0].imshow(c, cmap="gray", vmin=0, vmax=255); axs[0].set_title(f"02a — imagem {c.shape}")
axs[1].imshow(p, cmap="gray", vmin=0, vmax=255); axs[1].add_patch(mpatches.Rectangle((14.5, 14.5), 120, 120, fill=False, ec="red", lw=2))
axs[1].set_title(f"02b — zero_padding(kh=kw=31) → {p.shape}\nmoldura preta de 15 px")
m = Correlacao2D.correlacionar(c, Kernels.media(31))
axs[2].imshow(m, cmap="gray", vmin=0, vmax=255); axs[2].set_title("02c — consequência: média 31x31 escurece\nas bordas (entram zeros na média)")
for a in axs: a.axis("off")
salvar(fig, P, "02_efeito_na_imagem.png")

fig, ax = plt.subplots(figsize=(8, 4))
for t in [3, 9, 31]:
    ax.plot(Correlacao2D.correlacionar(np.full((1, 100), 200.0), Kernels.media(1, t))[0], label=f"média 1x{t}")
ax.set_title("03 — Imagem constante (200) após média 1xk: queda nas pontas = zeros da moldura")
ax.set_xlabel("x"); ax.legend(); ax.grid(alpha=.3)
salvar(fig, P, "03_queda_nas_bordas.png")
