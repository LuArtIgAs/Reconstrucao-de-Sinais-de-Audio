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



# ----------------------------------------------------------------------
# Painel (c) VSD: usado nos contraexemplos 06 e 07 (o sopro denso é o pior caso)
# ----------------------------------------------------------------------
roi_c = segmentar()[2]
pc_ = roi_c.roi_painel
geo_c = S._detectar_area_util(pc_)
cz_c = ManipuladorImagem.para_cinza(pc_)
ac_c = (pc_.max(2).astype(np.int16) - pc_.min(2).astype(np.int16)) < LIMIAR_ACROMATICO
a0, a1 = geo_c.bbox[0], geo_c.bbox[1]
Wc = pc_.shape[1]


def centros_verticais(mascara_grade):
    frac = mascara_grade[a0:a1 + 1].mean(axis=0)
    cs = S._centros_dos_grupos(S._agrupar_indices(np.where(frac > FRAC_PIXELS_GRADE)[0], FOLGA_GRADE),
                               MARGEM_ESQ_GRADE_V, Wc - MARGEM_DIR_GRADE_V)
    return frac, cs


fr_c, cv_c = centros_verticais(ac_c & (cz_c < LIMIAR_LINHA_GRADE))

# ----------------------------------------------------------------------
# 06 — Contraexemplo: sem a máscara acromática
# ----------------------------------------------------------------------
fr_sem, cv_sem = centros_verticais(cz_c < LIMIAR_LINHA_GRADE)   # só "escuro", sem exigir "sem cor"
dx_sem = float(np.median(np.diff(cv_sem)))
n_sem = int(round((cv_sem[-1] - cv_sem[0]) / dx_sem))
falsos = [c for c in cv_sem if min(abs(c - v) for v in cv_c) > 3]
fig, axs = plt.subplots(2, 1, figsize=(15, 7.5), sharex=True)
axs[0].imshow(pc_[a0:a1 + 1], aspect="auto")
for c in cv_sem:
    axs[0].axvline(c, color="red" if c in falsos else "lime", lw=1.8 if c in falsos else 1)
axs[0].set_title(f"06a — painel (c) SEM a máscara acromática: {len(cv_sem)} 'linhas verticais' ({len(falsos)} falsas, em vermelho)"
                 f"  →  dx = {dx_sem:.1f} px, n = {n_sem}, duração = {n_sem * 0.05:.2f} s  ✗", fontsize=10)
axs[1].plot(fr_sem, color="red", lw=.9, label="sem máscara (cinza < 240)")
axs[1].plot(fr_c, color="k", lw=.9, label="com máscara (acromático E cinza < 240)")
axs[1].axhline(FRAC_PIXELS_GRADE, color="orange", ls="--", label=f"limiar {FRAC_PIXELS_GRADE}")
axs[1].set_ylabel("fração por coluna"); axs[1].legend(loc="upper right", fontsize=9)
axs[1].set_title(f"06b — COM a máscara a curva azul não conta: dx = {geo_c.dx_grade} px, n = {geo_c.n_intervalos}, "
                 f"duração = {geo_c.duracao_s} s  ✓", fontsize=10)
salvar(fig, P, "06_sem_mascara_acromatica.png")
print(f"sem mascara (c): {len(cv_sem)} linhas, falsas={falsos}, dx={dx_sem}, n={n_sem}")

# ----------------------------------------------------------------------
# 07 — Robustez: linha vertical perdida no painel (c) VSD
# ----------------------------------------------------------------------
d_c = np.diff(cv_c)
i_buraco = int(np.argmax(d_c)); x_perdida = (cv_c[i_buraco] + cv_c[i_buraco + 1]) / 2
fig, axs = plt.subplots(1, 2, figsize=(17, 5), gridspec_kw={"width_ratios": [2.2, 1]})
axs[0].imshow(pc_[a0:a1 + 1], aspect="auto")
for c in cv_c: axs[0].axvline(c, color="lime", lw=1)
axs[0].axvline(x_perdida, color="red", lw=2, ls="--")
axs[0].text(x_perdida + 6, 150, f"linha perdida\n(x ≈ {x_perdida:.0f}, coberta\npelo sopro)", color="red", fontsize=9,
            bbox=dict(facecolor="white", alpha=.85))
axs[0].set_title(f"07a — painel (c) VSD: {len(cv_c)} linhas detectadas em vez de 11")
cores = ["red" if i == i_buraco else "tab:blue" for i in range(len(d_c))]
axs[1].bar(range(len(d_c)), d_c, color=cores)
axs[1].axhline(np.median(d_c), color="green", lw=2, label=f"mediana = {np.median(d_c):.1f}")
axs[1].axhline(np.mean(d_c), color="orange", lw=2, ls="--", label=f"média = {np.mean(d_c):.1f}")
axs[1].set_xlabel("intervalo entre linhas vizinhas"); axs[1].set_ylabel("px"); axs[1].legend(fontsize=9)
n_med = round((cv_c[-1] - cv_c[0]) / np.median(d_c)); n_mean = round((cv_c[-1] - cv_c[0]) / np.mean(d_c))
axs[1].set_title(f"07b — diff: com mediana n = {n_med} ✓   |   com média n = {n_mean} ✗", fontsize=10)
salvar(fig, P, "07_robustez_linha_perdida.png")
print(f"vsd: {len(cv_c)} linhas, perdida x~{x_perdida}, mediana={np.median(d_c)}, media={np.mean(d_c):.2f}, n_med={n_med}, n_mean={n_mean}")

# ----------------------------------------------------------------------
# 08 — Zoom: de pixels a um centro de linha de grade (painel (a), x ≈ 98)
# ----------------------------------------------------------------------
zx0, zx1, zy0, zy1 = 94, 104, 42, 52                     # janela em coordenadas do painel
zoom = cinza[zy0:zy1, zx0:zx1]
eh_g = ac[zy0:zy1, zx0:zx1] & (zoom < LIMIAR_LINHA_GRADE)
fig, axs = plt.subplots(1, 3, figsize=(19, 5.2), gridspec_kw={"width_ratios": [1.25, 1.1, 0.9]})
axs[0].imshow(zoom, cmap="gray", vmin=0, vmax=255)
for (i, j), v in np.ndenumerate(zoom):
    axs[0].text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                color="red" if eh_g[i, j] else ("white" if v < 128 else "black"), weight="bold" if eh_g[i, j] else None)
axs[0].set_xticks(range(zx1 - zx0)); axs[0].set_xticklabels(range(zx0, zx1))
axs[0].set_yticks(range(zy1 - zy0)); axs[0].set_yticklabels(range(zy0, zy1))
axs[0].set_title("08a — cinza de cada pixel (vermelho = pixel de grade:\nacromático E < 240)", fontsize=10)
axs[0].set_xlabel("coluna x"); axs[0].set_ylabel("linha y (painel)")
xs_ = np.arange(zx0, zx1)
cores_ = ["tab:green" if frac_c[x] > FRAC_PIXELS_GRADE else "lightgray" for x in xs_]
axs[1].bar(xs_, frac_c[xs_], color=cores_)
axs[1].axhline(FRAC_PIXELS_GRADE, color="orange", ls="--", label=f"limiar {FRAC_PIXELS_GRADE}")
for x in xs_: axs[1].text(x, frac_c[x] + .02, f"{frac_c[x]:.2f}", ha="center", fontsize=8)
axs[1].set_xticks(xs_); axs[1].set_ylim(0, 1.12); axs[1].legend(fontsize=9)
axs[1].set_title(f"08b — fração de pixels de grade em cada coluna\n(nas {ry1 - ry0 + 1} linhas ry0..ry1)", fontsize=10)
grupo = [int(x) for x in xs_ if frac_c[x] > FRAC_PIXELS_GRADE]
axs[2].axis("off")
axs[2].text(0.02, 0.95,
            "08c — de colunas a um centro\n\n"
            f"colunas > {FRAC_PIXELS_GRADE}:  {grupo}\n\n"
            f"_agrupar_indices(folga={FOLGA_GRADE})\n   → um grupo: {grupo}\n\n"
            f"_centros_dos_grupos\n   → média = {np.mean(grupo):.1f}\n\n"
            "A linha tem 2 px de espessura,\nmas vira UM número: x = "
            f"{np.mean(grupo):.1f}.\n\nO mesmo vale para os eixos:\n[31, 32, 33] → 32.0   e   [698, 699, 700] → 699.0",
            va="top", fontsize=11, family="monospace")
salvar(fig, P, "08_zoom_linha_de_grade.png")
