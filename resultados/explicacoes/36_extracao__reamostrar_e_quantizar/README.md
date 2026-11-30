# `reamostrar_e_quantizar`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.reamostrar_e_quantizar`
> **Etapa do pipeline:** Requisito 2, **Etapa 4**: pixels → amplitude física → 5 kHz → PCM 16 bits
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), painel (a)

---

## Sumário

1. [O que faz](#1-o-que-faz)
2. [Código completo](#2-código-completo)
3. [Passo a passo com imagens](#3-passo-a-passo-com-imagens)
4. [As quatro saídas](#4-as-quatro-saídas)
5. [Como regenerar as imagens](#5-como-regenerar-as-imagens)

---

## 1. O que faz

Recebe y(x) em **pixels** (668 valores, um por coluna) e entrega:
- o sinal em **escala física** (fração de 100% do gráfico), sem nível DC;
- o mesmo sinal **reamostrado a 5000 Hz** (2500 amostras em 0,5 s);
- a versão **quantizada em PCM int16**, pronta para o `.wav`.

---

## 2. Código completo

```python
def reamostrar_e_quantizar(self, roi, y_extraido):
    largura = len(y_extraido)

    # 1. Pixels -> amplitude
    sinal_fisico = (roi.y_zero - y_extraido) / roi.px_por_100pct
    sinal_fisico = sinal_fisico - float(np.mean(sinal_fisico))

    # 2. Eixos de tempo
    t_pixels = np.linspace(0.0, roi.duracao_s, largura, endpoint=True)
    n_amostras = int(round(roi.duracao_s * self.fs))
    t_audio = np.linspace(0.0, roi.duracao_s, n_amostras, endpoint=False)

    # 3. PCHIP
    interpolador = PchipInterpolator(t_pixels, sinal_fisico)
    sinal_5k_fisico = interpolador(t_audio)
    sinal_5k_fisico = sinal_5k_fisico - float(np.mean(sinal_5k_fisico))

    # 4. Normalização e quantização
    pico = float(np.max(np.abs(sinal_5k_fisico)))
    if pico < EPS_PICO_NULO:
        sinal_5k_norm = np.zeros_like(sinal_5k_fisico)
    else:
        sinal_5k_norm = self.ganho_pico * (sinal_5k_fisico / pico)
    pcm_int16 = np.clip(np.round(sinal_5k_norm * PCM16_MAX), -32768, 32767).astype(np.int16)
    return sinal_fisico, t_audio, sinal_5k_fisico, pcm_int16
```

---

## 3. Passo a passo com imagens

### Passo 1: pixels → amplitude

$$s(x) = \frac{y_{zero} - y(x)}{px\_por\_100pct}$$

![Pixels para amplitude](01_pixels_para_amplitude.png)

**Imagem:** [`01_pixels_para_amplitude.png`](01_pixels_para_amplitude.png)

- **01a:** a entrada, em pixels. O eixo está invertido (como na imagem); a linha verde é `y_zero = 112`.
- **01b:** depois da conversão. **`y_zero − y`** inverte o eixo (na imagem, y cresce para baixo; no sinal, positivo é para cima) e põe o zero no lugar certo. Dividir por `px_por_100pct = 114` converte para fração de 100%. O título mostra a média: −0,049% no painel (a), quase zero.
- **01c:** **remoção do DC** (`− média`). Garante um sinal centrado em zero: um deslocamento de calibração de 1 px viraria um nível constante, inaudível mas indesejável num `.wav`.

A divisão usa a escala **do painel** (114 no (a), 105,67 no (b) e (c)), então **+50% num gráfico vale +50% no outro**: os três sinais ficam comparáveis.

### Passo 2: os eixos de tempo

- **`t_pixels`:** 668 instantes de 0 a 0,5 s **incluindo as duas pontas** (`endpoint=True`), porque a primeira e a última coluna estão sobre os eixos, em t = 0 e t = 0,5. Δt = 0,5 / 667 = **0,750 ms**.
- **`t_audio`:** 2500 instantes de 0 a 0,5 s **sem repetir o final** (`endpoint=False`), Δt = 1 / 5000 = **0,2 ms**. É a convenção de áudio digital: a amostra n acontece em n / fs.

### Passo 3: reamostragem com PCHIP

![Reamostragem](02_reamostragem.png)

**Imagem:** [`02_reamostragem.png`](02_reamostragem.png)

Zoom em 125–140 ms (o pico maior do S1): os pontos pretos são as amostras por pixel (a cada 0,75 ms) e a linha vermelha são as amostras de áudio (a cada 0,2 ms), ~3,75 amostras de áudio por pixel.

Repare nos **topos planos**, por exemplo em 130,4–131,2 ms: duas amostras de pixel com o mesmo valor (≈ +75%). O PCHIP liga as duas com uma **reta horizontal**, sem inventar um pico mais alto entre elas.

![PCHIP vs spline](03_pchip_vs_spline.png)

**Imagem:** [`03_pchip_vs_spline.png`](03_pchip_vs_spline.png)

**Por que PCHIP e não spline cúbico:** num degrau, o spline cúbico **ultrapassa** os dados (*overshoot*, laranja), criando oscilações que não existem. O PCHIP (*Piecewise Cubic Hermite Interpolating Polynomial*) escolhe as derivadas de modo a **preservar a monotonicidade**: entre dois pontos crescentes a curva só cresce, e entre dois iguais fica plana. Nas transições abruptas de S1/S2 isso evita picos artificiais e o "efeito Gibbs" que adicionaria frequências espúrias.

Depois da interpolação, o DC é removido **de novo**: a média do sinal reamostrado pode diferir levemente da média por pixel, porque a densidade de amostras é diferente.

### Passo 4: normalização e quantização

![Normalização e quantização](04_normalizacao_e_quantizacao.png)

**Imagem:** [`04_normalizacao_e_quantizacao.png`](04_normalizacao_e_quantizacao.png)

- **04a:** `sinal_5k_fisico`, ainda em % (pico |x| = 93,0% no Normal).
- **04b:** `pcm_int16`. O sinal é dividido pelo próprio pico e multiplicado por `ganho_pico = 0,95` e por 32767. O maior pico vira **±31129** (= 0,95 × 32767; tracejado). No painel (a): min = −24346, max = 31129.

**Por que 0,95 e não 1,0:** deixa ~5% de folga (*headroom*). Com 1,0, qualquer arredondamento ou processamento posterior poderia estourar 32767 e causar *clipping*.

**Consequência:** cada `.wav` é normalizado **individualmente**. Os três arquivos têm o mesmo volume de pico, embora o Still tenha amplitude real bem menor (54% contra 93%). Para comparar amplitudes **reais** existe o `sinal_5k_fisico`, usado nas métricas.

![Quantização zoom](05_quantizacao_zoom.png)

**Imagem:** [`05_quantizacao_zoom.png`](05_quantizacao_zoom.png)

`np.round` leva cada valor contínuo ao inteiro mais próximo (erro máximo 0,5 de 32767, ≈ 0,0015%). O `np.clip(−32768, 32767)` é uma garantia: com o ganho de 0,95 ele nunca chega a agir.

---

## 4. As quatro saídas

| Saída | Tamanho | Unidade | Usada em |
|---|---|---|---|
| `sinal_fisico` | 668 | fração de 100% | `SinalReconstruido.sinal_percentual`, faixa de amplitude nas métricas |
| `t_audio` | 2500 | s | gráficos |
| `sinal_5k_fisico` | 2500 | fração de 100% | **todas as métricas espectrais** e figuras comparativas |
| `pcm_int16` | 2500 | inteiro 16 bits | `.wav` |

---

## 5. Como regenerar as imagens

```bash
python resultados/explicacoes/36_extracao__reamostrar_e_quantizar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_pixels_para_amplitude.png`](01_pixels_para_amplitude.png) | y → % → sem DC |
| [`02_reamostragem.png`](02_reamostragem.png) | Pixels (0,75 ms) → 5 kHz (0,2 ms) |
| [`03_pchip_vs_spline.png`](03_pchip_vs_spline.png) | Overshoot do spline × PCHIP |
| [`04_normalizacao_e_quantizacao.png`](04_normalizacao_e_quantizacao.png) | % físico → PCM com pico em 0,95 |
| [`05_quantizacao_zoom.png`](05_quantizacao_zoom.png) | Arredondamento para inteiros |
