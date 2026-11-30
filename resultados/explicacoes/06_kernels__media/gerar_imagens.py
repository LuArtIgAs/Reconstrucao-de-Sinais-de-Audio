"""Imagens de Kernels.media."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, axs = plt.subplots(1, 4, figsize=(17, 4.5), gridspec_kw={"width_ratios": [3, 3, 5, 9]})
for a, (h, w) in zip(axs, [(3, 3), (1, 5), (5, 5), (9, 9)]):
    k = Kernels.media(h, w)
    anotar_matriz(a, k, fmt="{:.3f}" if k.size < 30 else "", cmap="Blues", vlim=(0, k.max() * 1.3), fonte=8)
    a.set_title(f"media({h}, {w})\npeso = 1/{h * w} = {1 / (h * w):.4f}\nsoma = {k.sum():.3f}")
fig.suptitle("01 — O kernel: todos os pesos iguais, soma = 1")
salvar(fig, P, "01_kernel.png")

c = recorte_shapes(200)
fig, axs = plt.subplots(1, 5, figsize=(20, 4.5))
axs[0].imshow(c, cmap="gray", vmin=0, vmax=255); axs[0].set_title("02 — entrada")
for a, (h, w) in zip(axs[1:], [(3, 3), (9, 9), (1, 15), (15, 1)]):
    a.imshow(Correlacao2D.correlacionar(c, Kernels.media(h, w)), cmap="gray", vmin=0, vmax=255)
    a.set_title(f"media({h}, {w})")
for a in axs: a.axis("off")
salvar(fig, P, "02_efeito_na_imagem.png")

perfil_y = 100
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(c[perfil_y], "k", lw=2, label="entrada")
for t in [3, 9, 21]:
    ax.plot(Correlacao2D.correlacionar(c, Kernels.media(t))[perfil_y], label=f"media({t})")
ax.set_title(f"03 — Perfil da linha y={perfil_y}: bordas viram rampas de largura ≈ lado do kernel")
ax.set_xlabel("x"); ax.set_ylabel("intensidade"); ax.legend(); ax.grid(alpha=.3)
salvar(fig, P, "03_perfil_da_borda.png")
