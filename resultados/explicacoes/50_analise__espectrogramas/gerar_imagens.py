"""Imagens de AnalisadorAudio._salvar_espectrogramas (STFT)."""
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
from scipy.signal import spectrogram  # noqa: E402
from src.analise_espectral import STFT_NPERSEG, STFT_NOVERLAP, STFT_NFFT  # noqa: E402

r = RES[2]; x = r.sinal_5khz_fisico; fs = r.fs
fig, axs = plt.subplots(2, 1, figsize=(13, 7), sharex=True)
axs[0].plot(r.t_audio, x, lw=.6, color=CORES_SINAIS["vsd"])
passo = STFT_NPERSEG - STFT_NOVERLAP
for k, i in enumerate(range(0, 5 * passo * 6, passo * 6)):
    t0 = i / fs; axs[0].add_patch(mpatches.Rectangle((t0, -.6 + .08 * k), STFT_NPERSEG / fs, .9, fill=False, ec=f"C{k}", lw=1.5))
axs[0].set_title(f"01a — janelas de {STFT_NPERSEG} amostras ({STFT_NPERSEG / fs * 1000:.0f} ms), passo {passo} ({passo / fs * 1000:.1f} ms) = 90% de sobreposição (mostrando 1 a cada 6)")
f, t, s = spectrogram(x, fs=fs, window="hann", nperseg=STFT_NPERSEG, noverlap=STFT_NOVERLAP, nfft=STFT_NFFT, mode="psd")
ok = f <= 600; db = 10 * np.log10(s[ok] + 1e-12)
im = axs[1].pcolormesh(t, f[ok], db, shading="gouraud", cmap="turbo", vmin=db.max() - 45, vmax=db.max())
fig.colorbar(im, ax=axs[1], label="dB"); axs[1].set_ylabel("Hz"); axs[1].set_xlabel("t (s)")
axs[1].set_title(f"01b — cada janela vira uma coluna: FFT de {STFT_NFFT} pontos (Δf={fs / STFT_NFFT:.1f} Hz), PSD em dB, faixa de 45 dB")
salvar(fig, P, "01_como_a_stft_funciona.png")

fig, axs = plt.subplots(1, 3, figsize=(18, 4.5))
for a, (nps, nov) in zip(axs, [(64, 56), (160, 144), (500, 450)]):
    f, t, s = spectrogram(x, fs=fs, window="hann", nperseg=nps, noverlap=nov, nfft=max(512, nps), mode="psd")
    ok = f <= 600; db = 10 * np.log10(s[ok] + 1e-12)
    a.pcolormesh(t, f[ok], db, shading="gouraud", cmap="turbo", vmin=db.max() - 45, vmax=db.max())
    a.set_title(f"nperseg={nps} ({nps / fs * 1000:.0f} ms)" + ("  ← usado" if nps == 160 else ""))
fig.suptitle("02 — Compromisso tempo × frequência (VSD): janela curta = tempo nítido, frequência borrada; longa = o contrário")
salvar(fig, P, "02_compromisso_tempo_frequencia.png")

with tempfile.TemporaryDirectory() as d:
    A._salvar_espectrogramas(list(RES), Path(d) / "e.png")
    im = Image.open(Path(d) / "e.png"); fig, ax = plt.subplots(figsize=(im.width / 130, im.height / 130)); ax.imshow(im); ax.axis("off")
    ax.set_title("03 — Saída de _salvar_espectrogramas"); salvar(fig, P, "03_saida_final.png")
