"""Imagens de PipelineRequisito2.executar (reconstruir_audio.py)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


fig, ax = plt.subplots(figsize=(14, 7)); ax.axis("off")
caixas = [("Figure1.png", .02, "#e5e7eb"), ("ManipuladorImagem\n.carregar", .14, "#dbeafe"), ("SegmentadorGraficos\n.segmentar", .30, "#fde68a"),
          ("ExtratorSinalAudio\n.processar  (×3)", .50, "#bbf7d0"), ("AnalisadorAudio\n.gerar_relatorio\n_artefatos", .70, "#fecaca"), ("terminal:\n_imprimir_tabela\n_resumo", .88, "#e9d5ff")]
for txt, x, cor in caixas:
    ax.add_patch(mpatches.FancyBboxPatch((x, .55), .1, .25, boxstyle="round,pad=0.01", color=cor, ec="k"))
    ax.text(x + .05, .675, txt, ha="center", va="center", fontsize=9)
for (_, x, _), (_, x2, _) in zip(caixas[:-1], caixas[1:]):
    ax.annotate("", (x2, .675), (x + .1, .675), arrowprops=dict(arrowstyle="->", lw=1.5))
saidas = [(.14, "rgb (867,707,3)"), (.30, "3 × RoiGrafico"), (.50, "3 × SinalReconstruido\n+ audio/*.wav"), (.70, "intermediarias/, figuras_relatorio/\nmetricas_reconstrucao.json")]
for x, t in saidas: ax.text(x + .05, .45, t, ha="center", va="top", fontsize=8.5, color="#374151")
ax.set_xlim(0, 1); ax.set_ylim(.2, 1)
ax.set_title("01 — O que executar() encadeia")
salvar(fig, P, "01_fluxo.png")

M = [analisador().calcular_metricas(r) for r in processar()]
import io, contextlib  # noqa: E401,E402
sys.path.insert(0, str(RAIZ))
from reconstruir_audio import PipelineRequisito2  # noqa: E402
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    PipelineRequisito2._imprimir_tabela_resumo(M)
fig, ax = plt.subplots(figsize=(15, 2.6)); ax.axis("off")
ax.text(0, .95, buf.getvalue(), family="monospace", fontsize=10, va="top")
ax.set_title("02 — Tabela impressa no terminal (_imprimir_tabela_resumo)")
salvar(fig, P, "02_tabela_terminal.png")

fig, axs = plt.subplots(3, 3, figsize=(18, 9))
for k, r in enumerate(processar()):
    c = CORES_SINAIS[r.roi.nome]
    axs[k, 0].imshow(r.roi.roi_plot); axs[k, 0].set_title(f"{r.roi.rotulo} — imagem", fontsize=10); axs[k, 0].axis("off")
    axs[k, 1].plot(r.t_audio + r.roi.t_inicio, r.pcm_int16, color=c, lw=.6); axs[k, 1].set_title("áudio reconstruído (PCM)", fontsize=10)
    f, m = analisador()._espectro_fft(r.sinal_5khz_fisico, r.fs); axs[k, 2].plot(f, m, color=c); axs[k, 2].set_xlim(0, 600); axs[k, 2].set_title("espectro", fontsize=10)
fig.suptitle("03 — Da imagem ao som: resultado de ponta a ponta")
salvar(fig, P, "03_ponta_a_ponta.png")
