# `_salvar_espectrogramas`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._salvar_espectrogramas`
> **Etapa do pipeline:** relatório do Requisito 2 (`figuras_relatorio/04_comparativo_espectrogramas.png`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

A FFT (pasta 39) diz **quais** frequências existem, mas não **quando**. O espectrograma (STFT, *Short-Time Fourier Transform*) mostra as duas coisas: tempo no eixo x, frequência no y e energia na cor. É o análogo da Figura 2 do artigo de referência.

```python
STFT_NPERSEG = 160              # 32 ms a 5 kHz
STFT_NOVERLAP = 144             # 90% de sobreposição
STFT_NFFT = 512
STFT_FAIXA_DINAMICA_DB = 45.0

f_stft, t_stft, sxx = spectrogram(res.sinal_5khz_fisico, fs=res.fs, window="hann",
                                  nperseg=160, noverlap=144, nfft=512, mode="psd")
ate_freq_max = f_stft <= 600
sxx_db = 10.0 * np.log10(sxx[ate_freq_max, :] + 1e-12)
vmax = float(np.max(sxx_db))
ax.pcolormesh(t_stft, f_stft[ate_freq_max], sxx_db, shading="gouraud", cmap="turbo",
              vmin=vmax - 45, vmax=vmax)
ax.axhline(90, ...); ax.axhline(170, ...)      # limites da faixa de Still
```

`scipy.signal.spectrogram` é usado aqui: a restrição de "fazer do zero" vale só para a correlação 2D do Requisito 1.

---

## 2. Passo a passo com imagens

### Como a STFT funciona

![Como a STFT funciona](01_como_a_stft_funciona.png)

**Imagem:** [`01_como_a_stft_funciona.png`](01_como_a_stft_funciona.png)

Usando o sinal VSD:
- **01a:** o sinal é cortado em **janelas de 160 amostras (32 ms)**, cada uma deslocada **16 amostras (3,2 ms)** da anterior, com 90% de sobreposição. Os retângulos mostram 1 janela a cada 6, para não poluir.
- **01b:** cada janela passa por uma FFT de **512 pontos** (a janela de 160 é completada com zeros, o que dá Δf = 5000/512 ≈ 9,8 Hz de espaçamento na grade de frequência) e vira **uma coluna** do espectrograma.

Detalhes:
- **`mode="psd"`:** densidade espectral de potência (energia por Hz).
- **`10·log10(... + 1e-12)`:** converte para **decibéis**. O `+ 1e-12` evita `log(0)`.
- **Faixa dinâmica de 45 dB relativa ao máximo de cada sinal:** sem isso, o ruído de fundo (−100 dB ou menos) ocuparia a maior parte da escala de cores. Assim só os 45 dB mais fortes aparecem.
- **Só até 600 Hz:** acima disso não há conteúdo relevante.

### O compromisso tempo × frequência

![Compromisso](02_compromisso_tempo_frequencia.png)

**Imagem:** [`02_compromisso_tempo_frequencia.png`](02_compromisso_tempo_frequencia.png)

O mesmo sinal com três tamanhos de janela:
- **64 amostras (13 ms):** eventos no tempo nítidos, frequências borradas na vertical (Δf real ≈ 78 Hz).
- **160 amostras (32 ms), a usada:** equilíbrio. S1, sopro e S2 separados no tempo, e as bandas distinguíveis em frequência.
- **500 amostras (100 ms):** frequências finas, mas tudo borrado no tempo: S1 se mistura com o sopro.

Não dá para ter as duas resoluções ao mesmo tempo (princípio da incerteza de Gabor). 32 ms é um valor típico para sons cardíacos.

### A saída final

![Saída final](03_saida_final.png)

**Imagem:** [`03_saida_final.png`](03_saida_final.png)

Os três espectrogramas empilhados, com os limites da faixa de Still (90 e 170 Hz, tracejado branco). A escala de cor é **relativa ao máximo de cada sinal**, então "vermelho" no Normal não representa a mesma energia que "vermelho" no VSD.
- **Normal:** duas manchas fortes e verticais, S1 (~0,13 s) e S2 (~0,38 s). Entre elas a sístole só tem energia fraca (azul, −55 a −65 dB do máximo), das pequenas ondulações do traço.
- **Still:** além de S1 e S2, uma mancha **horizontal** entre 90 e 170 Hz no meio da sístole (~0,18–0,25 s), que continua mais fraca até o S2: o tom musical, de banda estreita.
- **VSD:** a sístole inteira (~0,05–0,37 s) preenchida por energia forte que **ultrapassa a linha de 170 Hz** e chega a ~300 Hz, com manchas espalhadas também acima: o sopro de banda larga. Não há um intervalo "silencioso" entre S1 e S2.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/50_analise__espectrogramas/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_como_a_stft_funciona.png`](01_como_a_stft_funciona.png) | Janelas deslizantes → colunas do espectrograma |
| [`02_compromisso_tempo_frequencia.png`](02_compromisso_tempo_frequencia.png) | Janelas de 13, 32 e 100 ms |
| [`03_saida_final.png`](03_saida_final.png) | A figura gerada pela função |
