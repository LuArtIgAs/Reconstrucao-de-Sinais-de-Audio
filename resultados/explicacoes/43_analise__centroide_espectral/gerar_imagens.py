"""Imagens de AnalisadorAudio._centroide_espectral."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

from src.analise_espectral import EPS_ENERGIA  # noqa: E402

fig, axs = plt.subplots(3, 1, figsize=(13, 9), sharex=True)
for a, r in zip(axs, RES):
    f, m = A._espectro_fft(A._recortar_sistole(r), r.fs); e = m**2; et = e.sum() + EPS_ENERGIA
    c = A._centroide_espectral(f, e, et)
    a.fill_between(f, e / e.max(), color=CORES_SINAIS[r.roi.nome], alpha=.5, label="energia (normalizada)")
    a.axvline(c, color="k", lw=2, label=f"centroide = {c:.1f} Hz"); a.set_xlim(0, 600); a.legend(fontsize=8)
    a.set_title(f"{r.roi.rotulo} — sístole", fontsize=10)
axs[-1].set_xlabel("Hz"); fig.suptitle("01 — Centroide = Σ f·E(f) / Σ E(f): o 'centro de massa' do espectro de energia")
salvar(fig, P, "01_centroide_nos_sinais.png")

f = np.linspace(0, 600, 601)
fig, ax = plt.subplots(figsize=(10, 3.8))
for nome, e in [("tom em 130 Hz", np.exp(-(f - 130)**2 / 50)), ("dois tons 100+400", np.exp(-(f - 100)**2 / 50) + np.exp(-(f - 400)**2 / 50)), ("banda larga 170–500", ((f > 170) & (f < 500)).astype(float))]:
    c = A._centroide_espectral(f, e, e.sum()); l, = ax.plot(f, e, label=f"{nome}: centroide {c:.0f} Hz"); ax.axvline(c, color=l.get_color(), ls="--")
ax.legend(); ax.set_xlabel("Hz"); ax.set_title("02 — O centroide pode cair onde não há energia (caso de dois tons)")
salvar(fig, P, "02_exemplos.png")
