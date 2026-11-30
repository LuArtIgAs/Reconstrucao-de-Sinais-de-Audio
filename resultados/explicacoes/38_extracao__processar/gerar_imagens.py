"""Imagens de ExtratorSinalAudio.processar (Etapas 3–5 juntas)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()


for res in processar():
    roi = res.roi
    fig, axs = plt.subplots(5, 1, figsize=(13, 15))
    axs[0].imshow(roi.mapa_curva_limpa, cmap="magma", aspect="auto"); axs[0].set_title("entrada: roi.mapa_curva_limpa")
    axs[1].imshow(res.mapa_suavizado, cmap="magma", aspect="auto"); axs[1].set_title("1. filtrar_estrutura → mapa_suavizado (+ sobel, laplaciano)")
    axs[2].imshow(roi.roi_plot, aspect="auto"); axs[2].plot(res.y_extraido, "r", lw=1)
    axs[2].set_title(f"2. extrair_curva_1d → y_extraido (aderência {res.taxa_aderencia_mascara:.1%})")
    axs[3].plot(res.t_audio, res.sinal_5khz_fisico * 100, color=CORES_SINAIS[roi.nome]); axs[3].set_xlim(0, roi.duracao_s); axs[3].grid(alpha=.3)
    axs[3].set_title("3. reamostrar_e_quantizar → sinal_5khz_fisico (%)")
    axs[4].plot(res.t_audio, res.pcm_int16, color="k", lw=.7); axs[4].set_xlim(0, roi.duracao_s); axs[4].grid(alpha=.3)
    axs[4].set_title(f"4. pcm_int16 → salvar_wav('{roi.nome}.wav')  [{len(res.pcm_int16)} amostras, 5 kHz]")
    for a in axs[:3]: a.axis("off")
    fig.suptitle(f"01 — processar: {roi.rotulo}", fontsize=14)
    salvar(fig, P, f"01_fluxo_{roi.nome}.png")
