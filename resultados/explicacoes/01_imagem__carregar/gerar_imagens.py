"""Imagens de ManipuladorImagem.carregar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)

from PIL import Image  # noqa: E402

caminho = RAIZ / "Figure1.png"
rgb = ManipuladorImagem.carregar(caminho, modo="RGB")
cinza_L = ManipuladorImagem.carregar(caminho, modo="L")
with Image.open(caminho) as im:
    tam_pillow = im.size
    buf = np.frombuffer(im.convert("RGB").tobytes(), dtype=np.uint8)

# 01 — bytes -> reshape
fig, axs = plt.subplots(1, 3, figsize=(15, 5), gridspec_kw={"width_ratios": [1.6, 1, 1]})
n = 24
axs[0].bar(range(n), buf[:n], color=["red", "green", "blue"] * (n // 3))
axs[0].set_title("01a — tobytes(): vetor 1D de " + f"{buf.size:,}".replace(",", ".") + f" bytes\n(primeiros {n}: R, G, B, R, G, B, ...)")
axs[0].set_xlabel("posição no buffer"); axs[0].set_ylabel("valor (0–255)")
# bloco 6x6 sobre a curva azul (primeiro pixel bem azul da figura)
azul = (rgb[:, :, 2].astype(int) - rgb[:, :, :2].max(axis=2)) > 60
yb, xb = np.argwhere(azul)[len(np.argwhere(azul)) // 3]
blk = rgb[yb - 3:yb + 3, xb - 3:xb + 3]
axs[1].imshow(blk, interpolation="nearest")
for (i, j), _ in np.ndenumerate(blk[:, :, 0]):
    axs[1].text(j, i, "\n".join(str(v) for v in blk[i, j]), ha="center", va="center", fontsize=6)
axs[1].set_title(f"01b — reshape((altura, largura, 3))\nbloco 6x6 em y={yb}, x={xb} (R/G/B por pixel)")
axs[2].axis("off")
axs[2].text(0, 0.95, "Pillow:   im.size  = (largura, altura) = " + str(tam_pillow), fontsize=11, va="top", family="monospace")
axs[2].text(0, 0.80, "NumPy:    arr.shape = (altura, largura, C)\n          = " + str(rgb.shape), fontsize=11, va="top", family="monospace")
axs[2].text(0, 0.55, "Por isso o código faz\n  largura, altura = im_conv.size\ne depois reshape((altura, largura, ...)).", fontsize=11, va="top")
axs[2].text(0, 0.25, f"dtype = {rgb.dtype}\ngravável = {rgb.flags.writeable}", fontsize=11, va="top", family="monospace")
salvar(fig, P, "01_bytes_para_matriz.png")

# 02 — modos
fig, axs = plt.subplots(1, 4, figsize=(17, 5))
axs[0].imshow(rgb); axs[0].set_title(f"02a — modo='RGB'  shape={rgb.shape}")
for k, (nome, cmap) in enumerate([("R", "Reds_r"), ("G", "Greens_r"), ("B", "Blues_r")]):
    pass
axs[1].imshow(cinza_L, cmap="gray", vmin=0, vmax=255); axs[1].set_title(f"02b — modo='L'  shape={cinza_L.shape}")
axs[2].imshow(rgb[:, :, 2], cmap="gray", vmin=0, vmax=255); axs[2].set_title("02c — canal B de 'RGB' (curva azul clara)")
dif = cinza_L.astype(float) - ManipuladorImagem.para_cinza(rgb)
im = axs[3].imshow(dif, cmap="coolwarm", vmin=-1, vmax=1)
axs[3].set_title(f"02d — 'L' (Pillow) − para_cinza (projeto)\nmax |dif| = {np.abs(dif).max():.2f} (só arredondamento)")
fig.colorbar(im, ax=axs[3], fraction=0.046)
salvar(fig, P, "02_modos_de_conversao.png")

# 03 — copia gravavel
fig, ax = plt.subplots(figsize=(9, 3.2)); ax.axis("off")
ro = np.frombuffer(b"\x01\x02\x03", dtype=np.uint8)
txt = ("np.frombuffer(...)        → writeable = " + str(ro.flags.writeable) + "  (somente leitura, aponta para o buffer do Pillow)\n"
       ".reshape(...).copy()      → writeable = " + str(rgb.flags.writeable) + "   (cópia própria, pode ser modificada)\n\n"
       "Sem o .copy(), qualquer 'arr[...] = valor' no resto do pipeline daria\n"
       "ValueError: assignment destination is read-only.")
ax.text(0, 0.9, txt, family="monospace", fontsize=10, va="top")
ax.set_title("03 — Por que o .copy() no final")
salvar(fig, P, "03_copia_gravavel.png")
