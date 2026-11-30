"""Imagens de SegmentadorGraficos.segmentar (orquestra Etapas 1 e 2)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


rgb = figura(); rois = segmentar()
paineis = S.detectar_faixas_paineis(rgb)

# ----------------------------------------------------------------------
# 01 — As 3 áreas úteis na figura
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 9.5)); ax.imshow(rgb)
for roi, n in zip(rois, NOMES):
    y0, y1, x0, x1 = roi.bbox_plot
    ax.add_patch(mpatches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=CORES_SINAIS[n], lw=2.5))
    ax.text(x0 + 4, y0 + 14, f"{roi.rotulo}  bbox_plot={roi.bbox_plot}", color="white", fontsize=8,
            bbox=dict(facecolor=CORES_SINAIS[n], alpha=.85))
ax.set_title("01 — As 3 áreas úteis (bbox_plot) em coordenadas da figura")
salvar(fig, P, "01_bboxes_na_figura.png")

# ----------------------------------------------------------------------
# 02 — Os campos de cada RoiGrafico
# ----------------------------------------------------------------------
for roi, n in zip(rois, NOMES):
    fig, axs = plt.subplots(2, 3, figsize=(18, 7))
    axs[0, 0].imshow(roi.roi_painel); axs[0, 0].set_title("roi_painel  (detectar_faixas_paineis)")
    axs[0, 1].imshow(roi.roi_plot); axs[0, 1].axhline(roi.y_zero, color="lime", ls="--"); axs[0, 1].set_title(f"roi_plot + y_zero={roi.y_zero}  (_detectar_area_util)")
    axs[0, 2].imshow(roi.mapa_azul, cmap="magma"); axs[0, 2].set_title("mapa_azul  (_proeminencia_azul)")
    axs[1, 0].imshow(roi.mascara_curva, cmap="gray_r"); axs[1, 0].set_title(f"mascara_curva ({roi.mascara_curva.sum()} px)")
    axs[1, 1].imshow(roi.mascara_textos_removidos, cmap="Reds"); axs[1, 1].set_title(f"mascara_textos_removidos ({roi.mascara_textos_removidos.sum()} px)")
    axs[1, 2].imshow(roi.mapa_curva_limpa, cmap="magma"); axs[1, 2].set_title("mapa_curva_limpa  (_remover_textos_e_ruidos)")
    for a in axs.ravel(): a.axis("off")
    fig.suptitle(f"02 — Campos do RoiGrafico '{roi.nome}' — t = {roi.t_inicio}..{roi.t_fim} s, "
                 f"px_por_100pct={roi.px_por_100pct:.2f}, dx_grade={roi.dx_grade}", fontsize=11)
    salvar(fig, P, f"02_roi_{n}.png")

# ----------------------------------------------------------------------
# 03 — O laço: uma linha por iteração, uma coluna por passo
# ----------------------------------------------------------------------
colunas = [
    ("1. painel_rgb\nrgb[y0_painel : y1_painel+1]", lambda r: (r.roi_painel, None)),
    ("2. roi_plot\npainel_rgb[ry0:ry1+1, x0:x1+1]", lambda r: (r.roi_plot, None)),
    ("3. mapa_azul\n(grade/eixos saem pela COR)", lambda r: (r.mapa_azul, "magma")),
    ("4. textos removidos\n(saem pela FORMA)", lambda r: (r.mascara_textos_removidos, "Reds")),
    ("5. mapa_curva_limpa\n(vai para o RoiGrafico)", lambda r: (r.mapa_curva_limpa, "magma")),
]
fig, axs = plt.subplots(3, len(colunas), figsize=(22, 8.5),
                        gridspec_kw=dict(width_ratios=[1.05, 1, 1, 1, 1]))
for i, ((y0p, y1p), roi, n) in enumerate(zip(paineis, rois, NOMES)):
    for j, (titulo, pega) in enumerate(colunas):
        img, cmap = pega(roi)
        ax = axs[i, j]
        ax.imshow(img, cmap=cmap, aspect="auto")
        ax.set_xticks([]); ax.set_yticks([])
        if i == 0:
            ax.set_title(titulo, fontsize=11)
        for s in ax.spines.values():
            s.set_edgecolor(CORES_SINAIS[n]); s.set_linewidth(2)
        if j == 1:
            ax.axhline(roi.y_zero, color="lime", ls="--", lw=1)
    axs[i, 0].set_ylabel(f"iteração {i + 1}\n{roi.rotulo}\nlinhas {y0p}..{y1p}", fontsize=11,
                         color=CORES_SINAIS[n], rotation=0, ha="right", va="center", labelpad=10)
fig.suptitle("03 — O laço de segmentar(): cada linha é uma volta do for, cada coluna um passo "
             "(Etapa 1 = colunas 1–2, Etapa 2 = colunas 3–5)", fontsize=13)
fig.tight_layout()
salvar(fig, P, "03_laco_por_painel.png")

# ----------------------------------------------------------------------
# 04 — Três sistemas de coordenadas e a calibração de um pixel
# ----------------------------------------------------------------------
roi = rois[0]
y0p, _ = paineis[0]
fy0, fy1, fx0, fx1 = roi.bbox_plot
ry0 = fy0 - y0p                          # topo do plot relativo ao painel
# Um pixel de curva: o ponto mais alto (pico) da máscara.
ys, xs = np.where(roi.mascara_curva)
k = int(np.argmin(ys)); py, px = int(ys[k]), int(xs[k])
largura = roi.roi_plot.shape[1]
t_rel = px / (largura - 1) * roi.duracao_s
t_abs = roi.t_inicio + t_rel
amp = (roi.y_zero - py) / roi.px_por_100pct * 100

fig, axs = plt.subplots(1, 3, figsize=(21, 7), gridspec_kw=dict(width_ratios=[1, 1.4, 1.4]))
# (a) figura inteira
axs[0].imshow(rgb)
axs[0].add_patch(mpatches.Rectangle((0, y0p), rgb.shape[1] - 1, roi.roi_painel.shape[0] - 1,
                                    fill=False, ec="orange", lw=2, ls="--"))
axs[0].add_patch(mpatches.Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0, fill=False, ec="lime", lw=2))
axs[0].plot(fx0 + px, fy0 + py, "r*", ms=16, mec="k")
axs[0].set_title(f"(a) FIGURA  {rgb.shape[0]}×{rgb.shape[1]}\n"
                 f"pixel = (y={fy0 + py}, x={fx0 + px})", fontsize=11)
# (b) painel
axs[1].imshow(roi.roi_painel)
axs[1].add_patch(mpatches.Rectangle((fx0, ry0), fx1 - fx0, fy1 - fy0, fill=False, ec="lime", lw=2))
axs[1].plot(fx0 + px, ry0 + py, "r*", ms=16, mec="k")
axs[1].set_title(f"(b) PAINEL  (origem em y0_painel = {y0p})\n"
                 f"pixel = (y={ry0 + py}, x={fx0 + px})   →   figura: y + {y0p}", fontsize=11)
axs[1].set_xlim(0, roi.roi_painel.shape[1]); axs[1].set_ylim(roi.roi_painel.shape[0], 0)
# (c) plot + calibração
axs[2].imshow(roi.roi_plot)
axs[2].axhline(roi.y_zero, color="lime", ls="--", lw=1.2)
axs[2].text(5, roi.y_zero - 4, f"y_zero = {roi.y_zero}  (0 %)", color="green", fontsize=10)
for pct in (75, -75):
    yy = roi.y_zero - pct / 100 * roi.px_por_100pct
    axs[2].axhline(yy, color="gray", ls=":", lw=1)
    axs[2].text(largura - 5, yy - 3, f"{pct:+d} %", ha="right", fontsize=9, color="dimgray")
axs[2].plot(px, py, "r*", ms=16, mec="k")
axs[2].annotate("", xy=(px, roi.y_zero), xytext=(px, py),
                arrowprops=dict(arrowstyle="<->", color="red", lw=1.5))
axs[2].set_title(f"(c) PLOT  (origem em (ry0={ry0}, x0={fx0}) do painel)\n"
                 f"pixel = (y={py}, x={px})", fontsize=11)
axs[2].set_xlabel(
    f"t = t_inicio + x/(largura-1)·duracao_s = {roi.t_inicio} + {px}/{largura - 1}·{roi.duracao_s}"
    f" = {t_abs:.4f} s\n"
    f"amplitude = (y_zero − y)/px_por_100pct = ({roi.y_zero} − {py})/{roi.px_por_100pct:.1f}"
    f" = {amp:+.1f} %", fontsize=11)
for a in axs:
    a.set_xticks([]); a.set_yticks([])
fig.suptitle("04 — Mesmo pixel nos 3 sistemas de coordenadas; bbox_plot = (ry0 + y0_painel, ry1 + y0_painel, x0, x1)",
             fontsize=13)
fig.tight_layout()
salvar(fig, P, "04_coordenadas_e_calibracao.png")
print(f"pixel exemplo: plot=({py},{px}) painel=({ry0 + py},{fx0 + px}) figura=({fy0 + py},{fx0 + px}) "
      f"t={t_abs:.4f}s amp={amp:+.1f}%")
