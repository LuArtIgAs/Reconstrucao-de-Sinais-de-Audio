"""Imagens de FiltroEspacial.media."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
F = FiltroEspacial()


tp = testpat()[300:720, 300:720]
fig, axs = plt.subplots(1, 4, figsize=(20, 5.4))
axs[0].imshow(tp); axs[0].set_title("01a — entrada RGB (recorte do testpat)")
for a, (h, w) in zip(axs[1:], [(3, None), (9, None), (1, 15)]):
    o = F.media(tp, h, w); a.imshow(ManipuladorImagem.para_uint8(o, "clip"))
    a.set_title(f"media(img, {h}, {w})" + ("  (horizontal)" if w else ""))
for a in axs: a.axis("off")
salvar(fig, P, "01_efeito_em_cores.png")

f1 = ManipuladorImagem.carregar(RAIZ / "Figure1.png")[60:160, 150:300]
fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
axs[0].imshow(f1); axs[0].set_title("02a — Figure1 (zoom no S1)")
axs[1].imshow(ManipuladorImagem.para_uint8(F.media(f1, 3), "clip")); axs[1].set_title("02b — media 3x3: curva engrossa e clareia")
axs[2].imshow(ManipuladorImagem.para_uint8(F.media(f1, 9), "clip")); axs[2].set_title("02c — media 9x9: picos estreitos somem")
for a in axs: a.axis("off")
salvar(fig, P, "02_efeito_na_curva.png")
