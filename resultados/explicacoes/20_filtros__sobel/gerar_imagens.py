"""Imagens de FiltroEspacial.sobel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
F = FiltroEspacial()


tp = testpat()[300:720, 300:720]
gx, gy, mag = F.sobel(tp)
fig, axs = plt.subplots(1, 4, figsize=(20, 5.3))
axs[0].imshow(tp); axs[0].set_title("01a — entrada RGB")
axs[1].imshow(ManipuladorImagem.para_uint8(gx, "abs_norm"), cmap="gray"); axs[1].set_title("01b — |gx|")
axs[2].imshow(ManipuladorImagem.para_uint8(gy, "abs_norm"), cmap="gray"); axs[2].set_title("01c — |gy|")
axs[3].imshow(ManipuladorImagem.para_uint8(mag, "abs_norm"), cmap="gray"); axs[3].set_title("01d — magnitude = hypot(gx, gy)")
for a in axs: a.axis("off")
salvar(fig, P, "01_gx_gy_magnitude.png")

c = shapes_cinza()[90:310, 80:370]
gx, gy, mag = F.sobel(c)
ang = np.degrees(np.arctan2(gy, gx)); ang[mag < 1] = np.nan
fig, axs = plt.subplots(1, 3, figsize=(16, 4.8))
axs[0].imshow(c, cmap="gray"); axs[0].set_title("02a — triângulo")
axs[1].imshow(mag, cmap="inferno"); axs[1].set_title("02b — magnitude: mesma força em todas as bordas")
im = axs[2].imshow(ang, cmap="hsv", vmin=-180, vmax=180); axs[2].set_title("02c — direção atan2(gy, gx) (só p/ ilustrar)")
fig.colorbar(im, ax=axs[2], fraction=.046, label="graus")
for a in axs: a.axis("off")
salvar(fig, P, "02_magnitude_e_direcao.png")

cor = np.zeros((60, 60, 3), np.uint8); cor[:, :30] = (255, 0, 0); cor[:, 30:] = (0, 160, 0)
_, _, m = F.sobel(cor)
fig, axs = plt.subplots(1, 3, figsize=(12, 4))
axs[0].imshow(cor); axs[0].set_title("03a — vermelho | verde")
axs[1].imshow(ManipuladorImagem.para_cinza(cor), cmap="gray", vmin=0, vmax=255); axs[1].set_title(f"03b — cinza: {0.299 * 255:.1f} | {0.587 * 160:.1f}")
mi = m[3:-3, 3:-3]  # descarta a moldura: a borda imagem↔zeros do padding domina a escala
axs[2].imshow(mi, cmap="gray"); axs[2].set_title(f"03c — magnitude no interior\n(borda R|G = {mi.max():.1f} ≈ 4 × (93,9 − 76,2))")
for a in axs: a.axis("off")
fig.suptitle("03 — Sobel trabalha no cinza: a borda existe porque as luminâncias diferem")
salvar(fig, P, "03_conversao_para_cinza.png")
