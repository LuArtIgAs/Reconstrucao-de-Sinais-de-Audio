"""Imagens de ExtratorSinalAudio.filtrar_estrutura."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()


for roi in segmentar():
    s, mag, lap = E.filtrar_estrutura(roi.mapa_curva_limpa)
    fig, axs = plt.subplots(4, 1, figsize=(13, 12))
    axs[0].imshow(roi.mapa_curva_limpa, cmap="magma"); axs[0].set_title("01a — entrada: mapa_curva_limpa")
    axs[1].imshow(s, cmap="magma"); axs[1].set_title("01b — Gaussiano 3x3, σ=0.8 → mapa_suavizado (é o que alimenta a extração)")
    axs[2].imshow(mag, cmap="inferno"); axs[2].set_title("01c — magnitude de Sobel do suavizado (bordas do traço; só análise visual)")
    v = np.percentile(np.abs(lap), 99.5)
    axs[3].imshow(lap, cmap="coolwarm", vmin=-v, vmax=v); axs[3].set_title("01d — Laplaciano do suavizado (miolo negativo, bordas positivas; só análise visual)")
    for a in axs: a.axis("off")
    fig.suptitle(roi.rotulo)
    salvar(fig, P, f"01_tres_saidas_{roi.nome}.png")

roi = segmentar()[0]
s, mag, lap = E.filtrar_estrutura(roi.mapa_curva_limpa)
x = 400; ys = slice(95, 130)
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(range(95, 130), roi.mapa_curva_limpa[ys, x], "k-o", ms=3, label="mapa_curva_limpa")
ax.plot(range(95, 130), s[ys, x], "-o", ms=3, label="Gaussiano")
ax.plot(range(95, 130), mag[ys, x], "-", label="Sobel |∇|")
ax.plot(range(95, 130), lap[ys, x], "-", label="Laplaciano")
ax.axhline(0, color="gray", lw=.6); ax.set_xlabel("y (linha)"); ax.legend(); ax.grid(alpha=.3)
ax.set_title(f"02 — Corte vertical na coluna x={x} do painel (a): o traço visto pelos três filtros")
salvar(fig, P, "02_corte_vertical.png")
