"""Imagens de ExtratorSinalAudio._estimar_meia_espessura."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()

from scipy.ndimage import distance_transform_edt  # noqa: E402

for roi in segmentar():
    m = roi.mascara_curva
    d = distance_transform_edt(m)
    rmax = d.max(axis=0); r = rmax[rmax > 0]; p25 = np.percentile(r, 25)
    me = E._estimar_meia_espessura(m)
    fig = plt.figure(figsize=(14, 8))
    gs = fig.add_gridspec(2, 2)
    a0 = fig.add_subplot(gs[0, :]); x0 = 130 if roi.nome != "vsd" else 300
    im = a0.imshow(d[:, x0:x0 + 120], cmap="viridis", interpolation="nearest"); fig.colorbar(im, ax=a0, fraction=.02, label="distância até a borda (px)")
    a0.set_title(f"01a — distance_transform_edt(mascara_curva), zoom x={x0}..{x0 + 120}: o 'miolo' do traço tem o maior valor")
    a1 = fig.add_subplot(gs[1, 0]); a1.plot(rmax, lw=.7); a1.axhline(p25, color="r", ls="--", label=f"percentil 25 = {p25:.2f}")
    a1.set_title("01b — raio máximo por coluna (picos = cruzamentos/trechos íngremes)"); a1.legend(); a1.set_xlabel("x")
    a2 = fig.add_subplot(gs[1, 1]); a2.hist(r, bins=30, color="gray"); a2.axvline(p25, color="r", ls="--")
    a2.set_title(f"01c — histograma; resultado = max(p25 − 1, 1) = {me:.2f} px")
    fig.suptitle(roi.rotulo)
    salvar(fig, P, f"01_transformada_de_distancia_{roi.nome}.png")

fig, axs = plt.subplots(1, 4, figsize=(19, 4))
for a, esp in zip(axs, [3, 5, 7, 9]):
    demo = np.zeros((24, 40), bool)
    for xx in range(40):
        yc = int(round(12 + 2 * np.sin(xx / 7))); demo[max(0, yc - esp // 2):yc + esp // 2 + 1, xx] = True
    a.imshow(distance_transform_edt(demo), cmap="viridis"); a.set_title(f"traço de {esp} px → meia esp. = {E._estimar_meia_espessura(demo):.2f}\n(ideal (esp−1)/2 = {(esp - 1) / 2:.0f})")
fig.suptitle("02 — Traços sintéticos de espessura conhecida")
salvar(fig, P, "02_tracos_sinteticos.png")
