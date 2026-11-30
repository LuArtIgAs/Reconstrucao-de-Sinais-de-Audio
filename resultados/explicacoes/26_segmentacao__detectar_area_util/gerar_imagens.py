"""Imagens de SegmentadorGraficos._detectar_area_util (painel (a))."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()

from src.segmentacao import (LIMIAR_BRANCO, LIMIAR_LINHA_GRADE, LIMIAR_ACROMATICO, MARGEM_ESQ_MEDIANA,  # noqa: E402
                             MARGEM_DIR_MEDIANA, FRAC_PIXELS_GRADE, FOLGA_GRADE, MARGEM_ESQ_GRADE_V,
                             MARGEM_DIR_GRADE_V, MARGEM_GRADE_H)

roi = segmentar()[0]
painel = roi.roi_painel
geo = S._detectar_area_util(painel)
cinza = ManipuladorImagem.para_cinza(painel)
ac = (painel.max(2).astype(np.int16) - painel.min(2).astype(np.int16)) < LIMIAR_ACROMATICO
H, W = cinza.shape

# 00 entrada
fig, ax = plt.subplots(figsize=(13, 4.5)); ax.imshow(painel)
ax.set_title(f"00 — Entrada: painel (a) recortado por detectar_faixas_paineis  ({H}x{W} px)")
salvar(fig, P, "00_entrada_painel.png")

# 01 acromatico
fig, axs = plt.subplots(1, 2, figsize=(16, 4))
axs[0].imshow(painel.max(2).astype(int) - painel.min(2).astype(int), cmap="magma"); axs[0].set_title("01a — max(R,G,B) − min(R,G,B)  (cinza ≈ 0, azul alto)")
axs[1].imshow(ac, cmap="gray"); axs[1].set_title(f"01b — acromático = diferença < {LIMIAR_ACROMATICO} (branco = sem cor)")
for a in axs: a.axis("off")
salvar(fig, P, "01_mascara_acromatica.png")

# 02 extensao vertical
med = np.median(cinza[:, MARGEM_ESQ_MEDIANA:-MARGEM_DIR_MEDIANA], axis=1)
ry0, ry1 = geo.bbox[0], geo.bbox[1]
fig, axs = plt.subplots(1, 2, figsize=(15, 4.8), sharey=True, gridspec_kw={"width_ratios": [3, 1]})
axs[0].imshow(painel, aspect="auto"); axs[0].axhspan(ry0, ry1, color="lime", alpha=.15)
axs[0].axvspan(0, MARGEM_ESQ_MEDIANA, color="red", alpha=.15); axs[0].axvspan(W - MARGEM_DIR_MEDIANA, W, color="red", alpha=.15)
axs[0].set_title(f"02a — colunas ignoradas (vermelho) e faixa branca achada (verde) y={ry0}..{ry1}")
axs[1].plot(med, np.arange(H), "k"); axs[1].axvline(LIMIAR_BRANCO, color="orange", ls="--")
axs[1].set_title("02b — mediana de cada linha"); axs[1].set_xlabel("cinza")
salvar(fig, P, "02_extensao_vertical.png")

# 03 grade vertical
fc, fa = cinza[ry0:ry1 + 1], ac[ry0:ry1 + 1]
gpx = fa & (fc < LIMIAR_LINHA_GRADE)
frac_c = gpx.mean(axis=0)
cols = np.where(frac_c > FRAC_PIXELS_GRADE)[0]
grupos = S._agrupar_indices(cols, FOLGA_GRADE)
cv = S._centros_dos_grupos(grupos, MARGEM_ESQ_GRADE_V, W - MARGEM_DIR_GRADE_V)
fig, axs = plt.subplots(3, 1, figsize=(15, 9), sharex=True, gridspec_kw={"height_ratios": [2, 2, 1.3]})
axs[0].imshow(gpx, cmap="gray_r", aspect="auto"); axs[0].set_title(f"03a — pixel de grade = acromático E cinza < {LIMIAR_LINHA_GRADE:.0f}  (a curva azul some)")
axs[1].imshow(painel[ry0:ry1 + 1], aspect="auto")
for c in cv: axs[1].axvline(c, color="lime", lw=1.2)
axs[1].axvline(cv[0], color="red", lw=2.5); axs[1].axvline(cv[-1], color="red", lw=2.5)
axs[1].set_title(f"03b — {len(cv)} linhas verticais; 1ª e última (vermelho) = eixos  x0={geo.bbox[2]}, x1={geo.bbox[3]}")
axs[2].plot(frac_c, "k", lw=.8); axs[2].axhline(FRAC_PIXELS_GRADE, color="orange", ls="--"); axs[2].set_ylabel("fração")
axs[2].set_title(f"03c — fração de pixels de grade por coluna  |  dx_grade = mediana(diff) = {geo.dx_grade} px → "
                 f"{geo.n_intervalos} intervalos × 50 ms = {geo.duracao_s} s", fontsize=9)
salvar(fig, P, "03_grade_vertical.png")

# 04 grade horizontal
x0, x1 = geo.bbox[2], geo.bbox[3]
pc, pa = cinza[ry0:ry1 + 1, x0:x1 + 1], ac[ry0:ry1 + 1, x0:x1 + 1]
frac_l = (pa & (pc < LIMIAR_LINHA_GRADE)).mean(axis=1)
ch = S._centros_dos_grupos(S._agrupar_indices(np.where(frac_l > FRAC_PIXELS_GRADE)[0], FOLGA_GRADE), MARGEM_GRADE_H, pc.shape[0] - MARGEM_GRADE_H)
rotulos = ["+75%", "+50%", "+25%", "0%", "−25%", "−50%", "−75%"]
fig, axs = plt.subplots(1, 2, figsize=(15, 5.5), sharey=True, gridspec_kw={"width_ratios": [3, 1]})
axs[0].imshow(painel[ry0:ry1 + 1, x0:x1 + 1], aspect="auto")
for c in ch: axs[0].axhline(c, color="lime", lw=1)
axs[0].axhline(geo.y_zero, color="red", lw=2, ls="--")
for c, r in zip(ch, rotulos if len(ch) == 7 else [""] * len(ch)): axs[0].text(5, c - 2, r, color="green", fontsize=8)
axs[0].set_title(f"04a — {len(ch)} linhas horizontais; y_zero = (1ª+última)/2 = {geo.y_zero}  (vermelho)")
axs[1].plot(frac_l, np.arange(len(frac_l)), "k"); axs[1].axvline(FRAC_PIXELS_GRADE, color="orange", ls="--")
axs[1].set_title("04b — fração por linha")
salvar(fig, P, "04_grade_horizontal.png")

# 05 calibracao
fig, ax = plt.subplots(figsize=(13, 5.5))
ax.imshow(painel[ry0:ry1 + 1, x0:x1 + 1], aspect="auto")
ax.annotate("", (12, ch[0]), (12, ch[-1]), arrowprops=dict(arrowstyle="<->", color="red", lw=2))
ax.text(18, (ch[0] + ch[-1]) / 2, f"{ch[-1] - ch[0]:.1f} px = 150%\n→ 25% = {(ch[-1] - ch[0]) / 6:.2f} px\n→ 100% = {geo.px_por_100pct:.1f} px",
        color="red", fontsize=10, bbox=dict(facecolor="white", alpha=.85))
ax.annotate("", (cv[0] - x0, 15), (cv[1] - x0, 15), arrowprops=dict(arrowstyle="<->", color="blue", lw=2))
ax.text(cv[1] - x0 + 8, 18, f"dx = {geo.dx_grade} px = 50 ms", color="blue", fontsize=10, bbox=dict(facecolor="white", alpha=.85))
ax.set_title(f"05 — Retorno: bbox={geo.bbox}, y_zero={geo.y_zero}, px_por_100pct={geo.px_por_100pct}, dx={geo.dx_grade}, n={geo.n_intervalos}, dur={geo.duracao_s}s", fontsize=9)
salvar(fig, P, "05_calibracao_resultado.png")
