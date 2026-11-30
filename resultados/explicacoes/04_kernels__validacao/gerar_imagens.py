"""Imagens de Kernels._eh_inteiro e Kernels._validar_impar_positivo."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)


valores = [3, 5, np.int64(7), 1, 4, 0, -3, 3.0, True, "3"]
fig, ax = plt.subplots(figsize=(11, 5)); ax.axis("off")
ax.set_title("01 — Tabela-verdade: _eh_inteiro e _validar_impar_positivo")
cab = ["valor", "tipo", "_eh_inteiro", "_validar_impar_positivo"]
linhas = []
for v in valores:
    ei = Kernels._eh_inteiro(v)
    try:
        Kernels._validar_impar_positivo(v, "teste"); val = "aceito"
    except (ValueError, TypeError) as e:
        val = "ValueError"
    linhas.append([repr(v), type(v).__name__, str(ei), val])
tab = ax.table(cellText=linhas, colLabels=cab, loc="center", cellLoc="center")
tab.scale(1, 1.6); tab.auto_set_font_size(False); tab.set_fontsize(11)
for (i, j), cel in tab.get_celld().items():
    if i == 0: cel.set_facecolor("#ddd"); continue
    t = cel.get_text().get_text()
    if j >= 2 and t in ("True", "aceito"): cel.set_facecolor("#c8f7c5")
    if j >= 2 and t in ("False", "ValueError"): cel.set_facecolor("#f7c5c5")
salvar(fig, P, "01_tabela_verdade.png")

fig, axs = plt.subplots(1, 2, figsize=(10, 4.5))
k3 = np.zeros((3, 3)); k3[1, 1] = 1
k4 = np.zeros((4, 4))
for a, k, t in [(axs[0], k3, "lado ímpar (3x3): existe um centro"), (axs[1], k4, "lado par (4x4): não há pixel central")]:
    a.imshow(k, cmap="Greens", vmin=0, vmax=1)
    a.set_xticks(np.arange(-.5, k.shape[1]), minor=True); a.set_yticks(np.arange(-.5, k.shape[0]), minor=True)
    a.grid(which="minor", color="k"); a.set_title("02 — " + t)
    c = (k.shape[0] - 1) / 2
    a.plot(c, c, "rx", ms=20, mew=3)
axs[1].text(1.5, 1.5, "centro geométrico\ncai na quina", ha="center", va="center", color="red", fontsize=9,
            bbox=dict(facecolor="white", alpha=.8))
salvar(fig, P, "02_por_que_impar.png")
