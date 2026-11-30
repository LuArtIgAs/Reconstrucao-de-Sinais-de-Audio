"""Imagens de AnalisadorAudio.gerar_relatorio_artefatos (e _salvar_figura, _cor)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

import tempfile  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    metricas, js = A.gerar_relatorio_artefatos(figura(), list(RES), d)
    arvore = []
    for p in sorted(Path(d).rglob("*")):
        rel = p.relative_to(d); nivel = len(rel.parts) - 1
        arvore.append("    " * nivel + ("📁 " if p.is_dir() else "") + rel.name + ("" if p.is_dir() else f"  ({p.stat().st_size // 1024} KB)"))
fig, ax = plt.subplots(figsize=(10, 12)); ax.axis("off")
ax.text(0, 1, "\n".join(a.replace("📁 ", "[pasta] ") for a in arvore), family="monospace", fontsize=9, va="top")
ax.set_title("01 — Árvore de arquivos gerada (pasta temporária)")
salvar(fig, P, "01_arvore_gerada.png")

fig, ax = plt.subplots(figsize=(8, 2.2)); ax.axis("off")
for k, n in enumerate(["normal", "still", "vsd", "outro"]):
    ax.add_patch(mpatches.Rectangle((k * 2, 0), 1.8, 1, color=A._cor(n))); ax.text(k * 2 + .9, -.3, f"_cor('{n}')\n{A._cor(n)}", ha="center", va="top", fontsize=9)
ax.set_xlim(0, 8); ax.set_ylim(-1.2, 1.1); ax.set_title("02 — Cor fixa por sinal (_cor)")
salvar(fig, P, "02_cores.png")
