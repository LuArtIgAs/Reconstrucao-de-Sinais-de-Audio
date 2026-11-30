"""Imagens de FiltroEspacial.laplaciano."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
F = FiltroEspacial()


tp = testpat()[300:720, 300:720]
lap = F.laplaciano(tp)
fig, axs = plt.subplots(1, 3, figsize=(16, 5.3))
axs[0].imshow(tp); axs[0].set_title("01a — entrada RGB")
v = np.percentile(np.abs(lap), 99.5)
axs[1].imshow(lap, cmap="coolwarm", vmin=-v, vmax=v); axs[1].set_title("01b — laplaciano (com sinal)")
axs[2].imshow(ManipuladorImagem.para_uint8(lap, "abs_norm"), cmap="gray"); axs[2].set_title("01c — para_uint8(abs_norm)")
for a in axs: a.axis("off")
salvar(fig, P, "01_efeito.png")

c = recorte_shapes(160)
ruido = c + np.random.default_rng(0).normal(0, 12, c.shape)
_, _, ms = F.sobel(ruido); ls = F.laplaciano(ruido)
fig, axs = plt.subplots(1, 3, figsize=(15, 4.8))
axs[0].imshow(ruido, cmap="gray"); axs[0].set_title("02a — entrada com ruído (σ=12)")
def razao(r):
    return np.percentile(np.abs(r), 99.9) / np.median(np.abs(r[20:80, 20:80]))  # borda / ruído em área lisa
axs[1].imshow(ms, cmap="gray"); axs[1].set_title(f"02b — Sobel: borda/ruído ≈ {razao(ms):.0f}")
axs[2].imshow(np.abs(ls), cmap="gray"); axs[2].set_title(f"02c — Laplaciano: borda/ruído ≈ {razao(ls):.0f}\n(2ª derivada amplifica mais o ruído)")
for a in axs: a.axis("off")
salvar(fig, P, "02_sensibilidade_a_ruido.png")
