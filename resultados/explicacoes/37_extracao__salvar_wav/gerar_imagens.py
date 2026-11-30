"""Imagens de ExtratorSinalAudio.salvar_wav."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _comum import *  # noqa: E402,F403
import matplotlib.patches as mpatches  # noqa: E402
P = cabecalho(__file__)
E = extrator()

import tempfile, wave  # noqa: E401,E402

res = processar()[0]
with tempfile.TemporaryDirectory() as d:
    caminho = E.salvar_wav(res.pcm_int16, Path(d) / "normal.wav", fs=5000)
    bruto = caminho.read_bytes()
    with wave.open(str(caminho)) as w:
        info = (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes())
        lido = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")

fig, axs = plt.subplots(1, 2, figsize=(16, 5), gridspec_kw={"width_ratios": [1.2, 1]})
hexs = " ".join(f"{b:02x}" for b in bruto[:64])
linhas = [hexs[i:i + 48] for i in range(0, len(hexs), 48)]
axs[0].axis("off")
axs[0].text(0, .98, "Primeiros 64 bytes do arquivo:\n\n" + "\n".join(linhas) + "\n\n"
            f"'RIFF' ... 'WAVE' 'fmt ' ... 'data'\n\n"
            f"canais={info[0]}  bytes/amostra={info[1]}  fs={info[2]} Hz  amostras={info[3]}\n"
            f"tamanho = 44 (cabeçalho) + {info[3]}×2 = {len(bruto)} bytes", family="monospace", fontsize=9.5, va="top")
axs[0].set_title("01a — Estrutura do .wav gerado")
a = res.pcm_int16[:4]
axs[1].axis("off")
axs[1].text(0, .95, "Little-endian ('<i2'): byte menos significativo primeiro\n\n" +
            "\n".join(f"{int(v):>7d} → 0x{int(v) & 0xffff:04x} → bytes: {int(v) & 0xff:02x} {(int(v) >> 8) & 0xff:02x}" for v in a),
            family="monospace", fontsize=10, va="top")
axs[1].set_title("01b — Como cada amostra vira 2 bytes")
salvar(fig, P, "01_estrutura_do_arquivo.png")

fig, ax = plt.subplots(figsize=(13, 3.5))
ax.plot(res.pcm_int16, lw=.7, label="pcm_int16 em memória"); ax.plot(lido, "--", lw=.7, label="relido do .wav")
ax.legend(); ax.set_title(f"02 — Ida e volta: idênticos = {np.array_equal(lido, res.pcm_int16)}"); ax.grid(alpha=.3)
salvar(fig, P, "02_ida_e_volta.png")
