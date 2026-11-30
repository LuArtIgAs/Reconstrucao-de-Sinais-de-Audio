"""Imagens de SegmentadorGraficos._centros_dos_grupos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
S = SegmentadorGraficos()


roi = segmentar()[0]
painel = roi.roi_painel
cinza = ManipuladorImagem.para_cinza(painel)
ac = (painel.max(2).astype(int) - painel.min(2).astype(int)) < 20
ry0, ry1 = 2, 226
frac = np.mean(ac[ry0:ry1 + 1] & (cinza[ry0:ry1 + 1] < 240), axis=0)
grupos = S._agrupar_indices(np.where(frac > 0.45)[0], 2)
W = painel.shape[1]; mn, mx = 15, W - 3
centros = S._centros_dos_grupos(grupos, mn, mx)
fig, ax = plt.subplots(figsize=(15, 4.5))
ax.imshow(painel, aspect="auto")
ax.axvspan(0, mn, color="red", alpha=.2, label=f"fora: x ≤ {mn} (MARGEM_ESQ_GRADE_V)")
ax.axvspan(mx, W, color="red", alpha=.2, label=f"fora: x ≥ W−3 = {mx}")
for g in grupos:
    m = float(np.mean(g)); ok = mn < m < mx
    ax.axvline(m, color="lime" if ok else "red", lw=1.5, ls="-" if ok else ":")
ax.legend(loc="lower right", fontsize=8)
ax.set_title(f"01 — {len(grupos)} grupos → {len(centros)} centros mantidos (verde); vermelho = descartado\n"
             f"centros: {[round(c, 1) for c in centros]}", fontsize=9)
salvar(fig, P, "01_centros_e_filtro.png")

fig, ax = plt.subplots(figsize=(9, 2.5))
g = np.array([131, 132, 133])
ax.bar(g, [1, 1, 1], color="tab:blue"); ax.axvline(g.mean(), color="lime", lw=3)
ax.set_xticks(g); ax.set_yticks([]); ax.set_title(f"02 — grupo [131, 132, 133] → centro = média = {g.mean():.1f} (linha de grade de 3 px vira 1 posição)")
salvar(fig, P, "02_centro_de_um_grupo.png")
