"""Imagens de AnalisadorAudio._espectro_fft."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


fs = 5000; t = np.arange(2500) / fs
x = 0.6 * np.sin(2 * np.pi * 120 * t) + 0.3 * np.sin(2 * np.pi * 300.3 * t) + 0.2
janela = np.hanning(len(x))
fig, axs = plt.subplots(3, 1, figsize=(13, 10))
axs[0].plot(t, x, lw=.7, label="sinal: 0.6·sen(120 Hz) + 0.3·sen(300.3 Hz) + 0.2 (DC)")
axs[0].plot(t, janela, "k--", lw=.8, label="janela de Hann"); axs[0].plot(t, x * janela, lw=.7, label="sinal × janela")
axs[0].legend(fontsize=8); axs[0].set_title("01a — janelamento: as pontas vão suavemente a zero"); axs[0].set_xlabel("t (s)")
f, m = A._espectro_fft(x, fs)
bruto = np.abs(np.fft.rfft(x))
axs[1].plot(f, bruto, color="gray"); axs[1].set_xlim(0, 500); axs[1].set_title("01b — |rfft(x)| sem janela nem normalização (escala depende de N)")
axs[2].plot(f, m); axs[2].set_xlim(0, 500)
for fr, a in [(0, .2), (120, .6), (300.3, .3)]: axs[2].axhline(a, ls=":", color="gray")
axs[2].set_title(f"01c — _espectro_fft: picos ≈ amplitudes reais  (DC={m[0]:.3f}, 120 Hz={m[np.argmin(abs(f - 120))]:.3f}, ~300 Hz={m[np.argmin(abs(f - 300))]:.3f})")
axs[2].set_xlabel("Hz")
salvar(fig, P, "01_construcao.png")

fig, axs = plt.subplots(1, 2, figsize=(14, 4.5))
for N in [500, 2500, 10000]:
    tt = np.arange(N) / fs; ff, mm = A._espectro_fft(0.5 * np.sin(2 * np.pi * 100 * tt), fs)
    axs[0].plot(ff, mm, label=f"N={N} (Δf={fs / N:.1f} Hz)")
axs[0].set_xlim(50, 150); axs[0].legend(); axs[0].set_title("02a — senoide A=0.5: pico ≈ 0.5 para qualquer N"); axs[0].grid(alpha=.3)
tt = np.arange(2500) / fs; xs = np.sin(2 * np.pi * 100.3 * tt)
axs[1].semilogy(*A._espectro_fft(xs, fs), label="com Hann")
axs[1].semilogy(np.fft.rfftfreq(2500, 1 / fs), np.abs(np.fft.rfft(xs)) * 2 / 2500, label="sem janela (retangular)", alpha=.7)
axs[1].set_xlim(0, 400); axs[1].legend(); axs[1].set_title("02b — vazamento espectral: Hann concentra a energia perto do pico")
salvar(fig, P, "02_normalizacao_e_vazamento.png")

fig, ax = plt.subplots(figsize=(13, 4.5))
for r in RES:
    ax.plot(*A._espectro_fft(r.sinal_5khz_fisico, r.fs), color=CORES_SINAIS[r.roi.nome], label=r.roi.rotulo)
ax.set_xlim(0, 600); ax.legend(); ax.grid(alpha=.3); ax.set_xlabel("Hz"); ax.set_title("03 — Espectro dos 3 sinais reconstruídos (ciclo completo, N=2500, Δf=2 Hz)")
salvar(fig, P, "03_sinais_reais.png")
