# `extrair_curva_1d`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.extrair_curva_1d`
> **Etapa do pipeline:** Requisito 2, **Etapa 3b**: transforma a imagem da curva numa série 1D y(x)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), painel (a). Os números foram medidos.

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O problema](#2-o-problema)
3. [Código completo](#3-código-completo)
4. [Passo a passo com imagens](#4-passo-a-passo-com-imagens)
5. [Efeito do refinamento nos 3 painéis](#5-efeito-do-refinamento-nos-3-painéis)
6. [Limitações](#6-limitações)
7. [Como regenerar as imagens](#7-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

```
mapa_curva_limpa ─► filtrar_estrutura ─► mapa_suavizado ─┐
mascara_curva ───────────────────────────────────────────┼─► extrair_curva_1d ─► y(x) ─► reamostrar_e_quantizar
y_zero ──────────────────────────────────────────────────┘     (você está aqui)
```

---

## 2. O problema

Para virar áudio, a curva precisa ser **uma altura por coluna**: y(x). Mas o traço tem **espessura**: numa coluna, a curva ocupa vários pixels. Qual deles é "o" valor?

- **Trecho calmo:** o traço é quase horizontal e ocupa ~3 px. Basta pegar o **centro** (centroide).
- **Pico agudo (S1, S2):** o traço sobe e desce quase na vertical, e numa mesma coluna ocupa **dezenas de pixels**. O centroide cai **no meio** desse segmento vertical, bem abaixo do topo, e o pico **achata**.

A função resolve o primeiro caso com um **centroide ponderado** e o segundo com um **refinamento** que empurra o ponto para a borda externa do traço nas colunas de pico/vale.

---

## 3. Código completo

```python
def extrair_curva_1d(self, roi, mapa_suavizado):
    altura, largura = mapa_suavizado.shape
    indices_linha = np.arange(altura, dtype=np.float64)
    y_centroide = np.full(largura, np.nan)
    y_topo = np.full(largura, np.nan)
    y_base = np.full(largura, np.nan)

    # 1. Centroide, topo e base por coluna
    for x in range(largura):
        linhas_da_curva = np.where(roi.mascara_curva[:, x])[0]
        if len(linhas_da_curva) == 0:
            continue
        primeira_linha, ultima_linha = int(linhas_da_curva[0]), int(linhas_da_curva[-1])
        y_topo[x], y_base[x] = float(primeira_linha), float(ultima_linha)
        inicio_janela = max(0, primeira_linha - 1)
        fim_janela = min(altura, ultima_linha + 2)
        pesos = np.maximum(mapa_suavizado[inicio_janela:fim_janela, x], 0.0)
        soma_pesos = float(pesos.sum())
        if soma_pesos > EPS_PESO_CENTROIDE:
            y_centroide[x] = np.dot(indices_linha[inicio_janela:fim_janela], pesos) / soma_pesos

    # 2. Oclusões
    colunas_interpoladas = np.where(np.isnan(y_centroide))[0]
    y_centroide = self._interpolar_lacunas(y_centroide)
    y_topo = self._interpolar_lacunas(y_topo)
    y_base = self._interpolar_lacunas(y_base)

    # 3. Refinamento de picos e vales
    meia_espessura = self._estimar_meia_espessura(roi.mascara_curva)
    minimo_centroide, maximo_centroide = self._extremos_plato(y_centroide)
    minimo_topo, _ = self._extremos_plato(y_topo)
    _, maximo_base = self._extremos_plato(y_base)

    y_refinado = y_centroide.copy()
    for x in range(1, largura - 1):
        extensao_vertical = y_base[x] - y_topo[x]
        if extensao_vertical <= 2.0 * meia_espessura + 2.0:
            continue
        acima_do_zero = y_centroide[x] < roi.y_zero
        abaixo_do_zero = y_centroide[x] > roi.y_zero
        eh_pico = bool(minimo_centroide[x] or (minimo_topo[x] and acima_do_zero))
        eh_vale = bool(maximo_centroide[x] or (maximo_base[x] and abaixo_do_zero))
        if eh_pico and not eh_vale:
            y_refinado[x] = min(y_centroide[x], y_topo[x] + meia_espessura)
        elif eh_vale and not eh_pico:
            y_refinado[x] = max(y_centroide[x], y_base[x] - meia_espessura)

    # 4. Aderência
    taxa_aderencia = self._taxa_aderencia(roi.mascara_curva, y_refinado)
    return y_refinado, colunas_interpoladas, taxa_aderencia
```

Funções auxiliares: `_interpolar_lacunas` (pasta 31), `_estimar_meia_espessura` (32), `_extremos_plato` (33) e `_taxa_aderencia` (34).

---

## 4. Passo a passo com imagens

### Passo 1: centroide ponderado de uma coluna

$$y_{centroide}(x) = \frac{\sum_y y \cdot w(y)}{\sum_y w(y)}, \qquad w(y) = \max(0,\ \text{mapa\_suavizado}[y, x])$$

![Centroide de uma coluna](01_centroide_de_uma_coluna.png)

**Imagem:** [`01_centroide_de_uma_coluna.png`](01_centroide_de_uma_coluna.png)

Coluna **x = 175**, na subida do maior pico do S1:
- **01a:** o mapa suavizado em volta; a linha ciano é a coluna analisada. O traço sobe quase na vertical.
- **01b:** os pesos (intensidade suavizada) de cada linha, dentro da janela `[topo − 1, base + 1]`:
  - **topo = 26**, **base = 61**: o traço ocupa **35 px** nesta coluna;
  - **centroide = 43,02**: bem no meio do segmento.

O ponto mais alto da curva nesta coluna é o topo (26), mas o centroide diz 43. Se nada fosse feito, o pico seria registrado ~17 px (~15%) mais baixo. É o problema que o passo 3 corrige.

**Detalhes do passo 1:**
- **Janela restrita** (`primeira − 1` a `última + 1`): o Gaussiano espalha intensidade 1 px para fora da máscara, e a janela inclui essa folga. Mas impede que **outro trecho** da curva na mesma coluna (por exemplo, a descida de uma oscilação vizinha) puxe o centroide.
- **`np.maximum(…, 0)`:** garante pesos não negativos.
- **`EPS_PESO_CENTROIDE = 1e-9`:** coluna sem intensidade fica `NaN`.

### Passo 2: as três séries

![Topo, base, centroide](02_topo_base_centroide.png)

**Imagem:** [`02_topo_base_centroide.png`](02_topo_base_centroide.png)

Zoom no S1, com as três séries sobre a imagem:
- **verde (`y_topo`):** o primeiro pixel da curva em cada coluna;
- **azul (`y_base`):** o último;
- **vermelho (`y_centroide`):** o centro ponderado.

Nos trechos calmos as três praticamente coincidem (traço de ~3 px). Nos picos, **topo e base se afastam** e o centroide fica no meio: nos picos ele não chega ao topo e nos vales não chega à base.

Depois, as três passam por `_interpolar_lacunas` (pasta 31). No painel (a), só as colunas 0 e 667 (sobre os eixos).

### Passo 3: refinamento de picos e vales

![Refinamento](03_refinamento_de_picos.png)

**Imagem:** [`03_refinamento_de_picos.png`](03_refinamento_de_picos.png)

**03a (S1) e 03b (S2):** amarelo = centroide puro, vermelho = `y_refinado`, círculos brancos = colunas alteradas.

Uma coluna só é refinada se **passar em três testes**:

1. **Traço esticado na vertical:** `base − topo > 2 · meia_espessura + 2`. Com `meia_espessura = 1`, isso significa mais de 4 px. Trechos calmos (~3 px) **nunca** são mexidos.
2. **É um pico ou um vale:**
   - pico = mínimo local do **centroide**, **ou** mínimo local do **topo** *com o centroide acima do zero*;
   - vale = máximo local do centroide, ou máximo local da **base** com o centroide abaixo do zero.

   (Lembre: em y de imagem, **pico do sinal = mínimo de y**.) A condição "do lado certo do zero" evita confundir a **borda interna** de um vale (o topo de um traço que desce) com um pico.
3. **Não é ambígua:** se a coluna parece pico **e** vale ao mesmo tempo, não mexe.

Passando nos testes:

```python
pico:  y_refinado = min(y_centroide, y_topo + meia_espessura)   # sobe até o centro do traço na ponta
vale:  y_refinado = max(y_centroide, y_base - meia_espessura)   # desce até o centro do traço no fundo
```

O `min`/`max` garante que o ponto **só se move para fora**: se o centroide já estiver mais perto da ponta, fica onde está. Somar `meia_espessura` ao topo coloca o ponto no **centro** do traço na ponta, não na borda externa.

Na imagem: no pico maior do S1 (x = 174–175) o centroide para em ~y = 45, e o refinado sobe até ~y = 27, quase o topo desenhado. No S2, o vale em x ≈ 506 desce de ~y = 165 para ~y = 195.

### Passo 4: resultado e aderência

![Resultado](04_resultado.png)

**Imagem:** [`04_resultado.png`](04_resultado.png)

A curva `y_refinado` (vermelho) sobre o `roi_plot` inteiro do painel (a). Ela segue o traço em todos os picos. `colunas_interpoladas = [0, 667]` e **aderência = 100%** (pasta 34).

### O ganho nos picos

![Ganho nos picos](05_ganho_nos_picos.png)

**Imagem:** [`05_ganho_nos_picos.png`](05_ganho_nos_picos.png)

`y_zero − y` (pixels acima do zero) com e sem refinamento, no S1. Fora dos picos as curvas coincidem; **nos picos o refinado vai mais longe**, recuperando a amplitude que o centroide achatava.

---

## 5. Efeito do refinamento nos 3 painéis

Amplitude máxima/mínima (% do fundo de escala, antes de remover o DC):

| Painel | Colunas refinadas | Pico (centroide) | Pico (refinado) | Vale (centroide) | Vale (refinado) |
|---|---|---|---|---|---|
| (a) Normal | 35 de 668 | +73,5% | **+93,0%** | −50,6% | **−72,8%** |
| (b) Still | 58 de 667 | +41,7% | **+43,3%** | −46,3% | **−54,2%** |
| (c) VSD | 246 de 667 | +49,4% | **+87,3%** | −56,1% | **−85,9%** |

- No **Normal**, o S2 chega a ~+90% na figura original; sem o refinamento sairia com +73,5%.
- No **VSD**, com oscilações rápidas e densas, quase **um terço das colunas** são picos/vales agudos e o ganho é enorme (de ~50% para ~87%).
- No **Still**, os picos são mais "redondos" (menos verticais) e o ganho é pequeno.

---

## 6. Limitações

1. **Uma altura por coluna:** se a curva original tivesse dois traços na mesma coluna (por exemplo, voltando para trás), só um valor seria registrado. Em um gráfico de sinal no tempo isso não acontece.
2. **Refinamento depende dos extremos locais:** um pico muito largo e plano, com o centroide sem extremo, pode não ser detectado. Por isso o teste usa também o topo/base.
3. **Colunas ambíguas** (pico e vale ao mesmo tempo) ficam com o centroide.

---

## 7. Como regenerar as imagens

```bash
python resultados/explicacoes/35_extracao__extrair_curva_1d/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_centroide_de_uma_coluna.png`](01_centroide_de_uma_coluna.png) | Pesos, topo, base e centroide em x = 175 |
| [`02_topo_base_centroide.png`](02_topo_base_centroide.png) | As três séries no S1 |
| [`03_refinamento_de_picos.png`](03_refinamento_de_picos.png) | Centroide × refinado em S1 e S2 |
| [`04_resultado.png`](04_resultado.png) | y(x) final sobre o painel |
| [`05_ganho_nos_picos.png`](05_ganho_nos_picos.png) | Amplitude com e sem refinamento |
