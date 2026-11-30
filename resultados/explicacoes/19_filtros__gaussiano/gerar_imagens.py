"""Imagens de FiltroEspacial.gaussiano."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
F = FiltroEspacial()


f1 = ManipuladorImagem.carregar(RAIZ / "Figure1.png")[60:160, 150:300]
fig, axs = plt.subplots(2, 3, figsize=(15, 8))
axs[0, 0].imshow(f1); axs[0, 0].set_title("01a — Figure1 (zoom no S1)")
for a, (t, s) in zip([axs[0, 1], axs[0, 2], axs[1, 0], axs[1, 1]], [(3, .8), (5, 1.2), (9, 2.0), (15, 4.0)]):
    a.imshow(ManipuladorImagem.para_uint8(F.gaussiano(f1, t, s), "clip")); a.set_title(f"gaussiano(img, {t}, σ={s})")
axs[1, 2].imshow(ManipuladorImagem.para_uint8(F.media(f1, 5), "clip")); axs[1, 2].set_title("(comparação) media 5x5")
for a in axs.ravel(): a.axis("off")
fig.suptitle("01 — Gaussiano 3x3 σ=0.8 é o usado no pipeline (remove serrilhado sem achatar picos)")
salvar(fig, P, "01_efeito_na_curva.png")

linha = ManipuladorImagem.para_cinza(f1)[:, 75]
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(linha, "k", lw=2, label="original (coluna x=75)")
for t, s in [(3, .8), (9, 2.0)]:
    ax.plot(ManipuladorImagem.para_cinza(F.gaussiano(f1, t, s))[:, 75], label=f"gauss {t}, σ={s}")
ax.plot(ManipuladorImagem.para_cinza(F.media(f1, 9))[:, 75], "--", label="média 9x9")
ax.set_xlabel("y"); ax.set_ylabel("cinza"); ax.legend(); ax.grid(alpha=.3)
ax.set_title("02 — Perfil vertical: o vale (traço da curva) fica mais raso e largo")
salvar(fig, P, "02_perfil.png")
