"""Imagens de Correlacao2D._preparar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


fig, ax = plt.subplots(figsize=(12, 4.6)); ax.axis("off")
casos = [
    ("imagem uint8 (H,W)", np.zeros((4, 5), np.uint8), np.ones((3, 3))),
    ("imagem RGB (H,W,3)", np.zeros((4, 5, 3), np.uint8), np.ones((3, 3))),
    ("imagem RGBA (H,W,4)", np.zeros((4, 5, 4), np.uint8), np.ones((3, 3))),
    ("kernel lista [[1,2],[3,4]]", np.zeros((4, 5)), [[1, 2], [3, 4]]),
    ("kernel 1D [1,2,3]", np.zeros((4, 5)), np.array([1, 2, 3])),
    ("kernel vazio (0,0)", np.zeros((4, 5)), np.zeros((0, 0))),
    ("imagem 1D", np.zeros(5), np.ones((3, 3))),
    ("imagem (H,W,0)", np.zeros((4, 5, 0)), np.ones((3, 3))),
]
linhas = []
for nome, img, k in casos:
    try:
        a, b = Correlacao2D._preparar(img, k)
        linhas.append(f"{nome:<28} → img {str(a.shape):<10} {a.dtype}   kernel {str(b.shape):<7} {b.dtype}")
    except ValueError as e:
        linhas.append(f"{nome:<28} → ValueError: {e}")
ax.text(0, 0.97, "\n".join(linhas), family="monospace", fontsize=10.5, va="top")
ax.set_title("01 — O que _preparar faz com cada tipo de entrada")
salvar(fig, P, "01_casos_de_entrada.png")

rgba = np.dstack([testpat()[:256, :256], np.tile(np.linspace(0, 255, 256), (256, 1)).astype(np.uint8)])
img, _ = Correlacao2D._preparar(rgba, np.ones((1, 1)))
fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
axs[0].imshow(rgba); axs[0].set_title("02a — RGBA (alfa de 0 a 255 da esquerda p/ direita)")
axs[1].imshow(rgba[:, :, 3], cmap="gray"); axs[1].set_title("02b — canal alfa (transparência)")
axs[2].imshow(img.astype(np.uint8)); axs[2].set_title(f"02c — após _preparar: {img.shape}, alfa descartado")
for a in axs: a.axis("off")
salvar(fig, P, "02_descarte_do_alfa.png")

fig, ax = plt.subplots(figsize=(10, 3.2)); ax.axis("off")
ax.text(0, .9, "Por que converter para float64?\n\n"
        "  uint8:   np.uint8(200) + np.uint8(100) = " + str((np.array([200], np.uint8) + np.array([100], np.uint8))[0]) + "   (deu a volta: 300 − 256)\n"
        "  uint8:   np.uint8(10)  − np.uint8(20)  = " + str((np.array([10], np.uint8) - np.array([20], np.uint8))[0]) + "  (negativo vira 246)\n"
        "  float64: 200.0 + 100.0 = 300.0;  10.0 − 20.0 = −10.0   (correto)\n\n"
        "A correlação soma muitos produtos e Sobel/Laplaciano geram negativos.",
        family="monospace", fontsize=10.5, va="top")
ax.set_title("03 — Estouro em uint8")
salvar(fig, P, "03_por_que_float64.png")
