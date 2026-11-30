"""Imagens de ManipuladorImagem.para_uint8 e salvar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


c = recorte_shapes(200)
suave = FiltroEspacial().gaussiano(c, 5, 1.2)
gx, _, _ = FiltroEspacial().sobel(c)

fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
for a, (m, t) in zip(axs, [(c, "entrada (cinza)"), (suave, "Gaussiano 5x5"), (gx, "Sobel Gx")]):
    a.hist(m.ravel(), bins=80, color="gray"); a.set_yscale("log")
    a.axvspan(0, 255, color="green", alpha=0.1, label="faixa uint8 [0,255]")
    a.set_title(f"01 — {t}\nmin={m.min():.1f}  max={m.max():.1f}"); a.legend(fontsize=8)
salvar(fig, P, "01_faixas_de_valores_float.png")

fig, axs = plt.subplots(2, 3, figsize=(14, 9))
axs[0, 0].imshow(suave, cmap="gray"); axs[0, 0].set_title("02a — Gaussiano (float64)")
axs[0, 1].imshow(ManipuladorImagem.para_uint8(suave, "clip"), cmap="gray", vmin=0, vmax=255); axs[0, 1].set_title("02b — modo='clip' [OK] (passa-baixa)")
axs[0, 2].imshow(ManipuladorImagem.para_uint8(suave, "abs_norm"), cmap="gray", vmin=0, vmax=255); axs[0, 2].set_title("02c — modo='abs_norm' (igual, pois max≈255)")
axs[1, 0].imshow(gx, cmap="coolwarm"); axs[1, 0].set_title("02d — Sobel Gx (float64, com sinal)")
axs[1, 1].imshow(ManipuladorImagem.para_uint8(gx, "clip"), cmap="gray", vmin=0, vmax=255); axs[1, 1].set_title("02e — modo='clip' [ERRADO] negativos viram 0,\n>255 viram 255: metade das bordas some")
axs[1, 2].imshow(ManipuladorImagem.para_uint8(gx, "abs_norm"), cmap="gray", vmin=0, vmax=255); axs[1, 2].set_title("02f — modo='abs_norm' [OK] |x|·255/max")
for a in axs.ravel(): a.axis("off")
salvar(fig, P, "02_clip_vs_abs_norm.png")

x = np.linspace(-1000, 1000, 500)
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(x, np.clip(np.round(x), 0, 255), label="clip: clip(round(x), 0, 255)")
ax.plot(x, np.round(255 * np.abs(x) / np.abs(x).max()), label="abs_norm: round(255·|x| / max|x|)")
ax.set_xlabel("valor float de entrada"); ax.set_ylabel("uint8 de saída"); ax.grid(alpha=.3); ax.legend()
ax.set_title("03 — Curvas de transferência dos dois modos (entrada de −1000 a 1000)")
salvar(fig, P, "03_curvas_de_transferencia.png")
