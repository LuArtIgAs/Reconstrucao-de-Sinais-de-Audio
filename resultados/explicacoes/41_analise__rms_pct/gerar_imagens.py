"""Imagens de AnalisadorAudio._rms_pct."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True)
for a, r in zip(axs, RES):
    x = r.sinal_5khz_fisico * 100; rms = A._rms_pct(r.sinal_5khz_fisico)
    a.plot(r.t_audio, x, color=CORES_SINAIS[r.roi.nome], lw=.7); a.fill_between(r.t_audio, x**2 / 100, alpha=.2, color="k", label="x² / 100")
    a.axhline(rms, color="k", ls="--", label=f"RMS = {rms:.2f}%"); a.axhline(-rms, color="k", ls="--")
    a.set_title(r.roi.rotulo, fontsize=10); a.legend(fontsize=8, loc="upper right")
axs[-1].set_xlabel("t (s)")
fig.suptitle("01 — RMS = sqrt(média(x²)) × 100")
salvar(fig, P, "01_rms_dos_sinais.png")

fig, ax = plt.subplots(figsize=(10, 3.6)); t = np.linspace(0, 1, 1000, endpoint=False)
for nome, x in [("senoide A=0.5", .5 * np.sin(2 * np.pi * 5 * t)), ("quadrada A=0.5", .5 * np.sign(np.sin(2 * np.pi * 5 * t))), ("pulso curto A=0.5", .5 * (t < .05))]:
    ax.plot(t, x, label=f"{nome}: RMS={A._rms_pct(x):.1f}%")
ax.legend(); ax.grid(alpha=.3); ax.set_title("02 — Mesma amplitude de pico, RMS diferente (RMS mede energia média, não o pico)")
salvar(fig, P, "02_rms_vs_pico.png")
