"""Imagens de AnalisadorAudio._fracao_banda."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

from src.analise_espectral import BANDA_BAIXA, BANDA_STILL, BANDA_VSD, EPS_ENERGIA  # noqa: E402

bandas = [("10–80", BANDA_BAIXA, "#94a3b8"), ("90–170 (Still)", BANDA_STILL, "#0f766e"), ("170–500 (VSD)", BANDA_VSD, "#b91c1c")]
fig, axs = plt.subplots(3, 2, figsize=(16, 10), gridspec_kw={"width_ratios": [2.2, 1]})
for k, r in enumerate(RES):
    f, m = A._espectro_fft(A._recortar_sistole(r), r.fs); e = m**2; et = e.sum() + EPS_ENERGIA
    a = axs[k, 0]; a.plot(f, e, "k", lw=.8)
    pcts = []
    for nome, b, cor in bandas:
        msk = (f >= b[0]) & (f < b[1]); a.fill_between(f, e, where=msk, color=cor, alpha=.6)
        pcts.append(A._fracao_banda(f, e, b, et))
    a.set_xlim(0, 600); a.set_title(f"{r.roi.rotulo} — energia da sístole por banda", fontsize=10)
    axs[k, 1].bar([b[0] for b in bandas], pcts, color=[b[2] for b in bandas])
    for i, p in enumerate(pcts): axs[k, 1].text(i, p + 1, f"{p:.1f}%", ha="center")
    axs[k, 1].set_ylim(0, 100); axs[k, 1].tick_params(axis="x", labelsize=8)
fig.suptitle("01 — % da energia em [f_min, f_max): soma das áreas coloridas / área total")
salvar(fig, P, "01_bandas_nos_sinais.png")
