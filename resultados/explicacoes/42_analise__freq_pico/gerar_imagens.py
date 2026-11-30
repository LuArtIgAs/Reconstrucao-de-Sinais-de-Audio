"""Imagens de AnalisadorAudio._freq_pico."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

from src.analise_espectral import FREQ_MIN_PICO_CICLO_HZ, FREQ_MIN_PICO_SISTOLE_HZ  # noqa: E402

fig, axs = plt.subplots(3, 2, figsize=(15, 10))
for k, r in enumerate(RES):
    for j, (sinal, fmin, nome) in enumerate([(r.sinal_5khz_fisico, FREQ_MIN_PICO_CICLO_HZ, "ciclo"), (A._recortar_sistole(r), FREQ_MIN_PICO_SISTOLE_HZ, "sístole")]):
        f, m = A._espectro_fft(sinal, r.fs); fp = A._freq_pico(f, m, fmin)
        a = axs[k, j]; a.plot(f, m, color=CORES_SINAIS[r.roi.nome]); a.axvspan(0, fmin, color="gray", alpha=.25, label=f"ignorado (< {fmin:.0f} Hz)")
        a.axvline(fp, color="k", ls="--", label=f"pico = {fp:.1f} Hz"); a.set_xlim(0, 500); a.legend(fontsize=8)
        a.set_title(f"{r.roi.rotulo} — {nome}", fontsize=10)
fig.suptitle("01 — argmax da magnitude a partir de f_min")
salvar(fig, P, "01_pico_nos_sinais.png")
