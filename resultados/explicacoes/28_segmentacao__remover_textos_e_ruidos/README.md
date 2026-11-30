# `_remover_textos_e_ruidos`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._remover_textos_e_ruidos`
> **Etapa do pipeline:** Requisito 2, Etapa 2b (separa curva × rótulos **pela forma**)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), para os 3 painéis

---

## Sumário

1. [O problema](#1-o-problema)
2. [Parâmetros e constantes](#2-parâmetros-e-constantes)
3. [Código completo](#3-código-completo)
4. [Passo a passo com imagens](#4-passo-a-passo-com-imagens)
5. [O critério, componente por componente](#5-o-critério-componente-por-componente)
6. [Limitações](#6-limitações)
7. [Como regenerar as imagens](#7-como-regenerar-as-imagens)

---

## 1. O problema

Depois de `_proeminencia_azul` (pasta 27), o mapa tem a curva **e** os rótulos azuis ("S1", "S2", "systole", "SM", "VSD"), todos na mesma cor. A diferença entre eles é **geométrica**:

- a **curva** atravessa o gráfico **de ponta a ponta** (≈ 100% da largura);
- um **rótulo** é um bloco **pequeno e isolado** (2–10% da largura).

A ferramenta é a **rotulação de componentes conexos**: agrupar pixels vizinhos em "objetos" e decidir objeto por objeto.

---

## 2. Parâmetros e constantes

| Nome | Valor | Significado |
|---|---|---|
| `limiar_azul` | 20 | `P_B > 20` = pixel azul |
| `ESTRUTURA_PONTE` | `ones((3, 15))` | elemento da dilatação: ponte horizontal de 15 px |
| `VIZINHANCA_8` | `ones((3, 3))` | conectividade 8 (diagonais contam) |
| `largura_min_curva_frac` | 0,45 | critério (a): largura ≥ 45% do plot |
| `area_min_curva_frac` | 0,05 | critério (b): área ≥ 5% da maior… |
| `FRAC_LARGURA_MIN_SECUNDARIA` | 0,15 | …e largura ≥ 15% do plot |

---

## 3. Código completo

```python
def _remover_textos_e_ruidos(self, mapa_azul):
    mascara_bruta = mapa_azul > self.limiar_azul
    if not np.any(mascara_bruta):
        raise RuntimeError("Nenhum pixel azul encontrado na ROI do gráfico.")

    ligada = binary_dilation(mascara_bruta, structure=ESTRUTURA_PONTE)
    rotulos, n_componentes = label(ligada, structure=VIZINHANCA_8)
    largura_total = mapa_azul.shape[1]

    rotulo_dos_pixels_azuis = rotulos * mascara_bruta
    contagem_por_rotulo = np.bincount(rotulo_dos_pixels_azuis.ravel())
    areas = contagem_por_rotulo[1:]
    area_max = int(areas.max())

    mascara_curva = np.zeros_like(mascara_bruta, dtype=bool)
    for comp_id in range(1, n_componentes + 1):
        pixels_do_componente = mascara_bruta & (rotulos == comp_id)
        if not np.any(pixels_do_componente):
            continue
        linhas, colunas = np.where(pixels_do_componente)
        area = len(linhas)
        largura_comp = int(colunas.max() - colunas.min() + 1)
        eh_largo = largura_comp >= self.largura_min_curva_frac * largura_total
        eh_pedaco_grande = (area >= self.area_min_curva_frac * area_max
                            and largura_comp >= FRAC_LARGURA_MIN_SECUNDARIA * largura_total)
        if eh_largo or eh_pedaco_grande:
            mascara_curva[linhas, colunas] = True

    if not np.any(mascara_curva):
        maior_id = int(np.argmax(areas)) + 1
        mascara_curva = mascara_bruta & (rotulos == maior_id)

    mascara_textos = mascara_bruta & (~mascara_curva)
    mapa_curva_limpa = np.where(mascara_curva, mapa_azul, 0.0)
    return mascara_curva, mascara_textos, mapa_curva_limpa
```

---

## 4. Passo a passo com imagens

![Passo a passo — Normal](01_passo_a_passo_normal.png)

**Imagem:** [`01_passo_a_passo_normal.png`](01_passo_a_passo_normal.png) (e as versões [`_still`](01_passo_a_passo_still.png) e [`_vsd`](01_passo_a_passo_vsd.png))

### Passo 1: binarizar (01a → 01b)

`mascara_bruta = mapa_azul > 20`. A curva e os três rótulos ("S1", "S2", "systole") viram `True`.

### Passo 2: dilatar com uma ponte horizontal (01c)

```python
ligada = binary_dilation(mascara_bruta, structure=np.ones((3, 15)))
```

A dilatação "engorda" cada pixel `True` num retângulo de 3 × 15. Assim, dois trechos da curva separados por **até ~14 px na horizontal** passam a se tocar.

![Ponte horizontal](03_ponte_horizontal.png)

**Imagem:** [`03_ponte_horizontal.png`](03_ponte_horizontal.png)

Exemplo sintético: uma linha cortada por uma oclusão de 7 px (03a) vira **um só componente** depois da ponte (03b). 03c mostra o elemento estruturante.

**Por que horizontal e só 3 px de altura?** A curva avança **horizontalmente**, e as oclusões que a partiriam são **barras verticais** finas. Na vertical, a ponte só cresce 1 px para cima e 1 px para baixo: um rótulo só se fundiria com a curva se estivesse a 2 px dela. Uma ponte alta poderia juntar com a curva um rótulo que está **acima** dela. Na imagem 01c, "S1", "S2" e "systole" viram blocos, mas **não encostam** na curva.

### Passo 3: rotular componentes (01d)

`label(ligada, structure=VIZINHANCA_8)` dá um número (1, 2, 3…) a cada região conectada. No painel (a): **4 componentes** (curva, S1, S2, systole), cada um com uma cor.

### Passo 4: medir cada componente nos pixels **originais**

```python
rotulo_dos_pixels_azuis = rotulos * mascara_bruta
areas = np.bincount(rotulo_dos_pixels_azuis.ravel())[1:]
```

A dilatação serve **só para decidir o agrupamento**. A área é contada sobre os pixels azuis reais: multiplicar pela máscara zera o rótulo dos pixels criados pela dilatação, e o `bincount` conta quantas vezes cada rótulo aparece. A posição 0 (fundo) é descartada com `[1:]`.

### Passo 5: decidir e montar as saídas (01e, 01f)

- **01e:** azul = curva mantida (**5130 px**); vermelho = removido (**608 px**: os três rótulos).
- **01f:** `mapa_curva_limpa`: o `mapa_azul` original (intensidades preservadas) só onde é curva, 0 no resto.

As máscaras de saída têm a espessura **original** do traço; a dilatação não "engorda" a curva final.

---

## 5. O critério, componente por componente

![Critério — Normal](02_criterio_normal.png)

**Imagem:** [`02_criterio_normal.png`](02_criterio_normal.png) (e [`_still`](02_criterio_still.png), [`_vsd`](02_criterio_vsd.png))

Cada ponto é um componente (eixos em escala log): x = largura / largura do plot, y = área / maior área.

Um componente é **curva** se:
- **(a)** `largura ≥ 45%` (à direita da linha verde), **ou**
- **(b)** `área ≥ 5% da maior` **e** `largura ≥ 15%` (acima da linha roxa **e** à direita da cinza).

O critério (b) cobre o caso de uma oclusão larga partir a curva em **dois pedaços grandes**, cada um com menos de 45% da largura.

Valores medidos no painel (a):

| Comp. | Área (px) | Largura | % largura | % da maior área | Decisão |
|---|---|---|---|---|---|
| 1 | 5130 | 666 | 99,7% | 100% | **curva** (a) |
| 2 ("S1") | 147 | 15 | 2,2% | 2,9% | texto |
| 3 ("S2") | 136 | 15 | 2,2% | 2,7% | texto |
| 4 ("systole") | 325 | 65 | 9,7% | **6,3%** | texto |

O componente 4 é instrutivo: tem área **acima** de 5% da maior, mas largura **abaixo** de 15%, então falha em (b). Sem a segunda condição de largura, a palavra "systole" seria mantida como curva.

Nos três painéis, a curva é **um único componente** com ≈ 100% da largura e todos os rótulos ficam abaixo de 5% da largura:

| Painel | Componentes | Pixels de curva | Pixels removidos |
|---|---|---|---|
| (a) Normal | 4 | 5130 | 608 |
| (b) Still | 4 | 4312 | 460 |
| (c) VSD | 4 | 14238 | 500 |

### O caso extremo

Se nenhum componente passar no critério (uma figura muito diferente), a função mantém **o maior componente** em vez de devolver uma máscara vazia. Assim a extração sempre recebe alguma curva.

---

## 6. Limitações

1. **Rótulo encostado na curva:** se a ponte fundisse um rótulo com a curva, ele seria mantido. Na `Figure1.png` todos os rótulos ficam bem acima do traço.
2. **Oclusão maior que ~14 px:** a curva se partiria em dois. O critério (b) salva os pedaços se cada um tiver ≥ 15% da largura e ≥ 5% da área.
3. **Rótulo largo:** um texto com mais de 45% da largura do gráfico passaria como curva.

---

## 7. Como regenerar as imagens

```bash
python resultados/explicacoes/28_segmentacao__remover_textos_e_ruidos/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_passo_a_passo_normal.png`](01_passo_a_passo_normal.png) | Binarização, ponte, rótulos, decisão — (a) |
| [`01_passo_a_passo_still.png`](01_passo_a_passo_still.png) | Idem — (b) |
| [`01_passo_a_passo_vsd.png`](01_passo_a_passo_vsd.png) | Idem — (c) |
| [`02_criterio_normal.png`](02_criterio_normal.png) | Largura × área por componente — (a) |
| [`02_criterio_still.png`](02_criterio_still.png) | Idem — (b) |
| [`02_criterio_vsd.png`](02_criterio_vsd.png) | Idem — (c) |
| [`03_ponte_horizontal.png`](03_ponte_horizontal.png) | Ponte 3 × 15 religando uma curva cortada |
