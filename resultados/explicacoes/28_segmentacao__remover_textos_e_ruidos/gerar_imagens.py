"""Imagens de SegmentadorGraficos._remover_textos_e_ruidos (painel (a))."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()

from scipy.ndimage import binary_dilation, label  # noqa: E402
from src.segmentacao import ESTRUTURA_PONTE, VIZINHANCA_8, FRAC_LARGURA_MIN_SECUNDARIA  # noqa: E402

for roi in segmentar():
    mapa = roi.mapa_azul
    bruta = mapa > S.limiar_azul
    ligada = binary_dilation(bruta, structure=ESTRUTURA_PONTE)
    rot, n = label(ligada, structure=VIZINHANCA_8)
    curva, textos, limpa = S._remover_textos_e_ruidos(mapa)
    Wt = mapa.shape[1]
    sufixo = roi.nome

    fig, axs = plt.subplots(3, 2, figsize=(17, 9.5))
    axs[0, 0].imshow(mapa, cmap="magma"); axs[0, 0].set_title("01a — entrada: mapa_azul (P_B)")
    axs[0, 1].imshow(bruta, cmap="gray_r"); axs[0, 1].set_title(f"01b — mascara_bruta = P_B > {S.limiar_azul:.0f}")
    axs[1, 0].imshow(ligada, cmap="gray_r"); axs[1, 0].set_title("01c — dilatação com ponte 3x15 (religa trechos)")
    cm = plt.cm.tab20(np.linspace(0, 1, 20)); rgbrot = np.ones(rot.shape + (3,))
    for k in range(1, n + 1): rgbrot[rot == k] = cm[k % 20][:3]
    axs[1, 1].imshow(rgbrot); axs[1, 1].set_title(f"01d — label(): {n} componentes conexos (cores)")
    diag = np.ones(mapa.shape + (3,)); diag[curva] = (.1, .25, .8); diag[textos] = (.86, .15, .15)
    axs[2, 0].imshow(diag); axs[2, 0].set_title(f"01e — azul = curva ({curva.sum()} px), vermelho = removido ({textos.sum()} px)")
    axs[2, 1].imshow(limpa, cmap="magma"); axs[2, 1].set_title("01f — saída: mapa_curva_limpa")
    for a in axs.ravel(): a.axis("off")
    fig.suptitle(f"Painel {roi.rotulo}")
    salvar(fig, P, f"01_passo_a_passo_{sufixo}.png")

    areas = np.bincount((rot * bruta).ravel())[1:]
    amax = areas.max()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for k in range(1, n + 1):
        px = bruta & (rot == k)
        if not px.any(): continue
        ys, xs = np.where(px); larg = xs.max() - xs.min() + 1; area = len(ys)
        eh_largo = larg >= S.largura_min_curva_frac * Wt
        eh_grande = area >= S.area_min_curva_frac * amax and larg >= FRAC_LARGURA_MIN_SECUNDARIA * Wt
        ok = eh_largo or eh_grande
        ax.scatter(larg / Wt, area / amax, s=80, c="tab:blue" if ok else "tab:red", edgecolors="k")
        ax.annotate(str(k), (larg / Wt, area / amax), fontsize=7, xytext=(4, 4), textcoords="offset points")
    ax.axvline(S.largura_min_curva_frac, ls="--", color="green", label=f"largura ≥ {S.largura_min_curva_frac:.0%} → curva (a)")
    ax.axvline(FRAC_LARGURA_MIN_SECUNDARIA, ls=":", color="gray", label=f"largura ≥ {FRAC_LARGURA_MIN_SECUNDARIA:.0%} ...")
    ax.axhline(S.area_min_curva_frac, ls=":", color="purple", label=f"... E área ≥ {S.area_min_curva_frac:.0%} da maior → curva (b)")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(.003, 1.3); ax.set_ylim(1e-4, 2)
    ax.set_xlabel("largura / largura do plot"); ax.set_ylabel("área / maior área"); ax.legend(fontsize=8); ax.grid(alpha=.3)
    ax.set_title(f"02 — Critério de decisão por componente — {roi.rotulo}  (azul = curva, vermelho = texto)")
    salvar(fig, P, f"02_criterio_{sufixo}.png")

fig, axs = plt.subplots(1, 3, figsize=(15, 3.2))
demo = np.zeros((9, 40), bool); demo[4, 3:15] = True; demo[4, 22:37] = True
axs[0].imshow(demo, cmap="gray_r"); axs[0].set_title("03a — curva cortada por oclusão de 7 px")
dd = binary_dilation(demo, structure=ESTRUTURA_PONTE)
axs[1].imshow(dd, cmap="gray_r"); axs[1].set_title("03b — após ponte 3x15: um só componente")
anotar_matriz(axs[2], ESTRUTURA_PONTE.astype(float), fmt="{:.0f}", cmap="Greens", vlim=(0, 1.5), fonte=7); axs[2].set_title("03c — ESTRUTURA_PONTE (3x15)")
salvar(fig, P, "03_ponte_horizontal.png")
