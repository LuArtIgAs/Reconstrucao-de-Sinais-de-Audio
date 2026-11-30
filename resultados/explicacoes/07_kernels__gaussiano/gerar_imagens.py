"""Imagens de Kernels.gaussiano."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, axs = plt.subplots(1, 3, figsize=(15, 4.8))
for a, (t, s) in zip(axs, [(3, 0.8), (5, 1.0), (5, 3.0)]):
    k = Kernels.gaussiano(t, s)
    anotar_matriz(a, k, fmt="{:.3f}", cmap="Oranges", vlim=(0, k.max() * 1.2), fonte=8 if t > 3 else 10)
    a.set_title(f"gaussiano({t}, sigma={s})  soma={k.sum():.3f}")
fig.suptitle("01 — O kernel: peso maior no centro, caindo em forma de sino")
salvar(fig, P, "01_kernel.png")

fig = plt.figure(figsize=(13, 4.5))
for i, s in enumerate([0.5, 1.0, 2.5]):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d")
    k = Kernels.gaussiano(11, s); xx, yy = np.meshgrid(range(11), range(11))
    ax.plot_surface(xx, yy, k, cmap="viridis"); ax.set_title(f"11x11, sigma={s}")
fig.suptitle("02 — Superfície 3D: sigma controla a largura do sino")
salvar(fig, P, "02_superficie_3d.png")

raio = 2; eixo = np.arange(-raio, raio + 1); xx, yy = np.meshgrid(eixo, eixo)
bruto = np.exp(-(xx**2 + yy**2) / (2 * 1.0**2))
fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
anotar_matriz(axs[0], xx**2 + yy**2, fmt="{:.0f}", cmap="Greys", vlim=(0, 16)); axs[0].set_title("03a — xx² + yy² (distância² ao centro)")
anotar_matriz(axs[1], bruto, fmt="{:.3f}", cmap="Oranges", vlim=(0, 1.2)); axs[1].set_title(f"03b — exp(−d²/2σ²)  soma={bruto.sum():.3f}")
anotar_matriz(axs[2], bruto / bruto.sum(), fmt="{:.3f}", cmap="Oranges", vlim=(0, .2)); axs[2].set_title("03c — h / soma(h)  soma=1.000")
fig.suptitle("03 — Construção passo a passo (tamanho=5, sigma=1)")
salvar(fig, P, "03_construcao_passo_a_passo.png")

c = recorte_shapes(200)
fig, axs = plt.subplots(1, 5, figsize=(20, 4.5))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("04 — entrada")
for a, (t, s) in zip(axs[1:], [(3, .8), (5, 1.2), (9, 2.0), (9, 2.0)]):
    pass
for a, (t, s, nome) in zip(axs[1:], [(3, .8, "gauss 3, σ=0.8"), (5, 1.2, "gauss 5, σ=1.2"), (15, 3.0, "gauss 15, σ=3"), (15, None, "média 15 (compar.)")]):
    k = Kernels.media(t) if s is None else Kernels.gaussiano(t, s)
    a.imshow(Correlacao2D.correlacionar(c, k), cmap="gray"); a.set_title(nome)
for a in axs: a.axis("off")
salvar(fig, P, "04_efeito_na_imagem.png")
