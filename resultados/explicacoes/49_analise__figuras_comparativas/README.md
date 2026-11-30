# Figuras comparativas: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, métodos `salvar_visao_geral_segmentacao`, `salvar_comparativo_formas_onda`, `salvar_analise_espectral` e `_salvar_comparativo_fft`
> **Etapa do pipeline:** relatório do Requisito 2 (`resultados/requisito2/figuras_relatorio/01` a `03`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

As quatro funções estão juntas porque fazem a mesma coisa: **desenham os três sinais lado a lado** para comparação. (O espectrograma, `_salvar_espectrogramas`, tem pasta própria, a 50, porque envolve a STFT.)

---

## 1. `salvar_visao_geral_segmentacao`

```python
def salvar_visao_geral_segmentacao(self, imagem_rgb, resultados, caminho):
    fig, ax = plt.subplots(figsize=(7.5, 9.2), constrained_layout=True)
    ax.imshow(imagem_rgb)
    for res in resultados:
        y0, y1, x0, x1 = res.roi.bbox_plot
        cor = self._cor(res.roi.nome)
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=cor, lw=2.2))
        ax.text(x0 + 6, y0 + 16, f"{res.roi.rotulo} [{x1 - x0 + 1}×{y1 - y0 + 1} px | {res.roi.duracao_s:.3f} s]", ...)
    ...
```

![Visão geral](01_visao_geral_segmentacao.png)

**Imagem:** [`01_visao_geral_segmentacao.png`](01_visao_geral_segmentacao.png)

A `Figure1.png` original com as três áreas úteis detectadas (usando `bbox_plot`, já em coordenadas da figura; pasta 29), cada uma com rótulo, tamanho em pixels e duração. A legenda inferior fica de fora, como esperado.

---

## 2. `salvar_comparativo_formas_onda`

```python
for ax, res in zip(axes, resultados):
    t0, t1 = self._janela_sistole(res)
    ax.axvspan(t0, t1, color=cor, alpha=0.09, ...)                # janela sistólica
    ax.plot(res.t_audio, res.sinal_5khz_fisico * 100.0, color=cor)
    ax.set_ylim(-100, 100)
```

![Formas de onda](02_comparativo_formas_onda.png)

**Imagem:** [`02_comparativo_formas_onda.png`](02_comparativo_formas_onda.png)

Os três sinais reconstruídos em **escala física comum** (−100% a +100%, eixo x compartilhado), com a janela sistólica sombreada. Como é o `sinal_5khz_fisico`, e não o PCM normalizado, as amplitudes são **comparáveis**: o Still é visivelmente mais baixo que os outros dois. Os títulos trazem o trecho original em segundos e a faixa de amplitude.

---

## 3. `salvar_analise_espectral` e `_salvar_comparativo_fft`

```python
def salvar_analise_espectral(self, resultados, caminho_fft, caminho_spec):
    self._salvar_comparativo_fft(resultados, caminho_fft)
    self._salvar_espectrogramas(resultados, caminho_spec)      # pasta 50
```

`salvar_analise_espectral` é só um atalho que gera as duas figuras espectrais.

```python
def _salvar_comparativo_fft(self, resultados, caminho):
    for ax in (ax_ciclo, ax_sistole):
        ax.axvspan(*BANDA_STILL, ...)     # 90–170 Hz
        ax.axvspan(*BANDA_VSD, ...)       # 170–500 Hz
    for res in resultados:
        ax_ciclo.plot(*self._espectro_fft(res.sinal_5khz_fisico, res.fs), ...)
        ax_sistole.plot(*self._espectro_fft(self._recortar_sistole(res), res.fs), ...)
```

![FFT](03_comparativo_fft.png)

**Imagem:** [`03_comparativo_fft.png`](03_comparativo_fft.png)

Esquerda: espectro do ciclo completo; direita: só da sístole. As faixas de fundo marcam as bandas do artigo. As bandas são desenhadas **antes** das curvas para ficarem atrás delas.

O painel da sístole é o mais informativo: o **Still** tem um pico estreito dentro da faixa verde e o **VSD** espalha energia pela faixa vermelha. A curva do Normal mal aparece, porque a sístole dele é quase silêncio.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/49_analise__figuras_comparativas/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_visao_geral_segmentacao.png`](01_visao_geral_segmentacao.png) | ROIs sobre a figura original |
| [`02_comparativo_formas_onda.png`](02_comparativo_formas_onda.png) | Formas de onda com a sístole sombreada |
| [`03_comparativo_fft.png`](03_comparativo_fft.png) | FFT ciclo × sístole |
