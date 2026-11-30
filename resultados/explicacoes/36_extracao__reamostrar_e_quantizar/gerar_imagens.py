"""Imagens de ExtratorSinalAudio.reamostrar_e_quantizar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()

from scipy.interpolate import CubicSpline, PchipInterpolator  # noqa: E402

res = processar()[0]; roi = res.roi; y = res.y_extraido
bruto = (roi.y_zero - y) / roi.px_por_100pct
fis, t_audio, s5k, pcm = E.reamostrar_e_quantizar(roi, y)
W = len(y); t_px = np.linspace(0, roi.duracao_s, W)

fig, axs = plt.subplots(3, 1, figsize=(13, 9), sharex=True)
axs[0].plot(y, "k"); axs[0].invert_yaxis(); axs[0].axhline(roi.y_zero, color="lime", ls="--", label=f"y_zero={roi.y_zero}")
axs[0].set_title("01a — entrada: y_extraido (px, cresce para baixo)"); axs[0].legend()
axs[1].plot(bruto * 100, "b"); axs[1].set_title(f"01b — (y_zero − y) / px_por_100pct ({roi.px_por_100pct}) × 100 → %   média = {bruto.mean() * 100:.3f}%")
axs[2].plot(fis * 100, "b"); axs[2].set_title("01c — − média (remove DC) → sinal_fisico"); axs[2].set_xlabel("coluna x")
for a in axs[1:]: a.axhline(0, color="gray", lw=.6); a.grid(alpha=.3)
salvar(fig, P, "01_pixels_para_amplitude.png")

fig, ax = plt.subplots(figsize=(13, 4.5))
ax.plot(t_px * 1000, fis * 100, "ko", ms=4, label=f"amostras por pixel ({W}, Δt={roi.duracao_s / (W - 1) * 1000:.3f} ms)")
ax.plot(t_audio * 1000, s5k * 100, "r.-", ms=3, lw=.6, label=f"PCHIP a 5 kHz ({len(t_audio)}, Δt=0.2 ms)")
ax.set_xlim(125, 140); z = (t_audio * 1000 > 125) & (t_audio * 1000 < 140); ax.set_ylim(s5k[z].min() * 110, s5k[z].max() * 110); ax.legend(); ax.grid(alpha=.3); ax.set_xlabel("t (ms)"); ax.set_ylabel("%")
ax.set_title("02 — Reamostragem (zoom 125–140 ms, pico do S1): ~1.34 px por ms → 5 amostras por ms")
salvar(fig, P, "02_reamostragem.png")

tt = np.linspace(0, 1, 9); vv = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1.0])
tf = np.linspace(0, 1, 400)
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(tt, vv, "ko", label="pontos"); ax.plot(tf, CubicSpline(tt, vv)(tf), label="spline cúbico (overshoot)")
ax.plot(tf, PchipInterpolator(tt, vv)(tf), label="PCHIP (sem overshoot)"); ax.legend(); ax.grid(alpha=.3)
ax.set_title("03 — Por que PCHIP: num degrau o spline ultrapassa os dados, o PCHIP não")
salvar(fig, P, "03_pchip_vs_spline.png")

fig, axs = plt.subplots(2, 1, figsize=(13, 7))
axs[0].plot(t_audio, s5k * 100); axs[0].set_title(f"04a — sinal_reamostrado_fisico (%), pico |x| = {np.abs(s5k).max() * 100:.2f}%"); axs[0].grid(alpha=.3)
axs[1].plot(t_audio, pcm, color="tab:red"); axs[1].axhline(.95 * 32767, ls="--", color="k", lw=.7); axs[1].axhline(-.95 * 32767, ls="--", color="k", lw=.7)
axs[1].set_title(f"04b — pcm_int16: pico normalizado para 0.95 × 32767 = {int(.95 * 32767)}  (min={pcm.min()}, max={pcm.max()})"); axs[1].grid(alpha=.3)
axs[1].set_xlabel("t (s)")
salvar(fig, P, "04_normalizacao_e_quantizacao.png")

fig, ax = plt.subplots(figsize=(10, 4))
z = slice(400, 420)
ax.step(t_audio[z] * 1000, pcm[z], where="mid", label="int16"); ax.plot(t_audio[z] * 1000, .95 * s5k[z] / np.abs(s5k).max() * 32767, "o", label="valor contínuo × 32767")
ax.legend(); ax.grid(alpha=.3); ax.set_xlabel("t (ms)"); ax.set_title("05 — Quantização: round para o inteiro mais próximo (erro ≤ 0.5)")
salvar(fig, P, "05_quantizacao_zoom.png")
