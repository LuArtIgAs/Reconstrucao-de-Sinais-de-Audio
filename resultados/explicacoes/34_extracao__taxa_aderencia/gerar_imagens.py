"""Imagens de ExtratorSinalAudio._taxa_aderencia."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()


for res in processar():
    roi = res.roi; m = roi.mascara_curva
    cols = np.where(m.any(axis=0))[0]
    lin = np.clip(np.round(res.y_extraido[cols]).astype(int), 0, m.shape[0] - 1)
    hit = m[lin, cols]
    fig, ax = plt.subplots(figsize=(14, 4.6))
    ax.imshow(m, cmap="Greys", alpha=.6, aspect="auto")
    ax.scatter(cols[hit], lin[hit], s=2, c="lime", label=f"acerto ({hit.sum()})")
    ax.scatter(cols[~hit], lin[~hit], s=12, c="red", label=f"erro ({(~hit).sum()})")
    ax.legend(loc="lower right")
    ax.set_title(f"{roi.rotulo} — round(y_refinado[x]) cai num pixel da máscara? taxa = {hit.sum()}/{len(cols)} = {res.taxa_aderencia_mascara:.1%}")
    salvar(fig, P, f"01_aderencia_{roi.nome}.png")

roi = segmentar()[0]; m = roi.mascara_curva
yr = processar()[0].y_extraido.copy()
taxas = []; desl = np.arange(-6, 7)
for d in desl: taxas.append(E._taxa_aderencia(m, yr + d))
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(desl, np.array(taxas) * 100); ax.set_xlabel("deslocamento artificial de y (px)"); ax.set_ylabel("aderência (%)")
ax.set_title("02 — Sensibilidade: deslocar a curva extraída derruba a métrica (painel (a))"); ax.grid(alpha=.3)
salvar(fig, P, "02_sensibilidade.png")
