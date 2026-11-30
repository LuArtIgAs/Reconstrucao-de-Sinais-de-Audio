"""Imagens de AnalisadorAudio.calcular_metricas."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()


M = [A.calcular_metricas(r) for r in RES]
grupos = [("RMS (%)", ["rms_ciclo_pct", "rms_sistole_pct"]), ("ZCR (Hz)", ["zcr_ciclo_hz", "zcr_sistole_hz"]),
          ("Pico / centroide (Hz)", ["freq_pico_ciclo_hz", "freq_pico_sistole_hz", "centroide_espectral_ciclo_hz", "centroide_espectral_sistole_hz"]),
          ("Energia sístole (%)", ["energia_sistole_10_80hz_pct", "energia_sistole_90_170hz_pct", "energia_sistole_170_500hz_pct"])]
fig, axs = plt.subplots(1, 4, figsize=(21, 5))
for a, (titulo, chaves) in zip(axs, grupos):
    x = np.arange(len(chaves)); w = .27
    for k, m in enumerate(M):
        a.bar(x + (k - 1) * w, [m[c] for c in chaves], w, color=CORES_SINAIS[m["nome"]], label=m["rotulo"])
    a.set_xticks(x); a.set_xticklabels([c.replace("_pct", "").replace("_hz", "").replace("energia_sistole_", "") for c in chaves], rotation=25, ha="right", fontsize=8)
    a.set_title(titulo); a.grid(alpha=.3, axis="y")
axs[0].legend()
fig.suptitle("01 — Principais métricas por sinal")
salvar(fig, P, "01_metricas_comparadas.png")

chaves = list(M[0].keys())
fig, ax = plt.subplots(figsize=(14, 13)); ax.axis("off")
cel = [[c] + [str(m[c]) if not isinstance(m[c], list) or len(m[c]) < 5 else f"[{len(m[c])} itens]" for m in M] for c in chaves]
tab = ax.table(cellText=cel, colLabels=["chave"] + [m["rotulo"] for m in M], loc="center", cellLoc="left")
tab.auto_set_font_size(False); tab.set_fontsize(8.5); tab.scale(1, 1.25)
ax.set_title("02 — Dicionário completo devolvido (mesma ordem do JSON)")
salvar(fig, P, "02_dicionario_completo.png")
