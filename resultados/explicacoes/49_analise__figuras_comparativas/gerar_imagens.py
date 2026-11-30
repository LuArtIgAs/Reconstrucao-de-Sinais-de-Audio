"""Imagens de salvar_visao_geral_segmentacao, salvar_comparativo_formas_onda e _salvar_comparativo_fft."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
A = analisador()
RES = processar()

import tempfile  # noqa: E402
from PIL import Image  # noqa: E402

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    A.salvar_visao_geral_segmentacao(figura(), list(RES), d / "a.png")
    A.salvar_comparativo_formas_onda(list(RES), d / "b.png")
    A._salvar_comparativo_fft(list(RES), d / "c.png")
    for arq, nome, tit in [("a.png", "01_visao_geral_segmentacao.png", "01 — salvar_visao_geral_segmentacao"),
                           ("b.png", "02_comparativo_formas_onda.png", "02 — salvar_comparativo_formas_onda"),
                           ("c.png", "03_comparativo_fft.png", "03 — _salvar_comparativo_fft")]:
        im = Image.open(d / arq); fig, ax = plt.subplots(figsize=(im.width / 130, im.height / 130)); ax.imshow(im); ax.axis("off"); ax.set_title(tit)
        salvar(fig, P, nome)
