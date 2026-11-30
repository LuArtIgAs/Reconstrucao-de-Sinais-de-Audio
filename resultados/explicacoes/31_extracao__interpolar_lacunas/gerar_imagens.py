"""Imagens de ExtratorSinalAudio._interpolar_lacunas."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()


serie = np.array([np.nan, 5, 6, 8, np.nan, np.nan, np.nan, 4, 3, np.nan, 2, np.nan, np.nan])
out = E._interpolar_lacunas(serie)
fig, ax = plt.subplots(figsize=(11, 4))
x = np.arange(len(serie))
ax.plot(x, out, "--", color="orange", label="saída (np.interp)")
ax.plot(x, serie, "o", color="k", ms=9, label="valores válidos")
nan = np.isnan(serie); ax.plot(x[nan], out[nan], "s", color="orange", ms=9, label="NaN preenchidos")
for i in x: ax.text(i, out[i] + .3, f"{out[i]:.2f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.legend(); ax.grid(alpha=.3)
ax.set_title("01 — Lacunas internas: reta entre vizinhos. Pontas: repete o valor válido mais próximo")
salvar(fig, P, "01_exemplo.png")

roi = segmentar()[0]
m = roi.mascara_curva.copy(); m[:, 300:330] = False
yc = np.full(m.shape[1], np.nan)
for xx in range(m.shape[1]):
    l = np.where(m[:, xx])[0]
    if len(l): yc[xx] = l.mean()
fig, axs = plt.subplots(2, 1, figsize=(13, 6.5), sharex=True)
axs[0].imshow(m, cmap="gray_r", aspect="auto"); axs[0].axvspan(300, 330, color="red", alpha=.2)
axs[0].set_title("02a — máscara do painel (a) com oclusão SIMULADA nas colunas 300–329 (não existe na figura real)")
axs[1].plot(yc, "k", lw=1, label="antes (NaN = buraco)")
axs[1].plot(np.arange(290, 340), E._interpolar_lacunas(yc)[290:340], "r", lw=2, label="depois")
axs[1].invert_yaxis(); axs[1].legend(); axs[1].set_ylabel("y (px)")
axs[1].set_title("02b — a série y(x) com a lacuna preenchida por uma reta")
salvar(fig, P, "02_oclusao_simulada.png")
