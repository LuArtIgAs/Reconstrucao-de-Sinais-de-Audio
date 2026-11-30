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

# ----------------------------------------------------------------------
# Séries completas (como dentro da função, depois da interpolação)
# ----------------------------------------------------------------------
yc_i = E._interpolar_lacunas(yc); yt_i = E._interpolar_lacunas(yt); yb_i = E._interpolar_lacunas(yb)
me = E._estimar_meia_espessura(m)
mc, Mc = E._extremos_plato(yc_i); mt, _ = E._extremos_plato(yt_i); _, Mb = E._extremos_plato(yb_i)


def decidir(x):
    """Reproduz a decisão da função para a coluna x e devolve um texto explicativo."""
    ext = yb_i[x] - yt_i[x]
    lim = 2 * me + 2
    if ext <= lim:
        return f"extensão {ext:.0f} ≤ {lim:.0f} px\n→ traço não esticado\n→ fica o centroide"
    ac, ab = yc_i[x] < roi.y_zero, yc_i[x] > roi.y_zero
    p = bool(mc[x] or (mt[x] and ac)); v = bool(Mc[x] or (Mb[x] and ab))
    linhas = [f"extensão {ext:.0f} > {lim:.0f} px ✓",
              f"mín. centroide: {'sim' if mc[x] else 'não'}   mín. topo: {'sim' if mt[x] else 'não'}",
              f"máx. centroide: {'sim' if Mc[x] else 'não'}   máx. base: {'sim' if Mb[x] else 'não'}",
              f"centroide {'acima' if ac else 'abaixo'} do zero"]
    if p and not v:
        linhas.append(f"→ PICO: min({yc_i[x]:.1f}, {yt_i[x]:.0f}+{me:.0f}) = {y_ref[x]:.1f}")
    elif v and not p:
        linhas.append(f"→ VALE: max({yc_i[x]:.1f}, {yb_i[x]:.0f}−{me:.0f}) = {y_ref[x]:.1f}")
    elif p and v:
        linhas.append("→ ambígua: fica o centroide")
    else:
        linhas.append("→ não é extremo (flanco)\n→ fica o centroide")
    return "\n".join(linhas)


# ----------------------------------------------------------------------
# 06 — Quatro colunas típicas e a decisão em cada uma
# ----------------------------------------------------------------------
casos = [(50, "trecho calmo"), (172, "flanco de subida"), (174, "pico (pelo platô do topo)"), (170, "vale (pela base)")]
fig, axs = plt.subplots(2, 4, figsize=(20, 10), gridspec_kw={"height_ratios": [3, 1.25]})
for j, (x, nome) in enumerate(casos):
    a = axs[0, j]
    ya = int(max(0, yt_i[x] - 10)); yb2 = int(min(Hh, yb_i[x] + 11))
    a.imshow(roi.roi_plot[ya:yb2, x - 6:x + 7], aspect="auto", interpolation="nearest",
             extent=(x - 6.5, x + 6.5, yb2 - .5, ya - .5))
    a.axvspan(x - .5, x + .5, color="cyan", alpha=.25)
    a.plot([x], [yt_i[x]], "g^", ms=10, label=f"topo = {yt_i[x]:.0f}")
    a.plot([x], [yb_i[x]], "bv", ms=10, label=f"base = {yb_i[x]:.0f}")
    a.plot([x], [yc_i[x]], "yo", ms=11, mec="k", label=f"centroide = {yc_i[x]:.1f}")
    a.plot([x], [y_ref[x]], "r*", ms=15, mec="k", label=f"y_refinado = {y_ref[x]:.1f}")
    a.set_title(f"x = {x}: {nome}", fontsize=12); a.legend(fontsize=8, loc="lower right" if j != 3 else "upper right")
    a.set_xlabel("coluna x"); a.set_ylabel("y")
    axs[1, j].axis("off")
    axs[1, j].text(0.0, 1.0, decidir(x), va="top", fontsize=10.5, family="monospace")
fig.suptitle(f"06 — A decisão em quatro colunas reais do painel (a)  (meia_espessura = {me:.0f} px → "
             f"limiar de extensão = 2·{me:.0f}+2 = {2 * me + 2:.0f} px)", fontsize=13)
fig.tight_layout()
salvar(fig, P, "06_quatro_colunas_tipicas.png")

# ----------------------------------------------------------------------
# 07 — Por que a janela [topo−1, base+1]
# ----------------------------------------------------------------------
x = 510
l = np.where(m[:, x])[0]; i0, i1 = max(0, l[0] - 1), min(Hh, l[-1] + 2)
w = np.maximum(suav[:, x], 0)
yc_sem = idx @ w / w.sum()
frac_fora = 1 - w[i0:i1].sum() / w.sum()
fig, axs = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [1, 1.3]})
axs[0].imshow(m[:, x - 4:x + 5], cmap="gray_r", aspect="auto", interpolation="nearest",
              extent=(x - 4.5, x + 4.5, Hh - .5, -.5))
axs[0].axvspan(x - .5, x + .5, color="cyan", alpha=.3)
axs[0].axvspan(x - 1.5, x - .5, color="orange", alpha=.25)
axs[0].set_ylim(200, 0); axs[0].set_xticks(range(x - 4, x + 5))
for xx in (x - 1, x, x + 1):
    r = np.where(m[:, xx])[0]
    axs[0].text(xx, 196, f"{r.min()}–{r.max()}", ha="center", fontsize=8, rotation=90, va="bottom")
axs[0].set_title(f"07a — máscara da curva em volta de x = {x} (pico do S2)\n"
                 f"a coluna {x} (ciano) tem traço em y = {l[0]}–{l[-1]};\n"
                 f"a vizinha {x - 1} (laranja, flanco do pico) vai até y = {np.where(m[:, x - 1])[0].max()}", fontsize=10)
axs[1].fill_betweenx(idx, 0, w, color="tab:purple", alpha=.5, step="mid", label="peso na coluna (mapa suavizado)")
axs[1].axhspan(i0 - .5, i1 - .5, color="cyan", alpha=.15, label=f"janela [topo−1, base+1] = [{i0}, {i1 - 1}]")
axs[1].axhline(yc[x], color="red", lw=2, label=f"centroide COM janela = {yc[x]:.1f}")
axs[1].axhline(yc_sem, color="orange", lw=2, ls="--", label=f"centroide SEM janela = {yc_sem:.1f}")
axs[1].axhline(l[0], color="green", ls=":", label=f"topo = {l[0]}")
axs[1].set_ylim(200, 0); axs[1].set_xlabel("peso"); axs[1].set_ylabel("y"); axs[1].legend(fontsize=9, loc="lower right")
axs[1].set_title(f"07b — o Gaussiano 3×3 mistura colunas vizinhas: {frac_fora:.0%} do peso da coluna {x}\n"
                 f"vem do flanco íngreme da coluna {x - 1}. Sem a janela o centroide cai {yc_sem - yc[x]:.0f} px.", fontsize=10)
salvar(fig, P, "07_por_que_a_janela.png")
print(f"janela: x={x} com={yc[x]:.2f} sem={yc_sem:.2f} fora={frac_fora:.3f}")
