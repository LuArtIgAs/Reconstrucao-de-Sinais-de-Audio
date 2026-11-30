"""Imagens de AnalisadorAudio._janela_sistole, _recortar_sistole e _limitar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

from src.analise_espectral import _limitar  # noqa: E402

fig, axs = plt.subplots(3, 1, figsize=(13, 8), sharex=True)
for a, r in zip(axs, RES):
    t0, t1 = A._janela_sistole(r); s = A._recortar_sistole(r)
    a.plot(r.t_audio, r.sinal_5khz_fisico * 100, color="lightgray", lw=.8)
    i0 = int(round(t0 * r.fs)); a.plot(r.t_audio[i0:i0 + len(s)], s * 100, color=CORES_SINAIS[r.roi.nome], lw=.9)
    a.axvspan(t0, t1, color=CORES_SINAIS[r.roi.nome], alpha=.08)
    a.set_title(f"{r.roi.rotulo}: janela {t0}–{t1} s → amostras [{i0}, {int(round(t1 * r.fs))}) = {len(s)} amostras", fontsize=10)
axs[-1].set_xlabel("t (s)"); fig.suptitle("01 — Sístole recortada (entre S1 e S2)")
salvar(fig, P, "01_recorte.png")

fig, ax = plt.subplots(figsize=(11, 3.5)); ax.axis("off")
casos = [(-50, 0, 2500), (100, 0, 2500), (3000, 0, 2500), (800, 1200, 2500)]
ax.text(0, .95, "_limitar(valor, minimo, maximo) = max(minimo, min(valor, maximo))\n\n" +
        "\n".join(f"_limitar({v:>5}, {mn:>4}, {mx}) = {_limitar(v, mn, mx)}" for v, mn, mx in casos) +
        "\n\nNo recorte: fim = _limitar(fim, inicio, len)  → janela fora do sinal vira array vazio, não erro.",
        family="monospace", fontsize=11, va="top")
ax.set_title("02 — Proteção dos índices")
salvar(fig, P, "02_limitar.png")
