"""Imagens de ExtratorSinalAudio.extrair_curva_1d (passo a passo, painel (a))."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()

from src.extracao_audio import EPS_PESO_CENTROIDE  # noqa: E402

roi = segmentar()[0]
suav, _, _ = E.filtrar_estrutura(roi.mapa_curva_limpa)
m = roi.mascara_curva
Hh, W = suav.shape
idx = np.arange(Hh, dtype=float)
yc = np.full(W, np.nan); yt = yc.copy(); yb = yc.copy()
for x in range(W):
    l = np.where(m[:, x])[0]
    if not len(l): continue
    yt[x], yb[x] = l[0], l[-1]
    i0, i1 = max(0, l[0] - 1), min(Hh, l[-1] + 2)
    p = np.maximum(suav[i0:i1, x], 0)
    if p.sum() > EPS_PESO_CENTROIDE: yc[x] = idx[i0:i1] @ p / p.sum()
y_ref, interp, ader = E.extrair_curva_1d(roi, suav)

# 01 centroide de uma coluna
x = 175
l = np.where(m[:, x])[0]; i0, i1 = max(0, l[0] - 1), min(Hh, l[-1] + 2)
fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={"width_ratios": [1, 1.5]})
axs[0].imshow(suav[:, x - 15:x + 16], cmap="magma", aspect="auto"); axs[0].axvline(15, color="cyan")
axs[0].set_title(f"01a — mapa suavizado em torno de x={x}")
axs[1].barh(idx[i0:i1], np.maximum(suav[i0:i1, x], 0), color="tab:purple")
axs[1].axhline(yc[x], color="red", lw=2, label=f"centroide = {yc[x]:.2f}")
axs[1].axhline(yt[x], color="green", ls="--", label=f"topo = {yt[x]:.0f}"); axs[1].axhline(yb[x], color="blue", ls="--", label=f"base = {yb[x]:.0f}")
axs[1].invert_yaxis(); axs[1].legend(); axs[1].set_xlabel("peso (intensidade suavizada)"); axs[1].set_ylabel("y")
axs[1].set_title(f"01b — janela [topo−1, base+1]: y = Σ y·peso / Σ peso")
salvar(fig, P, "01_centroide_de_uma_coluna.png")

# 02 tres series
fig, ax = plt.subplots(figsize=(14, 5))
ax.imshow(roi.roi_plot, aspect="auto")
ax.plot(yt, "g", lw=.8, label="y_topo"); ax.plot(yb, "b", lw=.8, label="y_base"); ax.plot(yc, "r", lw=.8, label="y_centroide")
ax.set_xlim(130, 260); ax.set_ylim(180, 20); ax.legend()
ax.set_title("02 — As três séries por coluna (zoom no S1): nos picos o traço é quase vertical e topo/base se afastam")
salvar(fig, P, "02_topo_base_centroide.png")

# 03 refinamento
fig, axs = plt.subplots(1, 2, figsize=(16, 6))
for a, (xa, xb_, ya, yb_) in zip(axs, [(165, 195, 120, 20), (500, 530, 200, 0)]):
    a.imshow(roi.roi_plot, aspect="auto", interpolation="nearest")
    a.plot(yc, "y-", lw=1.5, label="centroide (achata o pico)"); a.plot(y_ref, "r-", lw=1.5, label="y_refinado")
    mud = np.where(np.abs(y_ref - yc) > .01)[0]; a.plot(mud, y_ref[mud], "wo", ms=5, mec="k", label="colunas refinadas")
    a.set_xlim(xa, xb_); a.set_ylim(ya, yb_); a.legend(fontsize=8)
axs[0].set_title("03a — S1: o ponto é empurrado até topo + meia espessura"); axs[1].set_title("03b — S2")
salvar(fig, P, "03_refinamento_de_picos.png")

# 04 resultado
fig, ax = plt.subplots(figsize=(15, 5))
ax.imshow(roi.roi_plot, aspect="auto"); ax.plot(y_ref, "r", lw=1)
ax.set_title(f"04 — Retorno: y_refinado (vermelho), colunas_interpoladas={list(interp)}, aderência={ader:.1%}")
salvar(fig, P, "04_resultado.png")

fig, ax = plt.subplots(figsize=(13, 4))
ax.plot(-(yc - roi.y_zero), label="centroide puro", alpha=.7); ax.plot(-(y_ref - roi.y_zero), label="refinado", alpha=.8)
ax.set_xlim(150, 220); ax.legend(); ax.grid(alpha=.3); ax.set_xlabel("x"); ax.set_ylabel("y_zero − y (px)")
ax.set_title("05 — Ganho de amplitude nos picos com o refinamento")
salvar(fig, P, "05_ganho_nos_picos.png")
