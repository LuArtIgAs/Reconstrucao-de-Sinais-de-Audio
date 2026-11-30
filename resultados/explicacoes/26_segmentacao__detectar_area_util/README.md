# `_detectar_area_util`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._detectar_area_util`
> **Etapa do pipeline:** Requisito 2, Etapa 1b (área útil + calibração de tempo e amplitude)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), usando o painel **(a) Normal**. Os números foram medidos.

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O que ela resolve](#2-o-que-ela-resolve)
3. [Constantes usadas](#3-constantes-usadas)
4. [Código completo](#4-código-completo)
5. [Passo a passo com imagens](#5-passo-a-passo-com-imagens)
6. [Resultados nos 3 painéis](#6-resultados-nos-3-painéis)
7. [Robustez: linhas que faltam](#7-robustez-linhas-que-faltam)
8. [Limitações](#8-limitações)
9. [Como regenerar as imagens](#9-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

```
Figure1.png ──► detectar_faixas_paineis ──► _detectar_area_util ──► roi_plot
                    (pasta 25)                 (você está aqui)
```

Em `segmentar()`, para cada painel recortado:

```python
painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
geo = self._detectar_area_util(painel_rgb)
ry0, ry1, x0, x1 = geo.bbox
roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()
```

---

## 2. O que ela resolve

O painel recortado ainda tem margem cinza, rótulos do eixo y, barra inferior com os tempos e borda. A função:
1. acha o **retângulo branco** onde a curva está desenhada (`bbox`);
2. usa a **grade** como régua para converter pixels em grandezas físicas:
   - **tempo:** cada intervalo entre linhas verticais = **50 ms** (`PASSO_GRADE_S`);
   - **amplitude:** as linhas horizontais vão de **+75% a −75%** em passos de 25%.

**Saída** (`GeometriaPlot`) para o painel (a):

```python
GeometriaPlot(bbox=(2, 226, 32, 699), y_zero=112.0, px_por_100pct=114.0,
              dx_grade=66.5, n_intervalos=10, duracao_s=0.5)
```

---

## 3. Constantes usadas

| Constante | Valor | Papel |
|---|---|---|
| `LIMIAR_BRANCO` | 248 | mediana da linha acima disso = linha branca |
| `MARGEM_ESQ_MEDIANA`, `MARGEM_DIR_MEDIANA` | 40, 15 | colunas ignoradas no cálculo da mediana (rótulos e borda) |
| `LIMIAR_ACROMATICO` | 20 | `max(R,G,B) − min(R,G,B) < 20` = pixel sem cor |
| `LIMIAR_LINHA_GRADE` | 240 | pixel acromático com cinza < 240 = candidato a grade |
| `FRAC_PIXELS_GRADE` | 0,45 | coluna/linha com > 45% de pixels de grade = linha de grade |
| `FOLGA_GRADE` | 2 | agrupa linhas de 1–3 px de espessura |
| `MARGEM_ESQ_GRADE_V`, `MARGEM_DIR_GRADE_V` | 15, 3 | descarta bordas do painel na grade vertical |
| `MARGEM_GRADE_H` | 5 | descarta topo/base na grade horizontal |
| `MIN_LINHAS_GRADE_H` | 4 | mínimo de linhas horizontais detectadas |
| `INTERVALOS_GRADE_H` | 6 | de +75% a −75% |
| `PCT_POR_INTERVALO_H` | 25 | cada intervalo vale 25% |
| `PASSO_GRADE_S` | 0,050 s | cada intervalo vertical vale 50 ms |

---

## 4. Código completo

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

(Os `raise RuntimeError` de "não encontrado" foram omitidos aqui para encurtar.)

---

## 5. Passo a passo com imagens

### Passo 0: a entrada

![Entrada](00_entrada_painel.png)

**Imagem:** [`00_entrada_painel.png`](00_entrada_painel.png)

O painel (a) como sai de `detectar_faixas_paineis`: 242 × 707 px, com largura total da figura. Ainda há margem cinza à esquerda, a barra de tempos embaixo e a borda direita.

### Passo 1: a máscara acromática

```python
acromatico = (rgb.max(axis=2) - rgb.min(axis=2)) < 20       # em int16
```

![Máscara acromática](01_mascara_acromatica.png)

**Imagem:** [`01_mascara_acromatica.png`](01_mascara_acromatica.png)

- **01a:** `max(R,G,B) − min(R,G,B)` por pixel: **≈ 0 em branco, cinza e preto** (canais iguais) e **alto na curva e nos textos azuis**.
- **01b:** `< 20` → branco = pixel **sem cor**. A curva e os rótulos azuis ficam **pretos**: estão fora da máscara.

**Por que isso importa:** a curva azul cruza as linhas de grade. Sem a máscara, um pixel azul escuro passaria no teste "cinza < 240" e seria confundido com grade. Exigir **acromático** garante que só pixels de grade/eixo/texto preto sejam contados.

**Por que `int16`:** em `uint8`, `3 − 5 = 254` (dá a volta). Convertendo para `int16` antes da subtração, o resultado é −2. Neste caso específico `max − min` nunca é negativo, mas a conversão evita a armadilha por princípio.

### Passo 2: extensão vertical (`ry0`, `ry1`)

```python
mediana_linha = np.median(cinza[:, 40:-15], axis=1)
linhas_brancas = np.where(mediana_linha > 248)[0]
```

![Extensão vertical](02_extensao_vertical.png)

**Imagem:** [`02_extensao_vertical.png`](02_extensao_vertical.png)

- **02a:** as colunas em vermelho (40 à esquerda, 15 à direita) são **ignoradas**: têm os rótulos do eixo y e a borda. A faixa verde é o resultado: **y = 2 … 226**.
- **02b:** a **mediana** de cada linha. Na área do gráfico, a maioria dos pixels de uma linha é fundo branco, então a mediana é 255, mesmo que a curva ou uma linha de grade passe por ali. Na barra inferior cinza (os tempos 5.665, 5.715…), a mediana cai abaixo de 248 e a linha é excluída.

**Por que mediana e não média:** a média seria puxada para baixo por uma linha de grade horizontal (que ocupa a linha inteira) ou por um trecho escuro da curva. A mediana só cai se **mais da metade** da linha for não branca.

### Passo 3: grade vertical → tempo

![Grade vertical](03_grade_vertical.png)

**Imagem:** [`03_grade_vertical.png`](03_grade_vertical.png)

- **03a:** `eh_pixel_grade = acromático & cinza < 240`. As linhas de grade e os eixos ficam pretos; a **curva some** (é azul, logo não acromática). Também aparece o texto preto "Diaphragm mode; Normalized", mas ele ocupa poucas linhas e não alcança 45% de nenhuma coluna.
- **03c:** fração de pixels de grade por coluna. Os picos acima de 0,45 são as linhas verticais.
- **03b:** os **11 centros** detectados (verde). O primeiro (x = 32) e o último (x = 699), em vermelho, são os **eixos** e definem `x0` e `x1`.

A calibração de tempo:

```
centros_v = [32.0, 98.5, 166.0, 232.0, 299.5, 365.5, 432.5, 498.5, 566.0, 632.5, 699.0]
np.diff   = [66.5, 67.5, 66.0, 67.5, 66.0, 67.0, 66.0, 67.5, 66.5, 66.5]
dx_grade  = mediana = 66.5 px
n_intervalos = round((699 − 32) / 66.5) = round(10.03) = 10
duracao_s    = 10 × 0.050 = 0.5 s
```

Os espaçamentos variam entre 66 e 67,5 px (a figura original foi rasterizada); a **mediana** dá um valor típico robusto.

### Passo 4: grade horizontal → amplitude

![Grade horizontal](04_grade_horizontal.png)

**Imagem:** [`04_grade_horizontal.png`](04_grade_horizontal.png)

Agora só dentro de `[x0, x1]`, ou seja, já sem margens.
- **04b:** fração de pixels de grade por **linha**. Seis picos passam de 0,45.
- **04a:** os 6 centros: `[26.5, 55.5, 83.5, 140.5, 169.5, 197.5]`.

**Falta a linha de 0%!** Em y ≈ 112 a fração chega a só ~0,42: a curva azul passa **em cima** da linha de 0% ao longo de quase todo o gráfico, e os pixels cobertos pelo azul não são acromáticos. É exatamente por isso que `y_zero` **não** é a posição de uma linha detectada, e sim **o ponto médio entre as linhas extremas** (+75% e −75%):

```
passo_h       = mediana(diff) = mediana([29, 28, 57, 29, 28]) = 29
n_passos_h    = round((197.5 − 26.5) / 29) = round(5.9) = 6   ✓ (+75% … −75%)
y_zero        = (26.5 + 197.5) / 2 = 112.0                    (linha tracejada vermelha)
px_por_25pct  = (197.5 − 26.5) / 6 = 28.5
px_por_100pct = 4 × 28.5 = 114.0
```

A verificação `n_passos_h == 6` garante que as extremas são mesmo ±75%. Se uma das extremas faltasse, a escala sairia errada **sem aviso**, então a função prefere lançar `RuntimeError`.

### Passo 5: a calibração

![Calibração](05_calibracao_resultado.png)

**Imagem:** [`05_calibracao_resultado.png`](05_calibracao_resultado.png)

O `roi_plot` final com as duas réguas:
- **vermelho (vertical):** 171 px entre as linhas extremas = 150% → **100% = 114 px**;
- **azul (horizontal):** 66,5 px entre linhas verticais = 50 ms.

Daqui em diante, um ponto da curva em `(x, y)` pode ser lido como **tempo = x / 66,5 × 50 ms** e **amplitude = (112 − y) / 114 × 100%**. Essa é a conversão feita em `reamostrar_e_quantizar` (pasta 36).

---

## 6. Resultados nos 3 painéis

| Painel | bbox (rel. ao painel) | `y_zero` | `px_por_100pct` | `dx_grade` | intervalos | duração |
|---|---|---|---|---|---|---|
| (a) Normal | (2, 226, 32, 699) | 112,00 | 114,00 | 66,50 | 10 | 0,5 s |
| (b) Still | (2, 209, 32, 698) | 103,75 | 105,67 | 66,75 | 10 | 0,5 s |
| (c) VSD | (0, 208, 29, 695) | 104,25 | 105,67 | 66,50 | 10 | 0,5 s |

O painel (a) é um pouco mais alto (escala de 114 px contra 105,67), por isso a calibração é feita **por painel**, nunca reaproveitada.

---

## 7. Robustez: linhas que faltam

As medianas tornam a função tolerante a linhas de grade escondidas pela curva:

- **Painel (a), horizontal:** a linha de 0% não é detectada (6 de 7). O `y_zero` vem das extremas e não é afetado.
- **Painel (c) VSD, vertical:** o sopro denso cobre a linha de grade perto de x ≈ 362, e são detectados **10 centros em vez de 11**. Um dos `diff` vale 134 (o dobro), mas a **mediana** continua 66,5, e `n_intervalos = round((695 − 29) / 66,5) = 10`. A duração sai correta.
- **Painel (b) Still, horizontal:** a curva é baixa e todas as **7** linhas são detectadas.

---

## 8. Limitações

1. **Assume o estilo da figura:** fundo branco, grade cinza acromática, grade horizontal de ±75% em passos de 25% e 50 ms por intervalo vertical. Outra figura exigiria outras constantes.
2. **As linhas extremas (±75%) precisam ser detectadas.** Se a curva cobrisse uma delas em mais de 55% da largura, a verificação dos 6 intervalos falharia (com erro explícito).
3. **Os eixos precisam ser a primeira e a última linha vertical.** Uma linha de grade fora dos eixos, dentro das margens de 15/3 px, mudaria `x0`/`x1`.

---

## 9. Como regenerar as imagens

```bash
python resultados/explicacoes/26_segmentacao__detectar_area_util/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`00_entrada_painel.png`](00_entrada_painel.png) | Painel (a) recortado |
| [`01_mascara_acromatica.png`](01_mascara_acromatica.png) | max − min e máscara de pixels sem cor |
| [`02_extensao_vertical.png`](02_extensao_vertical.png) | Colunas ignoradas, mediana por linha, `ry0..ry1` |
| [`03_grade_vertical.png`](03_grade_vertical.png) | Pixels de grade, fração por coluna, eixos |
| [`04_grade_horizontal.png`](04_grade_horizontal.png) | Linhas ±75%…, `y_zero` |
| [`05_calibracao_resultado.png`](05_calibracao_resultado.png) | Réguas de amplitude e tempo |
