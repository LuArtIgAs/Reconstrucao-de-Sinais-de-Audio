"""Gera as imagens passo a passo de SegmentadorGraficos.detectar_faixas_paineis.

Uso (a partir da raiz do projeto):
    python resultados/explicacoes/25_segmentacao__detectar_faixas_paineis/gerar_imagens.py
"""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

from src.imagem import ManipuladorImagem  # noqa: E402
from src.segmentacao import (  # noqa: E402
    ALTURA_MIN_PAINEL,
    FOLGA_LINHAS_PAINEL,
    FRAC_COLUNA_MARGEM,
    LARGURA_FAIXA_MARGEM,
    LIMIAR_BRANCO,
    SegmentadorGraficos,
)

SAIDA = Path(__file__).resolve().parent
CORES = ["#1f77b4", "#2ca02c", "#9467bd"]
COR_REJEITADO = "#d62728"


def salvar(fig, nome):
    fig.savefig(SAIDA / nome, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print("gerado:", nome)


def main():
    rgb = ManipuladorImagem.carregar(RAIZ / "Figure1.png")
    seg = SegmentadorGraficos()
    H, W = rgb.shape[:2]

    # ---------------- reproduz a função, guardando os intermediários ----------------
    cinza = ManipuladorImagem.para_cinza(rgb)
    nao_branco = cinza < LIMIAR_BRANCO
    frac_col = nao_branco.mean(axis=0)
    colunas_margem = np.where(frac_col > FRAC_COLUNA_MARGEM)[0]
    x_ini = int(colunas_margem[0])
    x_fim = min(W, x_ini + LARGURA_FAIXA_MARGEM)
    faixa = cinza[:, x_ini:x_fim].mean(axis=1)
    linhas = np.where(faixa < LIMIAR_BRANCO)[0]
    grupos = seg._agrupar_indices(linhas, folga=FOLGA_LINHAS_PAINEL)
    paineis = seg.detectar_faixas_paineis(rgb)  # resultado oficial

    # ---------------- 00 original ----------------
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.imshow(rgb)
    ax.set_title(f"00 — Entrada: Figure1.png  ({W} x {H} px, RGB)")
    ax.set_xlabel("x (coluna)")
    ax.set_ylabel("y (linha)")
    salvar(fig, "00_entrada_original.png")

    # ---------------- 01 cinza ----------------
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.5))
    axs[0].imshow(cinza, cmap="gray", vmin=0, vmax=255)
    axs[0].set_title("01a — para_cinza: Y = 0.299R + 0.587G + 0.114B")
    zoom = cinza[0:80, 0:80]
    im = axs[1].imshow(zoom, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    axs[1].set_title("01b — Zoom no canto superior esquerdo (80x80 px)")
    for (yy, xx) in [(40, 3), (40, 15), (40, 45)]:
        axs[1].annotate(f"{zoom[yy, xx]:.0f}", (xx, yy), color="red", fontsize=11,
                        ha="center", va="center", weight="bold")
    fig.colorbar(im, ax=axs[1], fraction=0.046, label="intensidade (0=preto, 255=branco)")
    axs[1].text(0, 88, "Fundo da página = 255   |   margem cinza dos painéis = 240",
                fontsize=10, color="darkred")
    salvar(fig, "01_conversao_cinza.png")

    # ---------------- 02 máscara não-branco ----------------
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.imshow(nao_branco, cmap="gray_r", interpolation="nearest")
    ax.set_title(f"02 — Máscara 'cinza < {LIMIAR_BRANCO:.0f}' (preto = NÃO branco)")
    ax.text(W * 0.02, H * 0.985,
            "A margem cinza (240) vira preto; o fundo da página (255) e o\n"
            "fundo dos gráficos (255) viram branco.",
            fontsize=9, color="darkred", va="bottom",
            bbox=dict(facecolor="white", alpha=0.85))
    salvar(fig, "02_mascara_nao_branco.png")

    # ---------------- 03 perfil por coluna ----------------
    fig = plt.figure(figsize=(13, 8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.2])
    ax0 = fig.add_subplot(gs[0, :])
    ax0.plot(frac_col, color="black", lw=1)
    ax0.axhline(FRAC_COLUNA_MARGEM, color="orange", ls="--",
                label=f"FRAC_COLUNA_MARGEM = {FRAC_COLUNA_MARGEM}")
    ax0.fill_between(np.arange(W), 0, frac_col, where=frac_col > FRAC_COLUNA_MARGEM,
                     color="orange", alpha=0.4, label="colunas acima do limiar")
    ax0.axvline(x_ini, color="red", lw=2, label=f"x_ini = primeira coluna acima = {x_ini}")
    ax0.set_xlim(0, W)
    ax0.set_ylim(0, 1.05)
    ax0.set_xlabel("x (coluna)")
    ax0.set_ylabel("fração de pixels não brancos")
    ax0.set_title("03a — np.mean(cinza < 248, axis=0): quanto de cada COLUNA é 'não branco'")
    ax0.legend(loc="upper right")

    ax1 = fig.add_subplot(gs[1, 0])
    n = 45
    ax1.bar(np.arange(n), frac_col[:n],
            color=["red" if i == x_ini else ("orange" if frac_col[i] > FRAC_COLUNA_MARGEM else "gray")
                   for i in range(n)])
    ax1.axhline(FRAC_COLUNA_MARGEM, color="orange", ls="--")
    ax1.set_title(f"03b — Zoom nas colunas 0–{n - 1}")
    ax1.set_xlabel("x (coluna)")
    for i in [5, 10, x_ini, 33, 35]:
        ax1.text(i, frac_col[i] + 0.02, f"{frac_col[i]:.2f}", ha="center", fontsize=8)

    ax2 = fig.add_subplot(gs[1, 1])
    ax2.imshow(rgb[:, :n], aspect="auto", interpolation="nearest")
    ax2.axvline(x_ini, color="red", lw=2)
    ax2.set_title("03c — As mesmas colunas na imagem")
    ax2.set_xlabel("x (coluna)")
    salvar(fig, "03_perfil_por_coluna.png")

    # ---------------- 04 faixa da margem ----------------
    fig, axs = plt.subplots(1, 2, figsize=(11, 7), gridspec_kw={"width_ratios": [3, 1]})
    axs[0].imshow(rgb)
    axs[0].add_patch(mpatches.Rectangle((x_ini - 0.5, -0.5), x_fim - x_ini, H,
                                        fill=True, color="red", alpha=0.35))
    axs[0].set_title(f"04a — Faixa analisada: colunas [{x_ini}, {x_fim})  "
                     f"(LARGURA_FAIXA_MARGEM = {LARGURA_FAIXA_MARGEM})")
    axs[1].imshow(rgb[:, x_ini:x_fim], aspect="auto", interpolation="nearest")
    axs[1].set_title("04b — Só a faixa\n(esticada na horizontal)")
    axs[1].set_xticks([0, x_fim - x_ini - 1])
    axs[1].set_xticklabels([x_ini, x_fim - 1])
    salvar(fig, "04_faixa_da_margem.png")

    # ---------------- 05 perfil por linha ----------------
    fig, axs = plt.subplots(1, 2, figsize=(12, 8), sharey=True,
                            gridspec_kw={"width_ratios": [1, 1.4]})
    axs[0].imshow(rgb[:, :120], aspect="auto")
    axs[0].axvspan(x_ini, x_fim, color="red", alpha=0.3)
    axs[0].set_title("05a — Recorte esquerdo da figura")
    axs[1].plot(faixa, np.arange(H), color="black", lw=1)
    axs[1].axvline(LIMIAR_BRANCO, color="orange", ls="--", label=f"LIMIAR_BRANCO = {LIMIAR_BRANCO:.0f}")
    axs[1].fill_betweenx(np.arange(H), faixa, 255, where=faixa < LIMIAR_BRANCO,
                         color="orange", alpha=0.4, label="linha 'não branca' (entra em linhas_painel)")
    axs[1].set_xlim(min(200, faixa.min() - 5), 256)
    axs[1].set_xlabel("média de cinza nas 16 colunas da faixa")
    axs[1].set_title("05b — faixa_esquerda = cinza[:, x_ini:x_fim].mean(axis=1)")
    axs[1].legend(loc="center left")
    axs[0].set_ylabel("y (linha)")
    salvar(fig, "05_perfil_por_linha.png")

    # ---------------- 06 agrupamento ----------------
    fig, axs = plt.subplots(1, 2, figsize=(13, 7.5), gridspec_kw={"width_ratios": [1.3, 1]})
    axs[0].imshow(rgb)
    k = 0
    legendas = []
    for g in grupos:
        y0, y1, alt = int(g[0]), int(g[-1]), len(g)
        aceito = alt >= ALTURA_MIN_PAINEL
        cor = CORES[k % 3] if aceito else COR_REJEITADO
        axs[0].add_patch(mpatches.Rectangle((x_ini - 0.5, y0 - 0.5), x_fim - x_ini, y1 - y0 + 1,
                                            color=cor, alpha=0.8))
        axs[0].add_patch(mpatches.Rectangle((0, y0 - 0.5), W - 1, y1 - y0 + 1,
                                            fill=False, ec=cor, lw=1.5, ls="-" if aceito else ":"))
        status = "ACEITO" if aceito else f"REJEITADO (< {ALTURA_MIN_PAINEL})"
        legendas.append((cor, f"grupo y={y0}..{y1}  altura={alt} px  → {status}"))
        if aceito:
            k += 1
    axs[0].set_title(f"06a — _agrupar_indices(linhas, folga={FOLGA_LINHAS_PAINEL}) e filtro de altura")
    axs[1].axis("off")
    texto_y = 0.95
    axs[1].text(0, texto_y, "Grupos encontrados:", fontsize=12, weight="bold")
    for cor, txt in legendas:
        texto_y -= 0.08
        axs[1].add_patch(mpatches.Rectangle((0, texto_y - 0.015), 0.04, 0.04, color=cor,
                                            transform=axs[1].transAxes))
        axs[1].text(0.06, texto_y, txt, fontsize=10)
    texto_y -= 0.12
    axs[1].text(0, texto_y,
                "Lacunas entre linhas consecutivas > 5 px\n"
                "separam um grupo do outro (o espaço\n"
                "branco com '(a)', '(b)' entre painéis).\n\n"
                "O 4º grupo é a legenda 'Figure 1. Heart...':\n"
                "o texto preto passa pela faixa, mas tem só\n"
                "17 px de altura e é descartado.",
                fontsize=10, va="top")
    salvar(fig, "06_agrupamento_e_filtro.png")

    # ---------------- 07 resultado ----------------
    fig = plt.figure(figsize=(13, 8))
    gs = fig.add_gridspec(3, 2, width_ratios=[1, 1.3])
    ax = fig.add_subplot(gs[:, 0])
    ax.imshow(rgb)
    nomes = ["(a) Normal", "(b) Still", "(c) VSD"]
    for i, (y0, y1) in enumerate(paineis):
        ax.add_patch(mpatches.Rectangle((0, y0 - 0.5), W - 1, y1 - y0 + 1, fill=True,
                                        color=CORES[i], alpha=0.18))
        ax.add_patch(mpatches.Rectangle((0, y0 - 0.5), W - 1, y1 - y0 + 1, fill=False,
                                        ec=CORES[i], lw=2.5))
        ax.text(W - 5, y0 + 12, f"{nomes[i]}\ny={y0}..{y1}", color=CORES[i], ha="right",
                va="top", fontsize=9, weight="bold", bbox=dict(facecolor="white", alpha=0.8))
        sub = fig.add_subplot(gs[i, 1])
        sub.imshow(rgb[y0:y1 + 1])
        sub.set_title(f"rgb[{y0}:{y1 + 1}, :, :]  →  {nomes[i]}", color=CORES[i], fontsize=10)
        sub.axis("off")
    ax.set_title(f"07 — Retorno: {paineis}")
    salvar(fig, "07_resultado_paineis.png")

    # ---------------- 08 visão geral ----------------
    fig, axs = plt.subplots(1, 5, figsize=(20, 5.5))
    axs[0].imshow(rgb); axs[0].set_title("1. Entrada RGB")
    axs[1].imshow(nao_branco, cmap="gray_r"); axs[1].set_title("2. cinza < 248")
    axs[2].plot(frac_col, color="black"); axs[2].axhline(FRAC_COLUNA_MARGEM, color="orange", ls="--")
    axs[2].axvline(x_ini, color="red"); axs[2].set_title(f"3. perfil colunas → x_ini={x_ini}")
    axs[2].set_box_aspect(H / W)
    axs[3].plot(faixa, np.arange(H), color="black"); axs[3].invert_yaxis()
    axs[3].axvline(LIMIAR_BRANCO, color="orange", ls="--"); axs[3].set_title("4. perfil linhas na faixa")
    axs[3].set_box_aspect(H / W)
    axs[4].imshow(rgb)
    for i, (y0, y1) in enumerate(paineis):
        axs[4].add_patch(mpatches.Rectangle((0, y0), W - 1, y1 - y0, fill=False, ec=CORES[i], lw=2))
    axs[4].set_title("5. 3 painéis")
    for a in axs:
        a.tick_params(labelsize=7)
    fig.suptitle("detectar_faixas_paineis — visão geral", fontsize=14)
    salvar(fig, "08_visao_geral.png")


if __name__ == "__main__":
    main()
