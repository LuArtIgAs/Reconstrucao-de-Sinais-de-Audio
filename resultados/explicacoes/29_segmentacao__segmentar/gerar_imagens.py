"""Imagens de SegmentadorGraficos.segmentar (orquestra Etapas 1 e 2)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


rgb = figura(); rois = segmentar()
fig, ax = plt.subplots(figsize=(8, 9.5)); ax.imshow(rgb)
for roi, n in zip(rois, NOMES):
    y0, y1, x0, x1 = roi.bbox_plot
    ax.add_patch(mpatches.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=CORES_SINAIS[n], lw=2.5))
    ax.text(x0 + 4, y0 + 14, f"{roi.rotulo}  bbox_plot={roi.bbox_plot}", color="white", fontsize=8,
            bbox=dict(facecolor=CORES_SINAIS[n], alpha=.85))
ax.set_title("01 — As 3 áreas úteis (bbox_plot) em coordenadas da figura")
salvar(fig, P, "01_bboxes_na_figura.png")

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
