# `extrair_curva_1d`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.extrair_curva_1d`
> **Etapa do pipeline:** Requisito 2, **Etapa 3b**: transforma a imagem da curva numa série 1D y(x)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), painel (a) Normal. Todos os números foram medidos rodando o código.

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O problema: o traço tem espessura](#2-o-problema-o-traço-tem-espessura)
3. [A estratégia em quatro passos](#3-a-estratégia-em-quatro-passos)
4. [Código completo](#4-código-completo)
5. [Passo a passo com imagens](#5-passo-a-passo-com-imagens)
6. [Efeito do refinamento nos 3 painéis](#6-efeito-do-refinamento-nos-3-painéis)
7. [Limitações](#7-limitações)
8. [Como regenerar as imagens](#8-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

```
mapa_curva_limpa ─► filtrar_estrutura ─► mapa_suavizado ─┐
mascara_curva ───────────────────────────────────────────┼─► extrair_curva_1d ─► y(x) ─► reamostrar_e_quantizar
y_zero ──────────────────────────────────────────────────┘     (você está aqui)            (pasta 36)
```

| Entra | O que é | Para quê |
|---|---|---|
| `mapa_suavizado` | intensidade azul após o Gaussiano 3×3 (pasta 30), float | **pesos** do centroide |
| `roi.mascara_curva` | onde está a curva (booleana), sem textos | **topo e base** de cada coluna, espessura, aderência |
| `roi.y_zero` | linha de 0 % (pasta 26) | saber de que lado do zero cada coluna está |

| Sai | O que é |
|---|---|
| `y_refinado` | **uma altura por coluna** (668 valores no painel (a)), em pixels, com 0 no topo |
| `colunas_interpoladas` | colunas sem curva que foram preenchidas (no painel (a): `[0, 667]`, os eixos) |
| `taxa_aderencia` | fração das colunas em que o ponto cai sobre a curva (painel (a): 100 %) |

---

## 2. O problema: o traço tem espessura

Para virar áudio, a curva precisa ser **uma altura por coluna**: y(x). Mas o traço desenhado tem espessura, e numa coluna a curva ocupa **vários pixels**. Qual deles é "o" valor?

| Situação | Pixels da curva na coluna | Exemplo real | O que o centro dá |
|---|---|---|---|
| **Trecho calmo** (traço quase horizontal) | 2–3 | x = 50: linhas 111 a 113 | 112,2. Perfeito. |
| **Pico agudo** (traço quase vertical) | dezenas | x = 175: linhas 26 a 61 | 43,0, **17 px abaixo do topo** |

No pico, a caneta subiu e desceu quase na vertical **dentro da mesma coluna**. O "centro" fica no meio do segmento vertical, e não na ponta. Se nada for feito, todo pico agudo sai **achatado**. No painel (a), o S2 sairia com +73,5 % em vez dos ~+90 % desenhados.

---

## 3. A estratégia em quatro passos

| Passo | Pergunta | Faz | Sai |
|---|---|---|---|
| 1 | Onde está a curva em cada coluna? | centroide ponderado + topo + base | `y_centroide`, `y_topo`, `y_base` |
| 2 | E onde a curva some? | interpolação linear (pasta 31) | as 3 séries sem `NaN` |
| 3 | Onde o centroide achatou um pico? | testes de **espessura + extremo + lado do zero** | `y_refinado` |
| 4 | O resultado cai em cima da curva? | conta acertos (pasta 34) | `taxa_aderencia` |

A ideia é **usar o centroide em quase todo lugar**, porque ele é suave e preciso em trechos calmos, e **corrigir só onde ele comprovadamente falha**: nas pontas dos picos e vales agudos. No painel (a), isso é 35 de 668 colunas.

---

## 4. Código completo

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

## 5. Passo a passo com imagens

Todos os passos seguem o mesmo formato:

> **Objetivo** · **Entra / Sai** · **Código** · **Como funciona** · **Exemplo real** · **Imagem** · **Cuidado**

**Convenção:** `y` é a linha da imagem, com **0 no topo e crescendo para baixo**. Por isso, um **pico** do sinal (para cima) é um **mínimo de y**, e um **vale** é um **máximo de y**. Essa inversão aparece em todo o passo 3.

---

### Passo 1: centroide, topo e base de cada coluna

**Objetivo:** reduzir cada coluna a três números: onde a curva **começa** (topo), onde **termina** (base) e onde está seu **centro de massa** (centroide).

**Entra:** `mascara_curva` (onde) e `mapa_suavizado` (quanto). **Sai:** `y_topo`, `y_base` e `y_centroide`, com 668 valores cada (`NaN` onde não há curva).

```python
linhas_da_curva = np.where(roi.mascara_curva[:, x])[0]
y_topo[x], y_base[x] = linhas_da_curva[0], linhas_da_curva[-1]
pesos = np.maximum(mapa_suavizado[topo - 1 : base + 2, x], 0.0)
y_centroide[x] = Σ (y · peso) / Σ peso
```

$$y_{centroide}(x) = \frac{\sum_y y \cdot w(y)}{\sum_y w(y)}, \qquad w(y) = \max(0,\ \text{mapa\_suavizado}[y, x]),\quad y \in [\text{topo}-1,\ \text{base}+1]$$

**Como funciona:**
- **Topo e base** vêm da **máscara**: o primeiro e o último pixel da curva na coluna. São inteiros.
- **O centroide** vem da **intensidade**: é uma média das alturas, em que cada linha pesa o quanto é azul. As bordas anti-aliasing do traço, mais claras, pesam menos que o miolo. Assim o resultado cai entre pixels (por exemplo, 112,18), com precisão abaixo de 1 px.

**Exemplo real:**

| Coluna | Situação | topo | base | extensão | centroide |
|---|---|---|---|---|---|
| x = 50 | trecho calmo | 111 | 113 | 2 px | **112,18** (o meio, como esperado) |
| x = 175 | ponta do S1 | 26 | 61 | 35 px | **43,02** (17 px abaixo do topo) |

![Centroide de uma coluna](01_centroide_de_uma_coluna.png)

**Imagem:** [`01_centroide_de_uma_coluna.png`](01_centroide_de_uma_coluna.png)

- **01a:** o mapa suavizado em volta de x = 175. A linha ciano é a coluna analisada, e o traço sobe quase na vertical.
- **01b:** o peso de cada linha dentro da janela. O centroide (vermelho) cai no meio do segmento entre topo (verde) e base (azul).

![Topo, base, centroide](02_topo_base_centroide.png)

**Imagem:** [`02_topo_base_centroide.png`](02_topo_base_centroide.png)

As três séries ao longo do S1: verde = topo, azul = base, vermelho = centroide. Nos trechos calmos as três praticamente coincidem. Nos picos, **topo e base se afastam** e o centroide fica no meio: não alcança o topo nos picos nem a base nos vales.

#### Por que a janela `[topo − 1, base + 1]`?

O centroide não usa a coluna inteira, só a faixa entre o topo e a base da máscara, com 1 px de folga. A folga existe porque o Gaussiano espalha intensidade 1 px para fora do traço. A restrição tem outro motivo, que **não é óbvio**: o Gaussiano 3×3 também **mistura colunas vizinhas**.

![Por que a janela](07_por_que_a_janela.png)

**Imagem:** [`07_por_que_a_janela.png`](07_por_que_a_janela.png), ponta do S2 (x = 510)

- **07a:** na máscara, a coluna 510 tem traço só em y = 5–59. A vizinha 509 é o **flanco íngreme** do pico e vai de y = 13 até 185.
- **07b:** depois do Gaussiano, a coluna 510 "herda" um pouco da 509 em toda essa altura. **30 % do peso** da coluna 510 está fora do traço dela.
- **Sem a janela**, o centroide cairia de **30,9 para 54,7** (24 px abaixo), puxado por pixels que pertencem a outra coluna. No painel (a), **64 colunas** mudariam mais de 1 px, quase todas nos picos, justamente onde a precisão importa.

**Cuidado:**
- **`np.maximum(…, 0)`:** o Gaussiano usado é positivo, mas a garantia evita pesos negativos se o filtro mudar.
- **`EPS_PESO_CENTROIDE = 1e-9`:** uma coluna com máscara mas sem intensidade fica `NaN` e é tratada como lacuna no passo 2.
- **`fim_janela = base + 2`:** o `+ 2` é `+ 1` de folga mais `+ 1` porque o fim do *slice* é exclusivo.

---

### Passo 2: preencher colunas sem curva

**Objetivo:** garantir um valor em **toda** coluna, inclusive onde a curva foi coberta (por exemplo, por uma barra preta) ou não existe.

**Entra:** as três séries com `NaN`. **Sai:** as três séries completas e `colunas_interpoladas`.

```python
colunas_interpoladas = np.where(np.isnan(y_centroide))[0]
y_centroide = self._interpolar_lacunas(y_centroide)     # idem para y_topo e y_base
```

**Como funciona:** cada `NaN` vira uma reta entre o último valor válido à esquerda e o primeiro à direita (`np.interp`, pasta 31). Nas pontas da série, repete-se o valor vizinho.

**Exemplo real:** nos painéis (a) e (b), só as colunas das pontas (`[0, 667]` e `[0, 666]`), que caem exatamente sobre os eixos. No (c), nenhuma.

**Cuidado:**
- **As três séries são interpoladas**, e não só o centroide. O passo 3 compara topo e base com os vizinhos, e um `NaN` quebraria a detecção de extremos.
- `colunas_interpoladas` é guardada antes do preenchimento e vai para o relatório como métrica de qualidade.

---

### Passo 3: refinar picos e vales

**Objetivo:** nas colunas em que o centroide achatou uma ponta, **empurrar o ponto até a ponta do traço**. Nas outras, não mexer.

**Entra:** as três séries, `meia_espessura` (pasta 32) e `y_zero`. **Sai:** `y_refinado`.

**Como funciona:** cada coluna passa por uma sequência de testes, e só é alterada se passar em todos:

```
coluna x
  │
  ├─ 1. o traço está esticado na vertical?   base − topo > 2·meia_espessura + 2   (= 4 px)
  │       não → fica o centroide                      (trecho calmo ou inclinação suave)
  │
  ├─ 2. é pico?  mínimo local do centroide  OU  (mínimo local do topo  E  centroide acima do zero)
  │      é vale? máximo local do centroide  OU  (máximo local da base  E  centroide abaixo do zero)
  │       nenhum dos dois → fica o centroide          (flanco: subida ou descida no meio)
  │
  ├─ 3. é pico E vale ao mesmo tempo?
  │       sim → fica o centroide                      (ambíguo)
  │
  └─ pico → y = min(centroide, topo + meia_espessura)    (sobe até a ponta)
     vale → y = max(centroide, base − meia_espessura)    (desce até o fundo)
```

Os extremos locais são marcados por `_extremos_plato` (pasta 33), que trata **platôs** (valores iguais seguidos, como `[26, 26]`) como um único extremo.

**Exemplo real: quatro colunas, quatro destinos**

![Quatro colunas típicas](06_quatro_colunas_tipicas.png)

**Imagem:** [`06_quatro_colunas_tipicas.png`](06_quatro_colunas_tipicas.png)

`meia_espessura` = 1 px no painel (a), então o limiar de extensão é 2·1 + 2 = **4 px**.

| Coluna | topo / base | extensão | teste 1 | extremo? | destino | centroide → refinado |
|---|---|---|---|---|---|---|
| x = 50 (calmo) | 111 / 113 | 2 | ✗ | — | fica | 112,2 → 112,2 |
| x = 172 (flanco) | 49 / 129 | 80 | ✓ | nenhum | fica | 89,1 → 89,1 |
| x = 174 (ponta do S1) | 26 / 70 | 44 | ✓ | **mín. do topo** (platô 26, 26), acima do zero | **pico** | 45,5 → **27,0** |
| x = 170 (fundo antes do S1) | 103 / 149 | 46 | ✓ | **máx. da base** (platô 149, 149), abaixo do zero | **vale** | 131,0 → **148,0** |

A coluna 172 é a lição mais importante: o traço é **enorme** (80 px), mas é só a caneta **subindo**, e o valor certo ali é mesmo o do meio. A espessura sozinha não basta: é preciso também ser um extremo.

![Refinamento](03_refinamento_de_picos.png)

**Imagem:** [`03_refinamento_de_picos.png`](03_refinamento_de_picos.png)

**03a (S1) e 03b (S2):** amarelo = centroide puro, vermelho = `y_refinado`, círculos brancos = colunas alteradas. Os círculos aparecem **só nas pontas**, e os flancos ficam intocados.

#### Por que testar o topo e a base, e não só o centroide?

Na coluna **174**, o centroide (45,5) **não** é mínimo local, porque o da coluna 175 (43,0) é menor. Pelo centroide, só a 175 seria refinada. Mas o **topo** das duas é 26: a ponta desenhada ocupa **duas colunas**, e `_extremos_plato` marca o platô inteiro. Testar o topo faz as duas colunas da ponta subirem até 27, em vez de uma subir e a vizinha ficar 18 px abaixo (um "dente" no pico).

#### Por que "do lado certo do zero"?

Um mínimo local do **topo** também acontece na **borda interna de um vale**: quando a curva desce e volta, o topo do traço naquela coluna pode formar um pequeno mínimo. Se isso contasse como pico, o ponto seria puxado **para cima, dentro de um vale**. A condição exige que um "pico pelo topo" esteja **acima** do zero, e um "vale pela base", **abaixo**.

Exemplo real: na coluna **206**, a base (112) é máximo local, mas o centroide (108,7) está **acima** do zero (112). Sem a condição, ela viraria "vale" e desceria para 111. Com a condição, fica em 108,7. O efeito sem a condição seria pequeno no painel (a) (3 colunas), mas maior no VSD (16 colunas), onde as oscilações cruzam o zero o tempo todo.

#### Por que `topo + meia_espessura`, e não o próprio topo?

O topo é a **borda de cima** do traço, e o valor que o desenhista quis marcar é o **centro** da linha na ponta. Com uma linha de ~3 px (meia espessura = 1), o centro da ponta fica 1 px abaixo da borda. Usar só o topo exageraria todo pico em 1 px.

**Cuidado:**
- **O `min`/`max` só deixa o ponto se mover para fora** (para a ponta). Se o centroide já estivesse mais perto da ponta que `topo + meia_espessura`, ele ficaria. Em `Figure1.png` isso nunca acontece (0 colunas nos 3 painéis): é uma garantia de segurança, e não algo que muda o resultado aqui.
- **Colunas ambíguas** (pico e vale ao mesmo tempo) ficariam com o centroide. Também nunca ocorrem em `Figure1.png`.
- **As colunas 0 e `largura − 1` nunca são refinadas** (`range(1, largura − 1)`), porque não têm vizinho dos dois lados para definir um extremo.

---

### Passo 4: aderência

**Objetivo:** medir se o resultado ficou **em cima** da curva desenhada.

**Entra:** `mascara_curva` e `y_refinado`. **Sai:** `taxa_aderencia` (0 a 1).

```python
acertos = colunas em que mascara_curva[round(y_refinado[x]), x] é True
taxa = acertos / colunas com curva
```

![Resultado](04_resultado.png)

**Imagem:** [`04_resultado.png`](04_resultado.png)

A curva `y_refinado` (vermelho) sobre o `roi_plot` inteiro do painel (a). `colunas_interpoladas = [0, 667]` e **aderência = 100 %**.

**Cuidado: a aderência não mede o achatamento.** O **centroide puro também tem 100 %** nos três painéis: o meio de um segmento vertical **é** um pixel da curva. A métrica detecta erros grosseiros (um ponto fora do traço, como numa interpolação ruim ou num texto confundido com curva), mas não diz se o pico foi alcançado. Para isso, compare as amplitudes da [seção 6](#6-efeito-do-refinamento-nos-3-painéis) ou a imagem 05.

### O ganho nos picos

![Ganho nos picos](05_ganho_nos_picos.png)

**Imagem:** [`05_ganho_nos_picos.png`](05_ganho_nos_picos.png)

`y_zero − y` (pixels acima do zero) com e sem refinamento, no S1. Fora dos picos as curvas coincidem. **Nas pontas, o refinado vai mais longe**, recuperando a amplitude que o centroide achatava.

---

## 6. Efeito do refinamento nos 3 painéis

Quantas colunas passam em cada teste:

| Painel | `meia_espessura` | esticadas (teste 1) | picos | vales | ambíguas | **refinadas** |
|---|---|---|---|---|---|---|
| (a) Normal | 1 | 114 | 20 | 15 | 0 | **35 de 668** |
| (b) Still | 1 | 195 | 23 | 35 | 0 | **58 de 667** |
| (c) VSD | 1 | 452 | 123 | 123 | 0 | **246 de 667** |

Das colunas esticadas, só ~30–55 % são extremos. O resto são flancos, como a coluna 172, que ficam com o centroide.

Amplitude máxima e mínima (% do fundo de escala, antes de remover o DC):

| Painel | Pico (centroide) | Pico (refinado) | Vale (centroide) | Vale (refinado) |
|---|---|---|---|---|
| (a) Normal | +73,5 % | **+93,0 %** | −50,6 % | **−72,8 %** |
| (b) Still | +41,7 % | **+43,3 %** | −46,3 % | **−54,2 %** |
| (c) VSD | +49,4 % | **+87,3 %** | −56,1 % | **−85,9 %** |

- No **Normal**, o S2 chega a ~+90 % na figura original. Sem o refinamento, sairia com +73,5 %.
- No **VSD**, com oscilações rápidas e densas, mais de um terço das colunas é ponta de pico ou vale, e o ganho é enorme (de ~50 % para ~87 %).
- No **Still**, os picos são mais "redondos" (menos verticais) e o ganho é pequeno.

---

## 7. Limitações

1. **Uma altura por coluna.** Se a curva original tivesse dois traços na mesma coluna (por exemplo, voltando para trás), só um valor seria registrado. Num gráfico de sinal no tempo isso não acontece.
2. **O refinamento depende de extremos locais.** Uma ponta larga e plana em que nem o centroide, nem o topo, nem a base formem um extremo não seria detectada.
3. **Só a ponta é corrigida.** As colunas do flanco **logo ao lado** da ponta continuam com o centroide. Se o pico desenhado tiver 3 colunas e só 2 forem extremos, a terceira fica um pouco abaixo.
4. **`meia_espessura` é uma só para o painel inteiro.** Se a espessura do traço variasse muito ao longo da curva, o limiar de 4 px e o deslocamento de 1 px seriam aproximados.
5. **A aderência não valida o refinamento** (ver passo 4).

---

## 8. Como regenerar as imagens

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
| [`06_quatro_colunas_tipicas.png`](06_quatro_colunas_tipicas.png) | Calmo, flanco, pico e vale: a decisão em cada um |
| [`07_por_que_a_janela.png`](07_por_que_a_janela.png) | Sem a janela, a coluna vizinha puxa o centroide 24 px |
