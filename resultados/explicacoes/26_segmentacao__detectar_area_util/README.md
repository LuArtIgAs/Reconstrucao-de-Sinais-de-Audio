# `_detectar_area_util`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._detectar_area_util`
> **Etapa do pipeline:** Requisito 2, Etapa 1b (área útil + calibração de tempo e amplitude)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py). O passo a passo usa o painel **(a) Normal**, e os contraexemplos usam o **(c) VSD**, que é o pior caso. Todos os números foram medidos rodando o código.

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O que ela resolve: três perguntas](#2-o-que-ela-resolve-três-perguntas)
3. [A ideia central: projetar e procurar picos](#3-a-ideia-central-projetar-e-procurar-picos)
4. [Constantes usadas](#4-constantes-usadas)
5. [Código completo](#5-código-completo)
6. [Passo a passo com imagens](#6-passo-a-passo-com-imagens)
7. [Por que a máscara acromática é indispensável](#7-por-que-a-máscara-acromática-é-indispensável)
8. [Robustez: linhas que faltam](#8-robustez-linhas-que-faltam)
9. [Resultados nos 3 painéis](#9-resultados-nos-3-painéis)
10. [Quando a função falha (de propósito)](#10-quando-a-função-falha-de-propósito)
11. [Limitações](#11-limitações)
12. [Como regenerar as imagens](#12-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

```
Figure1.png ──► detectar_faixas_paineis ──► _detectar_area_util ──► roi_plot + calibração
                    (pasta 25)                 (você está aqui)          │
                                                                         ▼
                                                    _proeminencia_azul (27) … extração (35–36)
```

Em `segmentar()` (pasta 29), para cada painel recortado:

```python
painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
geo = self._detectar_area_util(painel_rgb)
ry0, ry1, x0, x1 = geo.bbox
roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()
```

---

## 2. O que ela resolve: três perguntas

O painel recortado ainda tem margem cinza, rótulos do eixo y, barra inferior com os tempos e borda. A função responde a três perguntas, e cada uma vira campos do retorno:

| Pergunta | Como responde | Campos devolvidos |
|---|---|---|
| **Onde** está o gráfico dentro do painel? | linhas brancas (topo/base) + eixos (esquerda/direita) | `bbox = (ry0, ry1, x0, x1)` |
| **Quantos segundos** vale cada pixel na horizontal? | espaçamento da grade vertical (cada intervalo = **50 ms**) | `dx_grade`, `n_intervalos`, `duracao_s` |
| **Quantos %** vale cada pixel na vertical, e onde fica o zero? | linhas horizontais de **+75 % a −75 %**, em passos de 25 % | `y_zero`, `px_por_100pct` |

A grade funciona como uma **régua impressa no próprio gráfico**. Não é preciso ler nenhum número dos eixos (não há OCR). Basta saber o que cada intervalo da grade vale.

**Retorno** (`GeometriaPlot`) para o painel (a):

```python
GeometriaPlot(bbox=(2, 226, 32, 699), y_zero=112.0, px_por_100pct=114.0,
              dx_grade=66.5, n_intervalos=10, duracao_s=0.5)
```

| Campo | Unidade | Referência | Quem usa depois |
|---|---|---|---|
| `bbox` | px | relativo ao **painel** | `segmentar` recorta `roi_plot` e converte para `bbox_plot` da figura |
| `y_zero` | px | relativo ao **topo do `roi_plot`** (`ry0`) | `extrair_curva_1d` (lado do zero) e `reamostrar_e_quantizar` (amplitude) |
| `px_por_100pct` | px por 100 % | — | `reamostrar_e_quantizar`: `(y_zero − y) / px_por_100pct` |
| `dx_grade` | px por 50 ms | — | só informativo (relatório JSON) |
| `n_intervalos` | — | — | multiplica `PASSO_GRADE_S` |
| `duracao_s` | s | — | eixo de tempo e número de amostras do `.wav` |

---

## 3. A ideia central: projetar e procurar picos

Toda a função repete **o mesmo truque três vezes**: transformar uma imagem 2D numa curva 1D, somando (ou tirando a mediana) ao longo de uma direção, e procurar nessa curva os trechos que passam de um limiar.

| Passo | Máscara 2D | Projeção | O que vira pico |
|---|---|---|---|
| Extensão vertical | painel em cinza | **mediana de cada linha** (`axis=1`) | linhas majoritariamente brancas |
| Grade vertical | pixels de grade | **fração por coluna** (`axis=0`) | colunas onde há uma linha vertical |
| Grade horizontal | pixels de grade | **fração por linha** (`axis=1`) | linhas onde há uma linha horizontal |

Depois de cada projeção, os índices acima do limiar são agrupados (`_agrupar_indices`, pasta 23), porque uma linha de grade tem 2–3 px de espessura. Então pega-se o centro de cada grupo (`_centros_dos_grupos`, pasta 24).

**A ordem importa.** Cada passo **restringe a região** do seguinte:

```
painel inteiro
   │  1. mediana por linha            → ry0, ry1   (tira a barra de tempos de baixo)
   ▼
linhas ry0..ry1, todas as colunas
   │  2. fração por coluna            → x0, x1, dx_grade   (tira a margem e os rótulos do eixo y)
   ▼
linhas ry0..ry1, colunas x0..x1
   │  3. fração por linha             → y_zero, px_por_100pct
   ▼
GeometriaPlot
```

Por exemplo, se a grade horizontal fosse medida na largura toda, a margem cinza da esquerda contaria como "pixel de grade" em toda linha e engordaria a fração de todas as linhas por igual. Restringindo a `[x0, x1]`, cada linha só é comparada com o que está **dentro** do gráfico.

---

## 4. Constantes usadas

| Constante | Valor | Papel |
|---|---|---|
| `LIMIAR_BRANCO` | 248 | mediana da linha acima disso = linha branca |
| `MARGEM_ESQ_MEDIANA`, `MARGEM_DIR_MEDIANA` | 40, 15 | colunas ignoradas no cálculo da mediana (rótulos e borda) |
| `LIMIAR_ACROMATICO` | 20 | `max(R,G,B) − min(R,G,B) < 20` = pixel sem cor |
| `LIMIAR_LINHA_GRADE` | 240 | pixel acromático com cinza < 240 = candidato a grade |
| `FRAC_PIXELS_GRADE` | 0,45 | coluna/linha com > 45 % de pixels de grade = linha de grade |
| `FOLGA_GRADE` | 2 | agrupa linhas de 1–3 px de espessura |
| `MARGEM_ESQ_GRADE_V`, `MARGEM_DIR_GRADE_V` | 15, 3 | descarta bordas do painel na grade vertical |
| `MARGEM_GRADE_H` | 5 | descarta topo/base na grade horizontal |
| `MIN_LINHAS_GRADE_H` | 4 | mínimo de linhas horizontais detectadas |
| `INTERVALOS_GRADE_H` | 6 | de +75 % a −75 % |
| `PCT_POR_INTERVALO_H` | 25 | cada intervalo vale 25 % |
| `PASSO_GRADE_S` | 0,050 s | cada intervalo vertical vale 50 ms |

Os valores vêm do estilo visual de `Figure1.png`, e não de uma teoria geral. Os de 50 ms e ±75 % estão impressos na própria figura (ticks `5.665, 5.715, …` e `75, 50, 25, …`).

---

## 5. Código completo

```python
def _detectar_area_util(self, painel_rgb) -> GeometriaPlot:
    rgb = self._garantir_rgb(painel_rgb)
    cinza = ManipuladorImagem.para_cinza(rgb)
    maior_canal = rgb.max(axis=2).astype(np.int16)
    menor_canal = rgb.min(axis=2).astype(np.int16)
    acromatico = (maior_canal - menor_canal) < LIMIAR_ACROMATICO

    # 1. Extensão vertical
    mediana_linha = np.median(cinza[:, MARGEM_ESQ_MEDIANA:-MARGEM_DIR_MEDIANA], axis=1)
    linhas_brancas = np.where(mediana_linha > LIMIAR_BRANCO)[0]
    ry0, ry1 = int(linhas_brancas[0]), int(linhas_brancas[-1])
    faixa_cinza = cinza[ry0 : ry1 + 1]
    faixa_acromatica = acromatico[ry0 : ry1 + 1]

    # 2. Grade vertical (inclui os eixos)
    eh_pixel_grade = faixa_acromatica & (faixa_cinza < LIMIAR_LINHA_GRADE)
    frac_grade_por_coluna = np.mean(eh_pixel_grade, axis=0)
    colunas_grade = np.where(frac_grade_por_coluna > FRAC_PIXELS_GRADE)[0]
    centros_v = self._centros_dos_grupos(
        self._agrupar_indices(colunas_grade, folga=FOLGA_GRADE),
        minimo=MARGEM_ESQ_GRADE_V, maximo=rgb.shape[1] - MARGEM_DIR_GRADE_V)
    x0, x1 = int(round(centros_v[0])), int(round(centros_v[-1]))
    dx_grade = float(np.median(np.diff(centros_v)))
    n_intervalos = int(round((centros_v[-1] - centros_v[0]) / dx_grade))
    duracao_s = n_intervalos * self.PASSO_GRADE_S

    # 3. Grade horizontal dentro de [x0, x1]
    plot_cinza = cinza[ry0 : ry1 + 1, x0 : x1 + 1]
    plot_acromatico = acromatico[ry0 : ry1 + 1, x0 : x1 + 1]
    eh_pixel_grade_h = plot_acromatico & (plot_cinza < LIMIAR_LINHA_GRADE)
    frac_grade_por_linha = np.mean(eh_pixel_grade_h, axis=1)
    linhas_grade = np.where(frac_grade_por_linha > FRAC_PIXELS_GRADE)[0]
    centros_h = self._centros_dos_grupos(
        self._agrupar_indices(linhas_grade, folga=FOLGA_GRADE),
        minimo=MARGEM_GRADE_H, maximo=plot_cinza.shape[0] - MARGEM_GRADE_H)

    passo_h = float(np.median(np.diff(centros_h)))
    n_passos_h = int(round((centros_h[-1] - centros_h[0]) / passo_h))
    if n_passos_h != INTERVALOS_GRADE_H:
        raise RuntimeError(...)

    y_zero = 0.5 * (centros_h[0] + centros_h[-1])
    px_por_25pct = (centros_h[-1] - centros_h[0]) / float(INTERVALOS_GRADE_H)
    px_por_100pct = (100.0 / PCT_POR_INTERVALO_H) * px_por_25pct
    return GeometriaPlot(...)
```

(Os outros `raise RuntimeError` foram omitidos aqui para encurtar. Estão listados na [seção 10](#10-quando-a-função-falha-de-propósito).)

---

## 6. Passo a passo com imagens

Todos os passos seguem o mesmo formato:

> **Objetivo** · **Entra / Sai** · **Código** · **Como funciona** · **Exemplo com pixels reais** · **Imagem** · **Cuidado**

Os exemplos usam o painel (a), em **coordenadas do painel**: `y` é a linha contada a partir do topo do painel (a linha 5 da figura), e `x` é a coluna da figura. O cinza é `0,299·R + 0,587·G + 0,114·B` (`ManipuladorImagem.para_cinza`).

| Passo | Pergunta | Entra | Sai |
|---|---|---|---|
| 0 | O que chega? | painel RGB 242 × 707 | — |
| 1 | Que pixels **não têm cor**? | painel RGB | `acromatico` (máscara 242 × 707) |
| 2 | Onde **começa e termina** a área branca? | cinza | `ry0 = 2`, `ry1 = 226` |
| 3 | Onde estão as **linhas verticais**? | cinza + `acromatico`, linhas `ry0..ry1` | `x0 = 32`, `x1 = 699`, `dx_grade = 66,5`, `n = 10`, `0,5 s` |
| 4 | Onde estão as **linhas horizontais**? | idem, só colunas `x0..x1` | `y_zero = 112`, `px_por_100pct = 114` |
| 5 | Como ler um ponto? | tudo acima | conversão pixel → (tempo, amplitude) |

---

### Passo 0: a entrada

**Objetivo:** entender o que a função recebe.

![Entrada](00_entrada_painel.png)

**Imagem:** [`00_entrada_painel.png`](00_entrada_painel.png)

O painel (a) como sai de `detectar_faixas_paineis`: **242 × 707 px**, com a largura inteira da figura. Além do gráfico, ele ainda carrega quatro coisas que precisam sair:

| O que sobra | Onde | Quem tira |
|---|---|---|
| uma faixa cinza de borda no topo | linhas 0–1 | passo 2 |
| a barra de tempos (`5.665 … 6.165`) | linhas 227–241 | passo 2 |
| a margem com os rótulos `75, 50, 25, …` | colunas 0–31 | passo 3 (eixo esquerdo) |
| a borda direita | colunas 701–706 | passo 3 (eixo direito) |

---

### Passo 1: a máscara acromática

**Objetivo:** marcar os pixels **sem cor** (branco, cinza, preto). Só eles podem ser grade.

**Entra:** painel RGB. **Sai:** `acromatico`, uma máscara booleana do mesmo tamanho.

```python
maior_canal = rgb.max(axis=2).astype(np.int16)
menor_canal = rgb.min(axis=2).astype(np.int16)
acromatico = (maior_canal - menor_canal) < LIMIAR_ACROMATICO   # 20
```

**Como funciona:** num cinza perfeito os três canais são iguais, e `max − min = 0`. Quanto mais "colorido" o pixel, maior a distância entre o canal mais forte e o mais fraco. O limiar 20 tolera pequenas variações de compressão.

**Exemplo com pixels reais:**

| Pixel (y, x) | O que é | RGB | max − min | acromático? | cinza | cinza < 240? | **pixel de grade?** |
|---|---|---|---|---|---|---|---|
| (50, 120) | fundo branco | (255, 255, 255) | 0 | sim | 255 | não | **não** |
| (50, 99) | linha de grade vertical | (214, 214, 214) | 0 | sim | 214 | sim | **sim** |
| (218, 48) | texto preto "Diaphragm…" | (31, 31, 31) | 0 | sim | 31 | sim | **sim** (mas é pouco, ver passo 3) |
| (109, 535) | curva azul escura | (6, 6, 172) | 166 | **não** | **25** | sim | **não** |
| (113, 512) | borda clara da curva | (207, 207, 238) | 31 | **não** | 210 | sim | **não** |

A linha da curva azul escura mostra por que a máscara existe. Em cinza, ela vale **25**, mais escura que qualquer linha de grade. Pelo brilho, seria o "melhor" pixel de grade da imagem. Só o teste de cor a exclui.

![Máscara acromática](01_mascara_acromatica.png)

**Imagem:** [`01_mascara_acromatica.png`](01_mascara_acromatica.png)

- **01a:** `max − min` por pixel. Escuro (≈ 0) em fundo, grade e texto preto. Claro na curva e nos rótulos azuis.
- **01b:** a máscara. Branco = sem cor. A curva e os rótulos azuis aparecem **pretos**, ou seja, excluídos.

**Cuidado:**
- **Por que `int16`:** em `uint8`, `3 − 5` dá `254`, porque a conta dá a volta. Aqui `max − min` nunca é negativo, mas a conversão evita a armadilha por princípio.
- **O que a máscara não faz:** ela não diz "isto é grade". Diz só "isto *pode* ser grade". O fundo branco e o texto preto também passam. Quem decide é a combinação com o brilho (passo 3) e com a contagem por coluna/linha.
- A [seção 7](#7-por-que-a-máscara-acromática-é-indispensável) mostra o que acontece sem a máscara.

---

### Passo 2: extensão vertical (`ry0`, `ry1`)

**Objetivo:** achar a **primeira e a última linha** da área branca do gráfico, cortando a borda de cima e a barra de tempos de baixo.

**Entra:** o painel em cinza. **Sai:** `ry0 = 2`, `ry1 = 226`.

```python
mediana_linha = np.median(cinza[:, 40:-15], axis=1)   # 1 número por linha
linhas_brancas = np.where(mediana_linha > 248)[0]
ry0, ry1 = linhas_brancas[0], linhas_brancas[-1]
```

**Como funciona:**
1. Ignora as 40 primeiras colunas (margem com os rótulos do eixo y) e as 15 últimas (borda direita). Elas não são brancas em nenhuma linha e atrapalhariam.
2. Para cada linha, calcula a **mediana** dos pixels restantes. A pergunta que isso responde é: *"mais da metade desta linha é branca?"*
3. Fica com as linhas cuja mediana passa de 248 e guarda **só a primeira e a última**.

**Exemplo com linhas reais:**

| Linha y | O que é | Mediana | > 248? |
|---|---|---|---|
| 0 | borda cinza do painel | 173 | não |
| 1 | borda (transição) | 223 | não |
| **2** | **1ª linha do gráfico** | **249** | **sim → `ry0`** |
| 3 | gráfico (fundo) | 255 | sim |
| 29 | linha de grade +75 % | 229 | **não** |
| 114 | linha de 0 % (coberta pela curva) | 162 | **não** |
| **226** | **última linha do gráfico** | **249** | **sim → `ry1`** |
| 227 | início da barra de tempos | 224 | não |
| 235 | barra de tempos (texto) | 240 | não |

As linhas 29 e 114 ficam **dentro** do gráfico e mesmo assim são reprovadas, porque uma linha de grade horizontal cobre a linha inteira. Isso **não abre buraco** na área útil: o código só usa `linhas_brancas[0]` e `linhas_brancas[-1]`, e o que fica entre elas é incluído automaticamente.

![Extensão vertical](02_extensao_vertical.png)

**Imagem:** [`02_extensao_vertical.png`](02_extensao_vertical.png)

- **02a:** em vermelho, as colunas ignoradas. Em verde, a faixa encontrada, **y = 2 … 226**.
- **02b:** a mediana de cada linha (preto) e o limiar 248 (laranja). Repare nos "dentes" para a esquerda nas linhas de grade horizontais, e na queda brusca na barra de tempos, embaixo.

**Cuidado:**
- **Por que mediana e não média:** a regra da mediana é "mais da metade é branca", e não depende de quão escuros são os outros pixels. Com a média, só 179 das 225 linhas do gráfico passariam. Neste painel `ry0` e `ry1` ainda sairiam iguais, mas uma linha de grade colada na borda de cima ou de baixo bastaria para encolher a área.
- **Por que o limiar é tão alto (248):** a barra de tempos tem mediana ≈ 240 (fundo cinza-claro). Um limiar como 230 a deixaria passar, e `ry1` iria até a linha 241.

---

### Passo 3: grade vertical → eixos e tempo

**Objetivo:** achar as linhas verticais da grade. A primeira e a última são os **eixos** (`x0`, `x1`), e o espaçamento entre elas dá a **escala de tempo**.

**Entra:** cinza e `acromatico`, só nas linhas `ry0..ry1`. **Sai:** `x0 = 32`, `x1 = 699`, `dx_grade = 66,5`, `n_intervalos = 10`, `duracao_s = 0,5`.

```python
eh_pixel_grade = faixa_acromatica & (faixa_cinza < 240)        # 225 × 707
frac_grade_por_coluna = np.mean(eh_pixel_grade, axis=0)        # 707 números
colunas_grade = np.where(frac_grade_por_coluna > 0.45)[0]
centros_v = _centros_dos_grupos(_agrupar_indices(colunas_grade, folga=2), 15, 707 - 3)
```

**Como funciona, em 4 sub-passos:**

**3a. Marcar pixels de grade.** É pixel de grade quem é **sem cor E escuro** (< 240). A curva azul sai pelo primeiro teste e o fundo branco, pelo segundo.

**3b. Contar por coluna.** Para cada coluna, a fração das 225 linhas que são pixel de grade. Uma linha vertical de grade atravessa o gráfico de cima a baixo e dá ≈ 1,0. Uma coluna comum só tem pixels de grade onde cruza as 6–7 linhas horizontais, e fica em ≈ 0,09.

**3c. Agrupar.** Uma linha de grade tem 1–3 px de largura. As colunas vizinhas acima de 0,45 viram **um grupo**, e cada grupo vira **um número** (a média).

![Zoom numa linha de grade](08_zoom_linha_de_grade.png)

**Imagem:** [`08_zoom_linha_de_grade.png`](08_zoom_linha_de_grade.png)

- **08a:** os pixels em volta de x = 98. A linha de grade tem **2 px** (239 e 214). Os de 252, ao lado, são anti-aliasing e não passam no `< 240`.
- **08b:** a fração por coluna. Só as colunas 98 e 99 chegam a 0,99. As outras ficam em 0,09 (os cruzamentos com as linhas horizontais).
- **08c:** `[98, 99]` → um grupo → centro **98,5**.

**3d. Descartar bordas e medir.** Centros a menos de 15 px da borda esquerda ou de 3 px da direita são bordas do painel, e não grade. Sobram 11 centros:

```
centros_v = [32.0, 98.5, 166.0, 232.0, 299.5, 365.5, 432.5, 498.5, 566.0, 632.5, 699.0]
              ▲ eixo esquerdo = x0                                          eixo direito = x1 ▲
np.diff   = [66.5, 67.5, 66.0, 67.5, 66.0, 67.0, 66.0, 67.5, 66.5, 66.5]
dx_grade     = mediana(diff)               = 66.5 px      (= 50 ms)
n_intervalos = round((699 − 32) / 66.5)    = round(10.03) = 10
duracao_s    = 10 × 0.050                  = 0.5 s
```

![Grade vertical](03_grade_vertical.png)

**Imagem:** [`03_grade_vertical.png`](03_grade_vertical.png)

- **03a:** a máscara `eh_pixel_grade`. Só a grade, os eixos e o texto preto aparecem, e **a curva sumiu**.
- **03c:** a fração por coluna. Onze picos passam do limiar laranja.
- **03b:** os 11 centros sobre o painel. Em vermelho, os eixos.

**Cuidado:**
- **O texto preto "Diaphragm mode; Normalized"** passa no teste de pixel (passo 1), mas é uma linha de texto baixa. Fora das linhas de grade, a coluna com mais pixels de grade chega a só 0,19, longe de 0,45.
- **O `round` é a parte importante.** A duração é um número **inteiro** de intervalos vezes 50 ms. O erro de medida do `dx_grade` (66,5 em vez de 66,7) não contamina o resultado.
- **Por que mediana nos `diff`:** os espaçamentos variam entre 66 e 67,5 px porque a figura foi rasterizada, e uma linha pode sumir sob a curva. A mediana ignora as duas coisas ([seção 8](#8-robustez-linhas-que-faltam)).
- **Por que só as linhas `ry0..ry1`:** é uma precaução. Em `Figure1.png`, incluir a barra de tempos não muda nada (os mesmos 11 centros, e a coluna comum mais "cheia" vai de 0,187 para 0,194). Mas o denominador passa a ser o gráfico, e não o painel. Assim o limiar de 45 % significa "45 % da altura do gráfico", qualquer que seja o tamanho da barra embaixo.

---

### Passo 4: grade horizontal → zero e escala de amplitude

**Objetivo:** achar as linhas de +75 % a −75 % e, com elas, **onde fica o zero** e **quantos pixels valem 100 %**.

**Entra:** cinza e `acromatico`, já recortados em `ry0..ry1` × `x0..x1` (225 × 668). **Sai:** `y_zero = 112,0` e `px_por_100pct = 114,0`, ambos relativos ao topo do `roi_plot`.

```python
eh_pixel_grade_h = plot_acromatico & (plot_cinza < 240)
frac_grade_por_linha = np.mean(eh_pixel_grade_h, axis=1)       # 225 números
linhas_grade = np.where(frac_grade_por_linha > 0.45)[0]
centros_h = _centros_dos_grupos(_agrupar_indices(linhas_grade, 2), 5, 225 - 5)
```

**Como funciona:** é o passo 3 girado 90°, com contagem **por linha** em vez de por coluna. A busca agora fica só dentro de `[x0, x1]`, então a margem esquerda, que é escura em todas as linhas, não entra mais.

**Exemplo com linhas reais** (`y` relativo ao `roi_plot`):

| Linha y | O que é | Fração | > 0,45? |
|---|---|---|---|
| 25 | fundo | 0,04 | não |
| **26, 27** | **linha +75 %** | **0,99** | **sim → centro 26,5** |
| 28 | fundo | 0,03 | não |
| 112 | linha de 0 % | 0,30 | não |
| 113 | linha de 0 % | **0,41** | **não** (por pouco) |
| **197, 198** | **linha −75 %** | **1,00** | **sim → centro 197,5** |

**A linha de 0 % não é encontrada.** A curva azul passa **em cima** dela em quase toda a largura. Na linha 114 do painel, os pixels são `(154, 154, 221)`, uma mistura de cinza com azul que deixa de ser acromática. Sobram 6 centros:

```
centros_h     = [26.5, 55.5, 83.5, 140.5, 169.5, 197.5]
                 +75%  +50%  +25%  (0%?)  −25%  −50%  −75%
passo_h       = mediana(diff) = mediana([29, 28, 57, 29, 28]) = 29
n_passos_h    = round((197.5 − 26.5) / 29) = round(5.9) = 6     ✓ as extremas são ±75 %
y_zero        = (26.5 + 197.5) / 2                       = 112.0
px_por_25pct  = (197.5 − 26.5) / 6                       = 28.5
px_por_100pct = 4 × 28.5                                 = 114.0
```

O "57" no `diff` é o buraco deixado pelo 0 % que faltou. A mediana o ignora.

![Grade horizontal](04_grade_horizontal.png)

**Imagem:** [`04_grade_horizontal.png`](04_grade_horizontal.png)

- **04b:** a fração por linha. Seis picos passam de 0,45, e o do meio (0 %) fica logo abaixo.
- **04a:** os 6 centros (verde) e o `y_zero` calculado (vermelho tracejado), que cai **exatamente** sobre a linha de 0 % que não foi detectada.

**Cuidado:**
- **O zero não é medido diretamente:** ele é o **ponto médio das extremas**. As linhas ±75 % quase nunca são cobertas pela curva, e por isso são a referência mais confiável. No painel (b) a linha de 0 % é encontrada (fração 0,47), e o resultado é o mesmo.
- **Só as extremas entram na escala:** as linhas intermediárias servem para medir `passo_h` e para conferir que as extremas estão a 6 intervalos uma da outra.
- **Por que a verificação `n_passos_h == 6` é obrigatória:** se a −75 % sumisse, a última linha seria −50 % (169,5). A função dividiria 143 px por 6 e obteria 23,8 px por 25 % em vez de 28,5. A escala sairia uns 17 % errada e o `y_zero` ficaria deslocado 14 px, tudo sem aviso. Com a verificação, `n_passos_h` dá 5 e a função lança `RuntimeError`.

---

### Passo 5: o resultado e como ler um ponto

**Objetivo:** ver as duas réguas juntas e como o resto do pipeline as usa.

![Calibração](05_calibracao_resultado.png)

**Imagem:** [`05_calibracao_resultado.png`](05_calibracao_resultado.png)

- **Régua vertical (vermelho):** 171 px entre +75 % e −75 % = 150 % → **100 % = 114 px**.
- **Régua horizontal (azul):** 66,5 px entre linhas verticais = 50 ms → **10 intervalos = 0,5 s**.

Com o `roi_plot` recortado (668 × 225), um ponto da curva na coluna `x` e na linha `y` vira (em `reamostrar_e_quantizar`, pasta 36):

```
amplitude = (y_zero − y) / px_por_100pct       = (112 − y) / 114        (1.0 = 100 %)
tempo     = x / (largura − 1) · duracao_s      = x / 667 · 0,5 s
```

**Exemplo:** o pico de S2 está em `(y = 5, x = 510)`:
- amplitude = (112 − 5) / 114 = **+0,939** (93,9 %, acima da linha +75 %, como se vê na figura);
- tempo = 510 / 667 · 0,5 = **0,382 s** após o início, ou seja, 5,665 + 0,382 = **6,047 s** na escala do artigo.

**Cuidado:**
- **O `y` cresce para baixo.** Por isso é `y_zero − y`: um pixel **acima** do zero (y menor) dá amplitude positiva.
- **O tempo usa a largura, não o `dx_grade`.** `np.linspace(0, duracao_s, largura)` põe a coluna 0 (eixo esquerdo) em 0 s e a última (eixo direito) em 0,5 s. O `dx_grade` só serviu para contar os intervalos.

---

## 7. Por que a máscara acromática é indispensável

O teste de grade é `acromático E cinza < 240`. E se fosse só `cinza < 240`?

![Sem máscara acromática](06_sem_mascara_acromatica.png)

**Imagem:** [`06_sem_mascara_acromatica.png`](06_sem_mascara_acromatica.png), painel (c) VSD

- **06b:** a curva vermelha é a fração por coluna **sem** a máscara. Nos trechos de sopro, a curva azul escura (cinza < 240) cobre de cima a baixo muitas colunas e chega a 100 %. Seis colunas passam do limiar sem ser grade.
- **06a:** resultado: **16 "linhas verticais"** (6 falsas, em vermelho). Com elas, `dx_grade = 52,5`, `n_intervalos = 13` e `duracao_s = 0,65 s`, **30 % a mais** que o real. O áudio inteiro sairia esticado.
- Com a máscara (curva preta em 06b), a curva azul não conta e só a grade passa: `dx = 66,5`, `n = 10`, `0,5 s` ✓.

No painel (a) o efeito é menor (14 linhas, 3 falsas, e a mediana ainda acerta `n = 10`), mas o painel (c) mostra que, sem a máscara, a função depende da sorte.

---

## 8. Robustez: linhas que faltam

As medianas tornam a função tolerante a linhas de grade escondidas pela curva:

![Linha perdida](07_robustez_linha_perdida.png)

**Imagem:** [`07_robustez_linha_perdida.png`](07_robustez_linha_perdida.png)

- **Painel (c) VSD, vertical (imagem 07):** o sopro denso cobre a linha de grade perto de x ≈ 362, e são detectados **10 centros em vez de 11**. Um dos `diff` vale 134 (o dobro, em vermelho). A **mediana** continua 66,5 e `n_intervalos = round((695 − 29) / 66,5) = 10` ✓. Com a **média** (74,0), daria `round(666 / 74) = 9` intervalos e 0,45 s ✗.
- **Painel (a), horizontal:** a linha de 0 % não é detectada (6 de 7). O `y_zero` vem das extremas e não é afetado.
- **Painel (b) Still, horizontal:** a curva é baixa e todas as **7** linhas são detectadas. O resultado é o mesmo, porque só as extremas entram na conta.

Em resumo: uma linha **interna** perdida nunca muda o resultado. Uma linha **extrema** perdida (eixo ou ±75 %) muda, e por isso essas são verificadas.

---

## 9. Resultados nos 3 painéis

| Painel | bbox (rel. ao painel) | `y_zero` | `px_por_100pct` | `dx_grade` | linhas V / H | intervalos | duração |
|---|---|---|---|---|---|---|---|
| (a) Normal | (2, 226, 32, 699) | 112,00 | 114,00 | 66,50 | 11 / 6 | 10 | 0,5 s |
| (b) Still | (2, 209, 32, 698) | 103,75 | 105,67 | 66,75 | 11 / 7 | 10 | 0,5 s |
| (c) VSD | (0, 208, 29, 695) | 104,25 | 105,67 | 66,50 | 10 / 6 | 10 | 0,5 s |

O painel (a) é um pouco mais alto (escala de 114 px contra 105,67) e seu eixo esquerdo fica 3 px mais à direita que o do (c). Por isso a calibração é feita **por painel**, e nunca reaproveitada.

A duração de 0,5 s nos três bate com o intervalo impresso em cada eixo (`5.665 → 6.165`, `1.345 → 1.845`, `1.085 → 1.585`). É uma checagem independente de que a grade foi lida certo.

---

## 10. Quando a função falha (de propósito)

Todas as falhas são `RuntimeError` com mensagem específica, e nenhuma devolve valores "chutados":

| Condição | Mensagem | Por que parar é melhor |
|---|---|---|
| nenhuma linha com mediana > 248 | "Não foi possível localizar o fundo branco…" | sem `ry0/ry1` não há onde procurar a grade |
| menos de 2 linhas verticais | "Não foi possível detectar as linhas verticais…" | sem dois eixos não há `x0/x1` nem `dx` |
| menos de 4 linhas horizontais | "Linhas horizontais de grade insuficientes…" | a mediana de `diff` não seria confiável |
| extremas não somam 6 intervalos | "Esperados 6 intervalos verticais (+75% a −75%)…" | a escala de amplitude sairia errada **sem aviso** |

Essas exceções sobem por `segmentar()` (pasta 29) e interrompem o pipeline antes de gerar um `.wav` com escala errada.

---

## 11. Limitações

1. **Assume o estilo da figura:** fundo branco, grade cinza acromática, grade horizontal de ±75 % em passos de 25 % e 50 ms por intervalo vertical. Outra figura exigiria outras constantes.
2. **As linhas extremas (±75 %) precisam ser detectadas.** Se a curva cobrisse uma delas em mais de 55 % da largura, a verificação dos 6 intervalos falharia (com erro explícito).
3. **Os eixos precisam ser a primeira e a última linha vertical.** Uma linha escura extra fora dos eixos, mas além das margens de 15/3 px, mudaria `x0`/`x1`. Um eixo coberto pela curva faria o mesmo, e esse caso **não** é verificado.
4. **Não há verificação cruzada do tempo.** `n_intervalos` sai da grade, e um erro de ±1 intervalo mudaria a duração em 50 ms sem aviso. A seção 9 mostra que isso não ocorre em `Figure1.png`.

---

## 12. Como regenerar as imagens

```bash
python resultados/explicacoes/26_segmentacao__detectar_area_util/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`00_entrada_painel.png`](00_entrada_painel.png) | Painel (a) recortado |
| [`01_mascara_acromatica.png`](01_mascara_acromatica.png) | max − min e máscara de pixels sem cor |
| [`02_extensao_vertical.png`](02_extensao_vertical.png) | Colunas ignoradas, mediana por linha, `ry0..ry1` |
| [`03_grade_vertical.png`](03_grade_vertical.png) | Pixels de grade, fração por coluna, eixos |
| [`04_grade_horizontal.png`](04_grade_horizontal.png) | Linhas ±75 %…, `y_zero` |
| [`05_calibracao_resultado.png`](05_calibracao_resultado.png) | Réguas de amplitude e tempo |
| [`06_sem_mascara_acromatica.png`](06_sem_mascara_acromatica.png) | Contraexemplo: grade sem a máscara, painel (c) |
| [`07_robustez_linha_perdida.png`](07_robustez_linha_perdida.png) | Linha vertical perdida no (c); mediana × média |
| [`08_zoom_linha_de_grade.png`](08_zoom_linha_de_grade.png) | Zoom: pixels → fração por coluna → centro da linha |
