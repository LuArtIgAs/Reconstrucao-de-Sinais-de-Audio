"""Imagens de SegmentadorGraficos._proeminencia_azul."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


roi = segmentar()[0]
rp = roi.roi_plot
r, g, b = (rp[:, :, i].astype(float) for i in range(3))
pb = S._proeminencia_azul(rp)
fig, axs = plt.subplots(3, 2, figsize=(16, 10))
axs[0, 0].imshow(rp); axs[0, 0].set_title("01a — roi_plot (RGB)")
axs[0, 1].imshow(b, cmap="Blues_r", vmin=0, vmax=255); axs[0, 1].set_title("01b — B (sozinho não basta: o branco tem B=255)")
axs[1, 0].imshow(np.maximum(r, g), cmap="gray", vmin=0, vmax=255); axs[1, 0].set_title("01c — max(R, G)")
im = axs[1, 1].imshow(b - np.maximum(r, g), cmap="coolwarm", vmin=-150, vmax=150); axs[1, 1].set_title("01d — B − max(R, G)  (antes do max(0, ·))")
fig.colorbar(im, ax=axs[1, 1], fraction=.03)
axs[2, 0].imshow(pb, cmap="magma"); axs[2, 0].set_title(f"01e — P_B = max(0, B − max(R,G))   max = {pb.max():.0f}")
axs[2, 1].imshow(pb > 20, cmap="gray_r"); axs[2, 1].set_title("01f — P_B > 20 (limiar_azul): sobram curva e textos")
for a in axs.ravel(): a.axis("off")
salvar(fig, P, "01_passo_a_passo.png")

amostras = {"branco": (255, 255, 255), "cinza grade": (200, 200, 200), "preto texto": (0, 0, 0),
            "azul curva": (60, 60, 200), "azul claro (borda)": (180, 180, 235), "vermelho": (220, 40, 40)}
fig, ax = plt.subplots(figsize=(12, 3))
for k, (n, c) in enumerate(amostras.items()):
    v = max(0, c[2] - max(c[0], c[1]))
    ax.add_patch(mpatches.Rectangle((k, 0), .9, .9, color=np.array(c) / 255, ec="k"))
    ax.text(k + .45, -.15, f"{n}\nRGB={c}\nP_B = {v}", ha="center", va="top", fontsize=9)
ax.set_xlim(-.1, len(amostras)); ax.set_ylim(-1, 1); ax.axis("off")
ax.set_title("02 — P_B de cores típicas da figura")
salvar(fig, P, "02_cores_tipicas.png")

y = int(round(roi.y_zero)) - 30
fig, ax = plt.subplots(figsize=(13, 3.5))
ax.plot(ManipuladorImagem.para_cinza(rp)[:, 300], label="cinza (coluna x=300)")
ax.plot(pb[:, 300], label="P_B (coluna x=300)")
ax.set_xlabel("y"); ax.legend(); ax.grid(alpha=.3)
ax.set_title("03 — Ao longo de uma coluna: no cinza, grade e curva são vales; em P_B só a curva vira pico")
salvar(fig, P, "03_perfil_coluna.png")
