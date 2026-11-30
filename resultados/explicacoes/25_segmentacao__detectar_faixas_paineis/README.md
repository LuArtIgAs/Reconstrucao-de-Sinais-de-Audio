# `detectar_faixas_paineis`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos.detectar_faixas_paineis`
> **Etapa do pipeline:** Requisito 2, Etapa 1a (encontrar os 3 painéis da `Figure1.png`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py) com as constantes e o método reais do projeto. Os números citados aqui foram **medidos** na `Figure1.png`.

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O problema que ela resolve](#2-o-problema-que-ela-resolve)
3. [A ideia central (em uma frase)](#3-a-ideia-central-em-uma-frase)
4. [Constantes usadas](#4-constantes-usadas)
5. [Código completo](#5-código-completo)
6. [Passo a passo com imagens](#6-passo-a-passo-com-imagens)
   - [Passo 0: a entrada](#passo-0-a-entrada)
   - [Passo 1: converter para cinza](#passo-1-converter-para-cinza)
   - [Passo 2: máscara de "não branco"](#passo-2-máscara-de-não-branco)
   - [Passo 3: achar a coluna da margem (`x_ini`)](#passo-3-achar-a-coluna-da-margem-x_ini)
   - [Passo 4: recortar a faixa da margem](#passo-4-recortar-a-faixa-da-margem)
   - [Passo 5: perfil vertical da faixa](#passo-5-perfil-vertical-da-faixa)
   - [Passo 6: agrupar linhas e filtrar por altura](#passo-6-agrupar-linhas-e-filtrar-por-altura)
   - [Passo 7: validar e devolver](#passo-7-validar-e-devolver)
7. [Visão geral em uma imagem](#7-visão-geral-em-uma-imagem)
8. [Detalhe: como `_agrupar_indices` funciona](#8-detalhe-como-_agrupar_indices-funciona)
9. [Por que essa estratégia e não outra](#9-por-que-essa-estratégia-e-não-outra)
10. [Limitações e pontos frágeis](#10-limitações-e-pontos-frágeis)
11. [Como regenerar as imagens](#11-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

```
Figure1.png ──► detectar_faixas_paineis ──► _detectar_area_util ──► roi_plot
                ^^^^^^^^^^^^^^^^^^^^^^^                               │
                    (você está aqui)                                  ▼
          mapa_curva_limpa ◄── _remover_textos_e_ruidos ◄── _proeminencia_azul
```

É a **primeira** operação de `SegmentadorGraficos.segmentar()`:

```python
rgb = self._garantir_rgb(imagem_rgb)
paineis = self.detectar_faixas_paineis(rgb)          # ← aqui
for (y0_painel, y1_painel), (...) in zip(paineis, self.ESPEC_SUBGRAFICOS):
    painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
    geo = self._detectar_area_util(painel_rgb)
    ...
```

Ou seja: tudo o que vem depois (calibração da grade, isolamento da curva azul, reconstrução do áudio) trabalha **sobre os recortes que esta função define**. Se ela errar, todo o resto erra.

---

## 2. O problema que ela resolve

A `Figure1.png` tem três gráficos empilhados, **(a) Normal**, **(b) Still** e **(c) VSD**, mais rótulos "(a)", "(b)", "(c)" entre eles e uma legenda no rodapé. O código precisa saber **em que linhas (eixo y) começa e termina cada painel**, sem coordenadas fixas escritas à mão.

- **Entrada:** a figura inteira, matriz `(H, W, 3)` uint8. Aqui, `H = 867`, `W = 707`.
- **Saída:** lista com exatamente 3 tuplas `(y_inicio, y_fim)`, de cima para baixo.

Resultado real na `Figure1.png`:

```python
[(5, 246), (277, 502), (533, 756)]
```

> ⚠️ A função **só corta na vertical**. Cada tupla descreve uma fatia horizontal que ocupa **a largura toda** da figura. Achar a área útil do gráfico dentro dessa fatia (sem margem, eixos e ticks) é tarefa de `_detectar_area_util`.

---

## 3. A ideia central (em uma frase)

> **Cada painel tem uma margem cinza clara à esquerda. Olhando só uma tira estreita dessa margem de cima para baixo, vemos "cinza, branco, cinza, branco, cinza", e cada trecho cinza é um painel.**

O algoritmo tem duas metades. As duas usam o mesmo critério de cor (pixel com cinza **< 248** é "não branco") e cada uma reduz a imagem 2D a um perfil 1D.

#### Metade 1, horizontal: achar a coluna da margem (Passos 3 e 4)

| | |
|---|---|
| **Pergunta** | Em que coluna `x` começa a margem cinza? |
| **Entrada** | A imagem inteira em cinza, `H × W` (867 × 707). |
| **Projeção** | Para cada coluna, a **fração** de pixels não brancos (média ao longo das linhas, `axis=0`). Resultado: vetor de `W` valores entre 0 e 1. |
| **Critério** | Coluna "de margem" = fração **> 0,55**. Vale `x_ini` = a **primeira** coluna (mais à esquerda) que cumpre o critério. |
| **Saída** | Uma tira de 16 colunas, `[x_ini, x_ini + 16)`. Na `Figure1.png`: `x_ini = 11`, tira `[11, 27)`. |
| **Por que funciona** | A margem cobre ~80% da altura da figura (só falta nos espaços entre painéis e na legenda), então passa folgado de 0,55. O fundo branco à esquerda fica perto de 0. Linhas de grade e a borda direita também passam de 0,55, mas aparecem **depois**, e a regra "pegar a primeira" as descarta. |
| **Falha** | Nenhuma coluna passa de 0,55 → `RuntimeError` (margem não encontrada). |

#### Metade 2, vertical: separar painéis de espaços (Passos 5 a 7)

| | |
|---|---|
| **Pergunta** | Em quais linhas `y` a tira é cinza (painel) e em quais é branca (espaço entre painéis)? |
| **Entrada** | Só a tira `cinza[:, 11:27]`, `H × 16`. |
| **Projeção** | Para cada linha, a **média de intensidade** dos 16 pixels (`axis=1`). Resultado: vetor de `H` valores entre 0 e 255. |
| **Critério por linha** | Linha de painel = média **< 248**. Dentro de um painel a média fica em ~240 (ou menos, onde os números do eixo invadem a tira). Entre painéis sobe para 255. |
| **Agrupamento** | As linhas de painel são agrupadas em blocos contínuos. Uma lacuna de **até 5 px** não quebra o bloco. Uma lacuna **maior que 5 px** começa um bloco novo. Os espaços entre painéis têm ~30 px. |
| **Filtro** | Só ficam blocos com **≥ 120 linhas**. Isso descarta a legenda do rodapé (17 px). |
| **Saída** | Lista de `(y_inicio, y_fim)`, ambos **inclusivos**, de cima para baixo. Na `Figure1.png`: `[(5, 246), (277, 502), (533, 756)]`. |
| **Falha** | Número de blocos aceitos ≠ 3 → `RuntimeError` com os blocos encontrados. |

> **Por que uma metade depende da outra:** a Metade 2 só funciona numa tira onde "cinza" significa "margem". Se ela olhasse a largura toda, a curva, a grade e os rótulos "(a)", "(b)", "(c)" escureceriam também as linhas *entre* os painéis. A Metade 1 existe para escolher essa tira de forma automática, sem coordenada fixa.

---

## 4. Constantes usadas

Definidas no topo de `src/segmentacao.py`:

| Constante | Valor | Significado |
|---|---|---|
| `LIMIAR_BRANCO` | `248.0` | Pixel com cinza **≥ 248** é considerado branco. A margem (240) fica abaixo, o fundo (255) fica acima. |
| `FRAC_COLUNA_MARGEM` | `0.55` | Uma coluna só é "margem" se **mais de 55%** dos seus pixels forem não brancos. |
| `LARGURA_FAIXA_MARGEM` | `16` | Largura, em pixels, da tira analisada a partir de `x_ini`. |
| `FOLGA_LINHAS_PAINEL` | `5` | Lacuna máxima (px) entre linhas não brancas para elas ainda pertencerem ao mesmo painel. |
| `ALTURA_MIN_PAINEL` | `120` | Grupos com menos de 120 linhas são descartados (legenda, ruído). |
| `NUM_PAINEIS_ESPERADOS` | `3` | Quantidade obrigatória de painéis no resultado. |

---

## 5. Código completo

```python
def detectar_faixas_paineis(self, imagem_rgb: np.ndarray) -> list[tuple[int, int]]:
    cinza = ManipuladorImagem.para_cinza(self._garantir_rgb(imagem_rgb))

    # 1. Coluna onde começa a margem cinza: primeira coluna majoritariamente não branca.
    frac_nao_branco_por_coluna = np.mean(cinza < LIMIAR_BRANCO, axis=0)
    colunas_margem = np.where(frac_nao_branco_por_coluna > FRAC_COLUNA_MARGEM)[0]
    if len(colunas_margem) == 0:
        raise RuntimeError("Não foi possível localizar a margem esquerda dos painéis.")
    x_ini = int(colunas_margem[0])
    x_fim = min(cinza.shape[1], x_ini + LARGURA_FAIXA_MARGEM)

    # 2. Nessa faixa, linhas não brancas consecutivas formam um painel.
    faixa_esquerda = cinza[:, x_ini:x_fim].mean(axis=1)
    linhas_painel = np.where(faixa_esquerda < LIMIAR_BRANCO)[0]
    grupos = self._agrupar_indices(linhas_painel, folga=FOLGA_LINHAS_PAINEL)

    # 3. Blocos baixos demais são legenda ou ruído.
    paineis = [(int(g[0]), int(g[-1])) for g in grupos if len(g) >= ALTURA_MIN_PAINEL]

    if len(paineis) != NUM_PAINEIS_ESPERADOS:
        raise RuntimeError(...)
    return paineis
```

---

## 6. Passo a passo com imagens

### Passo 0: a entrada

![Entrada original](00_entrada_original.png)

**Imagem:** [`00_entrada_original.png`](00_entrada_original.png)

A figura como chega na função, com eixos em **pixels**: x = coluna (0 a 706) e y = linha (0 a 866). Repare na margem cinza clara à esquerda de cada gráfico, onde estão os números "75, 50, 25, 0, -25…". É ela que a função vai procurar.

Antes de tudo, `_garantir_rgb` verifica se a imagem tem pelo menos 3 canais e descarta o canal alfa (transparência), caso a imagem venha em RGBA.

---

### Passo 1: converter para cinza

```python
cinza = ManipuladorImagem.para_cinza(...)
```

![Conversão para cinza](01_conversao_cinza.png)

**Imagem:** [`01_conversao_cinza.png`](01_conversao_cinza.png)

`para_cinza` combina os 3 canais numa única intensidade (luminância), com os pesos do padrão ITU-R BT.601:

$$Y = 0.299\,R + 0.587\,G + 0.114\,B$$

O resultado é uma matriz 2D `float64` com valores de **0 (preto)** a **255 (branco)**.

**Por que converter?** A função só precisa saber "quão claro" cada pixel é. Cor não importa nesta etapa, e trabalhar com um número por pixel simplifica todas as comparações.

**O que olhar na imagem:**
- **01a (esquerda):** a figura inteira em cinza.
- **01b (direita):** zoom no canto superior esquerdo (80 × 80 px), com três valores anotados em vermelho:
  - **255** à esquerda: fundo branco da página;
  - **240** no meio: **a margem cinza do painel**;
  - **255** à direita: fundo branco do gráfico.

Esses três números explicam o algoritmo inteiro: a margem é **apenas 15 níveis** mais escura que o branco. É pouco para o olho, mas suficiente para um limiar em 248.

---

### Passo 2: máscara de "não branco"

```python
cinza < LIMIAR_BRANCO        # LIMIAR_BRANCO = 248
```

![Máscara não-branco](02_mascara_nao_branco.png)

**Imagem:** [`02_mascara_nao_branco.png`](02_mascara_nao_branco.png)

A comparação produz uma matriz **booleana** do mesmo tamanho da imagem:

- `True` (preto na imagem): o pixel é **não branco** (cinza < 248);
- `False` (branco na imagem): o pixel é branco (cinza ≥ 248).

**O que olhar na imagem:**
- A margem cinza de cada painel (valor 240) vira um **bloco preto sólido** à esquerda.
- O fundo da página e o fundo interno dos gráficos (255) somem (ficam brancos).
- A grade, a curva e os textos aparecem em preto, porque também são mais escuros que 248.

Essa máscara não é guardada numa variável na função: ela é calculada e consumida na mesma linha do Passo 3. A imagem existe só para você **ver** o que o `np.mean` está contando.

---

### Passo 3: achar a coluna da margem (`x_ini`)

```python
frac_nao_branco_por_coluna = np.mean(cinza < LIMIAR_BRANCO, axis=0)
colunas_margem = np.where(frac_nao_branco_por_coluna > FRAC_COLUNA_MARGEM)[0]
x_ini = int(colunas_margem[0])
```

![Perfil por coluna](03_perfil_por_coluna.png)

**Imagem:** [`03_perfil_por_coluna.png`](03_perfil_por_coluna.png)

#### O que cada linha faz

1. **`np.mean(máscara, axis=0)`**: `axis=0` significa "ao longo das linhas", ou seja, *colapsa a dimensão vertical*. Para cada coluna `x`, calcula a média dos `True/False` daquela coluna. Como `True = 1` e `False = 0`, a média é a **fração de pixels não brancos da coluna**. O resultado é um vetor de 707 números entre 0 e 1.

2. **`np.where(... > 0.55)[0]`**: devolve os índices das colunas cuja fração passa de 55%.

3. **`colunas_margem[0]`**: pega **a primeira** delas, a mais à esquerda.

#### O que olhar na imagem

- **03a (topo):** o perfil das 707 colunas. A linha tracejada laranja é o limiar 0,55; a linha vermelha marca `x_ini`.
  - Há um **platô alto (~0,80)** logo no começo: a margem cinza.
  - Há **picos estreitos acima de 0,55** em x ≈ 100, 165, 232, 300…: são as **linhas verticais da grade**, que atravessam os três painéis.
  - Há um pico perto de x ≈ 700: a **borda direita** dos painéis.
  - O "piso" entre os picos (~0,15–0,35) vem da curva, dos textos e das linhas horizontais da grade.

- **03b (embaixo, esquerda):** zoom nas colunas 0–44, em barras:

  | Colunas | Fração | Interpretação |
  |---|---|---|
  | 0–9 | ≈ 0,00 – 0,02 | página branca |
  | 10 | 0,28 | transição (anti-aliasing da borda) |
  | **11** | **0,82** | **primeira acima de 0,55 → `x_ini = 11`** (barra vermelha) |
  | 11–30 | ≈ 0,80 | margem cinza |
  | 31–33 | ≈ 0,59 | fim da margem, onde já começam os números do eixo |
  | 34+ | ≈ 0,13 | interior do gráfico (fundo branco) |

- **03c (embaixo, direita):** as mesmas 45 colunas na imagem real, esticadas na horizontal, com a linha vermelha em x = 11. Dá para ver a linha vermelha caindo exatamente sobre o início da margem.

#### Por que ~0,80 e não 1,00?

A margem não ocupa a altura toda da figura: cerca de 20% das linhas são os **espaços brancos entre painéis** e a **legenda** no rodapé. É justamente essa diferença que o Passo 5 vai explorar.

#### Por que pegar só a *primeira* coluna?

Porque assim os picos da grade e a borda direita são **ignorados automaticamente**, sem regra extra. E isso torna a função **independente de quanto branco existe antes da margem**: se a figura tivesse 50 px de borda branca, `x_ini` seria 61 e nada mais mudaria.

Se **nenhuma** coluna passar de 0,55, a função lança `RuntimeError("Não foi possível localizar a margem esquerda dos painéis.")`.

---

### Passo 4: recortar a faixa da margem

```python
x_fim = min(cinza.shape[1], x_ini + LARGURA_FAIXA_MARGEM)   # min(707, 11 + 16) = 27
```

![Faixa da margem](04_faixa_da_margem.png)

**Imagem:** [`04_faixa_da_margem.png`](04_faixa_da_margem.png)

A função passa a olhar **apenas as colunas `[11, 27)`**: 16 colunas, da 11 à 26 (o fim é exclusivo, como em todo slice Python).

O `min(...)` é só proteção: se `x_ini` estivesse a menos de 16 px da borda direita, a faixa não ultrapassaria a largura da imagem.

**O que olhar na imagem:**
- **04a (esquerda):** a faixa analisada destacada em vermelho sobre a figura inteira. Ela atravessa os três painéis, os espaços entre eles e a legenda.
- **04b (direita):** só a faixa, esticada na horizontal para ficar visível. Já dá para ver o padrão **cinza / branco / cinza / branco / cinza / (texto da legenda)** de cima para baixo.

**Por que uma faixa de 16 px e não 1 coluna só?** Calcular a média de várias colunas torna o resultado mais robusto: um pixel isolado com ruído ou anti-aliasing não muda a decisão sobre a linha inteira.

---

### Passo 5: perfil vertical da faixa

```python
faixa_esquerda = cinza[:, x_ini:x_fim].mean(axis=1)
linhas_painel = np.where(faixa_esquerda < LIMIAR_BRANCO)[0]
```

![Perfil por linha](05_perfil_por_linha.png)

**Imagem:** [`05_perfil_por_linha.png`](05_perfil_por_linha.png)

#### O que cada linha faz

1. **`cinza[:, 11:27]`**: recorte com todas as 867 linhas e só as 16 colunas da faixa.
2. **`.mean(axis=1)`**: `axis=1` colapsa a dimensão **horizontal**. Para cada linha `y`, calcula a média de cinza dos 16 pixels, o que dá um vetor de 867 números.
3. **`np.where(... < 248)[0]`**: índices das linhas cuja média é "não branca". Essas linhas são consideradas **parte de algum painel**.

> Note a diferença em relação ao Passo 3: lá a função calculou a **fração de pixels** abaixo do limiar; aqui calcula a **média de intensidade** e compara com o limiar. Para a faixa estreita, as duas coisas dão o mesmo efeito, já que a margem é uniformemente 240.

#### O que olhar na imagem

- **05a (esquerda):** recorte das primeiras 120 colunas da figura, com a faixa em vermelho, alinhado linha a linha com o gráfico ao lado.
- **05b (direita):** o perfil `faixa_esquerda` desenhado na vertical (o eixo y é a linha da imagem, igual à esquerda).
  - Dentro de cada painel, a curva fica em **~240** (abaixo do limiar laranja de 248), e a área laranja indica as linhas que **entram** em `linhas_painel`.
  - Entre os painéis (y ≈ 247–276 e 503–532), a curva **salta para 255** e essas linhas **ficam de fora**.
  - Os "dentes" que descem até 180–220 são os **números do eixo y** ("75", "50"…) e o "%", que invadem um pouco a faixa. **Não atrapalham:** só deixam a linha ainda mais escura, e ela continuaria abaixo de 248 de qualquer forma.
  - Perto de y ≈ 810–827, há uma descida forte: o **texto preto da legenda** "Figure 1. Heart sounds…", que também passa pela faixa.

---

### Passo 6: agrupar linhas e filtrar por altura

```python
grupos = self._agrupar_indices(linhas_painel, folga=FOLGA_LINHAS_PAINEL)   # folga = 5
paineis = [(int(g[0]), int(g[-1])) for g in grupos if len(g) >= ALTURA_MIN_PAINEL]   # 120
```

![Agrupamento e filtro](06_agrupamento_e_filtro.png)

**Imagem:** [`06_agrupamento_e_filtro.png`](06_agrupamento_e_filtro.png)

#### 6a. Agrupamento

`linhas_painel` é uma lista longa de índices, algo como:

```
[5, 6, 7, ..., 245, 246,   277, 278, ..., 502,   533, ..., 756,   810, ..., 827]
                       ↑ salto de 31        ↑ salto de 31   ↑ salto de 54
```

`_agrupar_indices` percorre essa lista e **abre um grupo novo sempre que a distância entre dois índices seguidos passa de 5** (ver detalhes na [seção 8](#8-detalhe-como-_agrupar_indices-funciona)). Os espaços entre painéis têm ~30 px, bem mais que 5, então quebram o grupo. Já pequenas falhas *dentro* de um painel (1–5 px) seriam toleradas.

Resultado: **4 grupos**.

#### 6b. Filtro de altura

Cada grupo vira a tupla `(primeira_linha, última_linha)`, mas **só se tiver pelo menos 120 linhas**:

| Cor na imagem | Grupo | Altura | Resultado |
|---|---|---|---|
| 🟦 azul | y = 5 … 246 | 242 px | ✅ **aceito**: (a) Normal |
| 🟩 verde | y = 277 … 502 | 226 px | ✅ **aceito**: (b) Still |
| 🟪 roxo | y = 533 … 756 | 224 px | ✅ **aceito**: (c) VSD |
| 🟥 vermelho (pontilhado) | y = 810 … 827 | 17 px | ❌ **rejeitado** (< 120) |

**O que olhar na imagem:**
- **06a (esquerda):** cada grupo aparece como um retângulo colorido sobre a faixa da margem e como um contorno na largura toda da figura. O grupo rejeitado (legenda) tem contorno vermelho pontilhado.
- **Painel da direita:** lista dos grupos com altura e status.

**Curiosidades:**
- Os rótulos **"(a)", "(b)", "(c)"** nem chegam a formar grupo: ficam **centralizados** na figura e não passam pela faixa x = 11–26.
- O primeiro painel começa em **y = 5**, não em 0: as linhas 0–4 da faixa são brancas (há um pedaço de texto cortado no topo da figura, mas ele fica fora da faixa).

---

### Passo 7: validar e devolver

```python
if len(paineis) != NUM_PAINEIS_ESPERADOS:
    raise RuntimeError(f"Esperados 3 painéis em Figure1.png, mas foram detectados {len(paineis)}: {paineis}")
return paineis
```

![Resultado final](07_resultado_paineis.png)

**Imagem:** [`07_resultado_paineis.png`](07_resultado_paineis.png)

Uma **trava de segurança**: se a figura mudar (outra resolução, outro estilo, painel faltando) e o resultado não tiver exatamente 3 painéis, a função **falha com mensagem clara** em vez de seguir adiante com recortes errados, o que contaminaria todas as etapas seguintes sem aviso.

**O que olhar na imagem:**
- **Esquerda:** a figura com os 3 painéis destacados e suas coordenadas.
- **Direita:** os 3 recortes `rgb[y0 : y1 + 1, :, :]`, exatamente o que `segmentar()` entrega para `_detectar_area_util`. Note o `+ 1`: `y1` é a **última linha incluída**, e o slice Python é exclusivo no fim.

Retorno final:

```python
[(5, 246), (277, 502), (533, 756)]
```

A ordem (de cima para baixo) casa com `ESPEC_SUBGRAFICOS`:

```python
ESPEC_SUBGRAFICOS = [
    ("normal", "(a) Normal", 5.665, 6.165),   # ← (5, 246)
    ("still",  "(b) Still",  1.345, 1.845),   # ← (277, 502)
    ("vsd",    "(c) VSD",    1.085, 1.585),   # ← (533, 756)
]
```

---

## 7. Visão geral em uma imagem

![Visão geral](08_visao_geral.png)

**Imagem:** [`08_visao_geral.png`](08_visao_geral.png)

O pipeline inteiro da função lado a lado:

| Quadro | Etapa | Operação | Resultado |
|---|---|---|---|
| 1 | Entrada | `Figure1.png` | matriz 867 × 707 × 3 |
| 2 | Máscara | `cinza < 248` | margens viram blocos pretos |
| 3 | Perfil de colunas | `mean(axis=0) > 0.55`, primeira | `x_ini = 11` |
| 4 | Perfil de linhas | `cinza[:, 11:27].mean(axis=1) < 248` | trechos cinza separados por branco |
| 5 | Agrupar + filtrar | `_agrupar_indices(folga=5)`, `len ≥ 120` | 3 painéis |

---

## 8. Detalhe: como `_agrupar_indices` funciona

```python
@staticmethod
def _agrupar_indices(indices: np.ndarray, folga: int = 2) -> list[np.ndarray]:
    if len(indices) == 0:
        return []
    grupos = []
    grupo_atual = [indices[0]]
    for indice in indices[1:]:
        distancia = indice - grupo_atual[-1]
        if distancia <= folga:
            grupo_atual.append(indice)       # continua o grupo
        else:
            grupos.append(np.array(grupo_atual))
            grupo_atual = [indice]           # começa grupo novo
    grupos.append(np.array(grupo_atual))
    return grupos
```

É um "corte por lacunas": percorre os índices **já ordenados** e compara cada um com o anterior.

**Exemplo simples** (folga = 2):

```
entrada:  [3, 4, 5, 9, 10]
           └──┬──┘  └─┬─┘
distâncias:  1  1  4  1
                   ↑ 4 > 2 → corta aqui
saída:    [[3, 4, 5], [9, 10]]
```

**No nosso caso** (folga = 5):

```
... 244, 245, 246, | 277, 278, ...   → distância 31 > 5 → novo grupo
... 501, 502,      | 533, 534, ...   → distância 31 > 5 → novo grupo
... 755, 756,      | 810, 811, ...   → distância 54 > 5 → novo grupo
```

**Atenção a um detalhe:** `len(g)` mede **quantas linhas** o grupo tem, não a distância `g[-1] - g[0] + 1`. Se um painel tivesse pequenas falhas internas (toleradas pela folga), `len(g)` seria um pouco menor que a altura real. Aqui não há falhas: 246 − 5 + 1 = 242 = `len(g)`.

O mesmo método é reutilizado em `_detectar_area_util` (com `folga = 2`) para transformar linhas de grade de 2–3 px de espessura num único grupo.

---

## 9. Por que essa estratégia e não outra

| Alternativa | Problema |
|---|---|
| **Coordenadas fixas** (`[(5,246), ...]` escritas à mão) | Quebra com qualquer mudança de resolução ou recorte da figura. |
| **Procurar linhas totalmente brancas** na largura toda | Os rótulos "(a)", "(b)" e a legenda ficam *entre* os painéis e quebrariam essas linhas brancas; o resultado dependeria de onde o texto cai. |
| **Detectar as bordas dos gráficos** (contornos) | Mais complexo; a grade e os eixos geram muitas bordas parecidas. |
| **Faixa da margem (estratégia atual)** | A margem é uma região **uniforme**, **contínua** dentro do painel e **ausente** fora dele. Os textos centralizados nem passam por ela. |

A escolha explora uma propriedade visual estável da figura (a margem cinza) e resolve o problema com duas projeções 1D (uma por coluna, outra por linha), sem nada de visão computacional pesada.

---

## 10. Limitações e pontos frágeis

1. **Depende de a margem ser cinza.** Se a figura fosse exportada com margem branca (255), nenhuma coluna passaria de 0,55 e a função lançaria `RuntimeError`. O limiar 248 também assume um cinza entre ~200 e 247.
2. **A primeira coluna acima de 55% precisa ser a margem.** Qualquer elemento escuro e alto à esquerda dos painéis (uma barra lateral, uma borda de página) seria escolhido no lugar dela.
3. **O filtro de 120 px funciona porque a legenda é baixa** (17 px). Uma legenda de várias linhas encostada à esquerda, com mais de 120 px de altura, passaria no filtro e geraria um 4º "painel" (aí a validação do Passo 7 dispararia o erro).
4. **A folga de 5 px assume espaços grandes entre painéis.** Se dois painéis estivessem separados por ≤ 5 px de branco, eles se fundiriam num único grupo.
5. **Calibrada para esta figura.** Os limiares foram escolhidos para o estilo da `Figure1.png` (fundo branco, margem 240, grade cinza). Outra figura pode exigir ajuste.

Em todos esses casos a função **falha de forma explícita** (`RuntimeError`), nunca silenciosamente, graças à validação final.

---

## 11. Como regenerar as imagens

A partir da raiz do projeto (`Reconstrucao-de-Sinais-de-Audio/`):

```bash
pip install -r requirements.txt     # precisa de matplotlib
python resultados/explicacoes/25_segmentacao__detectar_faixas_paineis/gerar_imagens.py
```

O script reproduz a função guardando cada intermediário e chama `seg.detectar_faixas_paineis(rgb)` para obter o resultado oficial. Assim, se alguém mudar uma constante em `src/segmentacao.py`, as imagens regeneradas refletem o novo comportamento.

### Índice das imagens

| Arquivo | Passo | Conteúdo |
|---|---|---|
| [`00_entrada_original.png`](00_entrada_original.png) | 0 | Figura de entrada com eixos em pixels |
| [`01_conversao_cinza.png`](01_conversao_cinza.png) | 1 | Conversão para cinza + zoom com os valores 255 / 240 / 255 |
| [`02_mascara_nao_branco.png`](02_mascara_nao_branco.png) | 2 | Máscara booleana `cinza < 248` |
| [`03_perfil_por_coluna.png`](03_perfil_por_coluna.png) | 3 | Fração não branca por coluna e escolha de `x_ini = 11` |
| [`04_faixa_da_margem.png`](04_faixa_da_margem.png) | 4 | Faixa de 16 colunas `[11, 27)` |
| [`05_perfil_por_linha.png`](05_perfil_por_linha.png) | 5 | Média de cinza por linha na faixa versus o limiar 248 |
| [`06_agrupamento_e_filtro.png`](06_agrupamento_e_filtro.png) | 6 | 4 grupos: 3 aceitos, a legenda rejeitada |
| [`07_resultado_paineis.png`](07_resultado_paineis.png) | 7 | Retorno final e os 3 recortes |
| [`08_visao_geral.png`](08_visao_geral.png) | — | Pipeline inteiro numa imagem só |
