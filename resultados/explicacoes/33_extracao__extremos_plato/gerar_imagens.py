"""Imagens de ExtratorSinalAudio._extremos_plato."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()


def desenhar(ax, v, titulo):
    mn, mx = E._extremos_plato(np.array(v, float))
    x = np.arange(len(v)); ax.plot(x, v, "k-o", ms=5)
    ax.plot(x[mn], np.array(v)[mn], "bv", ms=12, label="mínimo")
    ax.plot(x[mx], np.array(v)[mx], "r^", ms=12, label="máximo")
    ax.set_title(titulo, fontsize=10); ax.grid(alpha=.3); ax.set_xticks(x)

fig, axs = plt.subplots(2, 2, figsize=(14, 8))
desenhar(axs[0, 0], [5, 3, 1, 3, 5], "01a — mínimo simples")
desenhar(axs[0, 1], [5, 3, 3, 3, 5], "01b — platô [3,3,3]: TODO o platô vira mínimo\n(teste ingênuo v[i−1] > v[i] < v[i+1] não acharia nada)")
desenhar(axs[1, 0], [1, 3, 3, 3, 5], "01c — degrau (sobe-platô-sobe): não é extremo")
desenhar(axs[1, 1], [2, 2, 4, 1, 1, 1, 3, 3, 3, 0, 5], "01d — série mista; as pontas nunca são marcadas")
axs[0, 0].legend()
salvar(fig, P, "01_exemplos.png")

res = processar()[0]
y = res.y_extraido[160:200]
mn, mx = E._extremos_plato(np.round(y))
fig, ax = plt.subplots(figsize=(12, 4.5))
x = np.arange(160, 200)
ax.plot(x, np.round(y), "k-o", ms=3); ax.plot(x[mn], np.round(y)[mn], "bv", ms=10, label="mínimo de y = PICO do sinal")
ax.plot(x[mx], np.round(y)[mx], "r^", ms=10, label="máximo de y = VALE do sinal")
ax.invert_yaxis(); ax.legend(); ax.grid(alpha=.3); ax.set_xlabel("x"); ax.set_ylabel("y (px, cresce para baixo)")
ax.set_title("02 — No S1 do painel (a): y de imagem cresce para baixo, então pico ↔ mínimo de y")
salvar(fig, P, "02_uso_no_sinal.png")
