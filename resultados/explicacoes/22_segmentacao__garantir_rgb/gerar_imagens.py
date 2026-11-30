"""Imagens de SegmentadorGraficos._garantir_rgb."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


rgb = figura()[:250]
rgba = np.dstack([rgb, np.full(rgb.shape[:2], 128, np.uint8)])
out = S._garantir_rgb(rgba)
fig, axs = plt.subplots(1, 3, figsize=(16, 4.4))
axs[0].imshow(rgba); axs[0].set_title(f"01a — RGBA {rgba.shape} (alfa = 128: meio transparente)")
axs[1].imshow(rgba[:, :, 3], cmap="gray", vmin=0, vmax=255); axs[1].set_title("01b — canal alfa (descartado)")
axs[2].imshow(out); axs[2].set_title(f"01c — _garantir_rgb → {out.shape}  (view, sem cópia)")
for a in axs: a.axis("off")
salvar(fig, P, "01_rgba_para_rgb.png")

fig, ax = plt.subplots(figsize=(10, 3)); ax.axis("off")
linhas = []
for nome, arr in [("(H,W,3)", np.zeros((2, 2, 3))), ("(H,W,4)", np.zeros((2, 2, 4))), ("(H,W)", np.zeros((2, 2))), ("(H,W,1)", np.zeros((2, 2, 1)))]:
    try:
        linhas.append(f"{nome:<10} → {S._garantir_rgb(arr).shape}")
    except ValueError as e:
        linhas.append(f"{nome:<10} → ValueError: {e}")
ax.text(0, .9, "\n".join(linhas), family="monospace", fontsize=11, va="top"); ax.set_title("02 — Casos aceitos e recusados")
salvar(fig, P, "02_casos.png")
