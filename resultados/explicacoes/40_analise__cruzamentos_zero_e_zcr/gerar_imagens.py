"""Imagens de AnalisadorAudio._contar_cruzamentos_zero e _zcr_hz."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


fig, axs = plt.subplots(1, 3, figsize=(16, 4))
for a, v in zip(axs, [[1, -1, 2, -2, 3], [-1, 0, -1, -2], [-1, 0, 0, 2, 0, -3]]):
    v = np.array(v, float); x = np.arange(len(v))
    a.plot(x, v, "k-o"); a.axhline(0, color="gray")
    a.plot(x[v == 0], v[v == 0], "s", color="orange", ms=10, label="zeros (ignorados)")
    a.set_title(f"{list(v.astype(int))} → {A._contar_cruzamentos_zero(v)} cruzamento(s)"); a.grid(alpha=.3); a.legend(fontsize=8)
fig.suptitle("01 — Só conta troca real de sinal; encostar no zero não conta")
salvar(fig, P, "01_exemplos.png")

fs = 5000; t = np.arange(2500) / fs
fig, ax = plt.subplots(figsize=(13, 4))
x = np.sin(2 * np.pi * 50 * t); ax.plot(t, x)
cz = np.where(np.diff(np.signbit(x)))[0]; ax.plot(t[cz], x[cz], "ro", ms=4)
ax.set_xlim(0, .1); ax.grid(alpha=.3)
ax.set_title(f"02 — senoide de 50 Hz em 0.5 s: {A._contar_cruzamentos_zero(x)} cruzamentos → ZCR = n / (2·0.5) = {A._zcr_hz(x, .5):.1f} Hz  (zoom 0–0.1 s)")
salvar(fig, P, "02_zcr_senoide.png")

fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True)
for a, r in zip(axs, RES):
    x = r.sinal_5khz_fisico; cz = np.where(np.diff(np.signbit(x)))[0]
    a.plot(r.t_audio, x * 100, color=CORES_SINAIS[r.roi.nome], lw=.7); a.plot(r.t_audio[cz], np.zeros(len(cz)), "k|", ms=8)
    a.set_title(f"{r.roi.rotulo}: {A._contar_cruzamentos_zero(x)} cruzamentos → ZCR = {A._zcr_hz(x, r.roi.duracao_s):.1f} Hz", fontsize=10)
axs[-1].set_xlabel("t (s)")
salvar(fig, P, "03_sinais_reais.png")
