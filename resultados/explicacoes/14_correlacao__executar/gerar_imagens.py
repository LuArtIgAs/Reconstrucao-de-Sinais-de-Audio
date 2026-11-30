"""Imagens de Correlacao2D._executar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


tp = testpat()[384:640, 384:640].astype(float)
k = Kernels.media(9)
fig, axs = plt.subplots(2, 4, figsize=(18, 9))
axs[0, 0].imshow(tp.astype(np.uint8)); axs[0, 0].set_title("01a — entrada RGB (H,W,3)")
saidas = []
for c, nome in enumerate("RGB"):
    axs[0, c + 1].imshow(tp[:, :, c], cmap="gray", vmin=0, vmax=255); axs[0, c + 1].set_title(f"canal {nome} (entrada)")
    s = Correlacao2D._correlacionar_canal_rapida(tp[:, :, c], k); saidas.append(s)
    axs[1, c + 1].imshow(s, cmap="gray", vmin=0, vmax=255); axs[1, c + 1].set_title(f"canal {nome} filtrado (média 9x9)")
out = Correlacao2D._executar(tp, k)
axs[1, 0].imshow(np.clip(out, 0, 255).astype(np.uint8)); axs[1, 0].set_title(f"01b — np.stack(..., axis=2) → {out.shape}")
for a in axs.ravel(): a.axis("off")
fig.suptitle("01 — Imagem colorida: cada canal é filtrado separadamente e depois empilhado")
salvar(fig, P, "01_canal_a_canal.png")
