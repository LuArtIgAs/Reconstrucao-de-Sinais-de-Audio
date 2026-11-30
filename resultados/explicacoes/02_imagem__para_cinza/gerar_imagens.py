"""Imagens de ManipuladorImagem.para_cinza."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

from src.imagem import PESO_R, PESO_G, PESO_B  # noqa: E402

tp = testpat()
r, g, b = (tp[:, :, i].astype(float) for i in range(3))
cinza = ManipuladorImagem.para_cinza(tp)
media_simples = (r + g + b) / 3

fig, axs = plt.subplots(1, 4, figsize=(18, 5))
axs[0].imshow(tp); axs[0].set_title("01a — Entrada RGB (testpat)")
axs[1].imshow(PESO_R * r, cmap="gray", vmin=0, vmax=255); axs[1].set_title(f"01b — {PESO_R} · R")
axs[2].imshow(PESO_G * g, cmap="gray", vmin=0, vmax=255); axs[2].set_title(f"01c — {PESO_G} · G")
axs[3].imshow(PESO_B * b, cmap="gray", vmin=0, vmax=255); axs[3].set_title(f"01d — {PESO_B} · B")
for a in axs: a.axis("off")
salvar(fig, P, "01_contribuicao_de_cada_canal.png")

fig, axs = plt.subplots(1, 3, figsize=(16, 5.5))
axs[0].imshow(cinza, cmap="gray", vmin=0, vmax=255); axs[0].set_title("02a — para_cinza: 0.299R + 0.587G + 0.114B")
axs[1].imshow(media_simples, cmap="gray", vmin=0, vmax=255); axs[1].set_title("02b — (comparação) média simples (R+G+B)/3")
im = axs[2].imshow(cinza - media_simples, cmap="coolwarm", vmin=-60, vmax=60)
axs[2].set_title("02c — diferença (a) − (b)\nverde fica mais claro, azul mais escuro")
fig.colorbar(im, ax=axs[2], fraction=0.046)
for a in axs: a.axis("off")
salvar(fig, P, "02_luminancia_vs_media.png")

cores = {"vermelho": (255, 0, 0), "verde": (0, 255, 0), "azul": (0, 0, 255), "amarelo": (255, 255, 0),
         "ciano": (0, 255, 255), "magenta": (255, 0, 255), "branco": (255, 255, 255), "cinza 128": (128, 128, 128)}
fig, ax = plt.subplots(figsize=(11, 3.6))
for k, (nome, c) in enumerate(cores.items()):
    y = PESO_R * c[0] + PESO_G * c[1] + PESO_B * c[2]
    ax.add_patch(mpatches.Rectangle((k, 1), 0.9, 0.9, color=np.array(c) / 255))
    ax.add_patch(mpatches.Rectangle((k, 0), 0.9, 0.9, color=str(y / 255)))
    ax.text(k + 0.45, -0.25, f"{nome}\nY={y:.1f}", ha="center", va="top", fontsize=9)
ax.set_xlim(-0.1, len(cores)); ax.set_ylim(-0.9, 2); ax.axis("off")
ax.set_title("03 — Cores puras (em cima) e o cinza que para_cinza devolve (embaixo)")
salvar(fig, P, "03_cores_puras.png")

fig, ax = plt.subplots(figsize=(10, 3.6)); ax.axis("off")
casos = [("(H, W)", np.zeros((4, 5))), ("(H, W, 1)", np.zeros((4, 5, 1))), ("(H, W, 3)", np.zeros((4, 5, 3))),
         ("(H, W, 4) RGBA", np.zeros((4, 5, 4))), ("(H, W, 2)", np.zeros((4, 5, 2)))]
linhas = []
for nome, arr in casos:
    try:
        out = ManipuladorImagem.para_cinza(arr); res = f"→ {out.shape} {out.dtype}"
    except ValueError as e:
        res = f"→ ValueError: {e}"
    linhas.append(f"{nome:<16} {res}")
ax.text(0, 0.95, "\n".join(linhas), family="monospace", fontsize=11, va="top")
ax.set_title("04 — Formas de entrada aceitas")
salvar(fig, P, "04_formas_aceitas.png")
