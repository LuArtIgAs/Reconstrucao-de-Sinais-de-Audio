"""Imagens de SegmentadorGraficos._agrupar_indices."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


def desenhar(ax, idx, folga, titulo):
    grupos = S._agrupar_indices(np.array(idx), folga)
    cores = plt.cm.tab10.colors
    for g_i, g in enumerate(grupos):
        for v in g:
            ax.add_patch(mpatches.Rectangle((v - .45, 0), .9, 1, color=cores[g_i % 10]))
            ax.text(v, .5, str(v), ha="center", va="center", fontsize=9, color="white", weight="bold")
    for a, b in zip(idx[:-1], idx[1:]):
        d = b - a
        ax.annotate(f"{d}", ((a + b) / 2, 1.15), ha="center", fontsize=8, color="red" if d > folga else "gray")
    ax.set_xlim(min(idx) - 1, max(idx) + 1); ax.set_ylim(-.2, 1.5); ax.set_yticks([])
    n = len(grupos)
    ax.set_title(f"{titulo}  (folga={folga}) → {n} grupo{'s' if n != 1 else ''}: " + str([list(map(int, g)) for g in grupos]), fontsize=10)

fig, axs = plt.subplots(4, 1, figsize=(14, 9), gridspec_kw={"hspace": 0.9})
desenhar(axs[0], [3, 4, 5, 9, 10], 2, "01a — exemplo da docstring")
desenhar(axs[1], [3, 4, 5, 9, 10], 4, "01b — mesma lista, folga maior")
desenhar(axs[2], [1, 2, 4, 5, 6, 12, 13, 17, 18, 19, 20], 2, "01c — linha de grade 'quebrada'")
desenhar(axs[3], [0, 2, 4, 6, 8, 10], 2, "01d — encadeamento: compara com o vizinho, não com o início")
fig.suptitle("01 — Números acima = distância ao anterior (vermelho = maior que a folga → corta)")
salvar(fig, P, "01_exemplos.png")

roi = segmentar()[0]
painel = roi.roi_painel
cinza = ManipuladorImagem.para_cinza(painel)
ac = (painel.max(2).astype(int) - painel.min(2).astype(int)) < 20
ry0, ry1, x0, x1 = 2, 226, 32, 699
frac = np.mean(ac[ry0:ry1 + 1] & (cinza[ry0:ry1 + 1] < 240), axis=0)
cols = np.where(frac > 0.45)[0]
grupos = S._agrupar_indices(cols, 2)
fig, axs = plt.subplots(2, 1, figsize=(14, 6), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
axs[0].imshow(painel, aspect="auto"); axs[0].set_title("02 — Uso real: colunas de grade no painel (a), cada uma com 1–3 px")
for k, g in enumerate(grupos):
    axs[0].axvspan(g[0] - .5, g[-1] + .5, color=plt.cm.tab10(k % 10), alpha=.5)
    axs[1].bar(g, frac[g], color=plt.cm.tab10(k % 10))
axs[1].axhline(.45, ls="--", color="orange"); axs[1].set_ylabel("frac. grade")
axs[1].set_title(f"{len(cols)} colunas acima de 45% → {len(grupos)} grupos (folga=2)")
salvar(fig, P, "02_uso_real_grade.png")
