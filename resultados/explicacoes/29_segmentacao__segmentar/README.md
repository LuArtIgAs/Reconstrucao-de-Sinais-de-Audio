# `SegmentadorGraficos.segmentar`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos.segmentar`
> **Etapa do pipeline:** **ponto de entrada das Etapas 1 e 2** do Requisito 2
> **Quem chama:** `reconstruir_audio.py` (`PipelineRequisito2.executar`) e `testar_requisito2.py`
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. A ideia em uma frase

`segmentar` recebe a `Figure1.png` inteira e devolve **3 objetos `RoiGrafico`**, um por painel (Normal, Still e VSD). Cada um traz **a curva azul já isolada** e **as réguas** que convertem pixel em tempo e amplitude.

Ela não faz processamento de imagem. Ela **orquestra** as funções das pastas 22 a 28 numa ordem fixa e cuida de três coisas que nenhuma delas faz sozinha:

1. **Repete o trabalho para cada painel** (o laço `for`).
2. **Associa cada painel ao seu nome e instante inicial** (`zip` com `ESPEC_SUBGRAFICOS`).
3. **Junta tudo num único objeto** (`RoiGrafico`) e **converte as coordenadas** para a figura inteira.

```
Figure1.png  ──►  segmentar()  ──►  [RoiGrafico(normal), RoiGrafico(still), RoiGrafico(vsd)]
                                            │
                                            ▼
                              ExtratorSinalAudio.processar(roi)   (pasta 38)
```

---

## 2. O código, bloco a bloco

### 2.1 Preparação: uma vez para a figura inteira

```python
rgb = self._garantir_rgb(imagem_rgb)          # pasta 22
paineis = self.detectar_faixas_paineis(rgb)   # pasta 25
rois = []
```

| Linha | O que faz | Resultado em `Figure1.png` |
|---|---|---|
| `_garantir_rgb` | Descarta o canal alfa se a imagem vier RGBA. Assim tudo depois pode supor `(H, W, 3)`. | `(867, 707, 3)` |
| `detectar_faixas_paineis` | Acha as faixas de linhas de cada painel pela margem cinza à esquerda. Já descarta a legenda de baixo. | `[(5, 246), (277, 502), (533, 756)]` |

Se a figura não tiver exatamente 3 painéis, `detectar_faixas_paineis` lança `RuntimeError` **aqui**, antes de qualquer recorte. Por isso o `zip` logo abaixo nunca corta um painel em silêncio.

### 2.2 O laço: uma volta por painel

```python
for (y0_painel, y1_painel), (nome, rotulo, t_inicio, _t_fim_ref) in zip(
    paineis, self.ESPEC_SUBGRAFICOS
):
```

`zip` emparelha **o que foi detectado** (onde o painel está) com **o que já se sabe** sobre ele (como se chama e em que instante começa):

| Volta | `(y0_painel, y1_painel)` (detectado) | `ESPEC_SUBGRAFICOS` (fixo no código) |
|---|---|---|
| 1 | `(5, 246)` | `("normal", "(a) Normal", 5.665, 6.165)` |
| 2 | `(277, 502)` | `("still", "(b) Still", 1.345, 1.845)` |
| 3 | `(533, 756)` | `("vsd", "(c) VSD", 1.085, 1.585)` |

O emparelhamento funciona porque `detectar_faixas_paineis` devolve os painéis **de cima para baixo**, na mesma ordem da lista.

`t_inicio` vem da especificação porque o texto dos ticks do eixo x não é lido (não há OCR). Já o **fim** não é copiado: o `_` em `_t_fim_ref` indica que ele é ignorado. O fim é recalculado a partir da grade (ver 2.5).

### 2.3 Etapa 1, dentro do laço: recortar e calibrar

```python
painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
geo = self._detectar_area_util(painel_rgb)              # pasta 26
ry0, ry1, x0, x1 = geo.bbox
roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()
```

São dois recortes encaixados:

1. **Figura → painel:** pega as linhas do painel, com a largura inteira. O `+ 1` existe porque `y1_painel` é a **última linha incluída**, e o *slice* do Python exclui o final.
2. **Painel → plot:** `_detectar_area_util` usa as linhas de grade como régua. Ele devolve a caixa da área branca (`bbox`) e a calibração (`y_zero`, `px_por_100pct`, `dx_grade`, `n_intervalos`, `duracao_s`). O segundo recorte joga fora os rótulos do eixo y, a barra de tempos e a legenda "Diaphragm mode".

| Painel | `geo.bbox` (relativo ao painel) | `y_zero` | `px_por_100pct` | `dx_grade` | `duracao_s` |
|---|---|---|---|---|---|
| (a) Normal | (2, 226, 32, 699) | 112.0 | 114.0 | 66.5 | 0.5 |
| (b) Still | (2, 209, 32, 698) | 103.75 | 105.67 | 66.75 | 0.5 |
| (c) VSD | (0, 208, 29, 695) | 104.25 | 105.67 | 66.5 | 0.5 |

Os três painéis **não têm o mesmo tamanho nem a mesma escala**: o (a) tem 114 px por 100 %, os outros dois têm 105,7. Por isso a calibração é refeita a cada volta, e não medida uma vez só.

**Por que `.copy()`?** Um *slice* NumPy é uma **visão** da matriz original e compartilha a memória dela. Sem a cópia, cada `RoiGrafico` manteria a figura inteira viva na memória, e quem alterasse `roi_plot` depois alteraria também `rgb`.

### 2.4 Etapa 2, dentro do laço: isolar a curva

```python
mapa_azul = self._proeminencia_azul(roi_plot)                   # pasta 27
mascara_curva, mascara_textos, mapa_curva_limpa = \
    self._remover_textos_e_ruidos(mapa_azul)                    # pasta 28
```

Duas limpezas complementares:

| Passo | Remove | Critério | Por que funciona |
|---|---|---|---|
| `_proeminencia_azul` | fundo, grade, eixos, texto preto | **cor**: `max(0, B − max(R, G))` | Tudo que é branco, cinza ou preto tem R ≈ G ≈ B, e o resultado vira ≈ 0. |
| `_remover_textos_e_ruidos` | rótulos "S1", "S2", "systole", "SM", "VSD" | **forma**: componentes conexos | Os rótulos são do mesmo azul da curva, mas são blocos pequenos. A curva atravessa o gráfico. |

A ordem importa. Sem tirar a grade antes, ela ligaria a curva aos rótulos num único componente conexo e a separação por forma falharia.

### 2.5 Montar o `RoiGrafico`

```python
rois.append(RoiGrafico(
    nome=nome, rotulo=rotulo, t_inicio=t_inicio,
    t_fim=round(t_inicio + geo.duracao_s, 6),
    bbox_plot=(y0_painel + ry0, y0_painel + ry1, x0, x1),
    roi_painel=painel_rgb, roi_plot=roi_plot,
    y_zero=geo.y_zero, px_por_100pct=geo.px_por_100pct,
    dx_grade=geo.dx_grade, n_intervalos_tempo=geo.n_intervalos, duracao_s=geo.duracao_s,
    mapa_azul=mapa_azul, mascara_curva=mascara_curva,
    mascara_textos_removidos=mascara_textos, mapa_curva_limpa=mapa_curva_limpa,
))
```

Só dois campos são **calculados aqui**. Os outros são repassados como vieram.

- **`t_fim = round(t_inicio + duracao_s, 6)`**: o fim vem da grade medida (10 intervalos × 50 ms = 0,5 s). Nos três painéis ele coincide com `_t_fim_ref`, e essa coincidência confirma que a grade foi bem detectada. O `round(..., 6)` evita resíduos de ponto flutuante como `6.164999999`.
- **`bbox_plot`**: `geo.bbox` está em coordenadas **do painel**. Somar `y0_painel` às linhas leva para coordenadas **da figura**. As colunas não mudam, porque o painel foi recortado com a largura inteira (`:`). Ver a imagem 04.

### 2.6 Erros

`segmentar` não captura nenhuma exceção. Se uma das etapas falhar (painéis ≠ 3, grade não encontrada, nenhum pixel azul), o `RuntimeError` sobe com uma mensagem específica e o pipeline para. É melhor do que devolver uma ROI com escala errada e gerar um áudio errado sem aviso.

---

## 3. Passo a passo com imagens

### 3.1 O laço inteiro numa figura

![Laço por painel](03_laco_por_painel.png)

**Imagem:** [`03_laco_por_painel.png`](03_laco_por_painel.png)

Cada **linha** é uma volta do `for`, e cada **coluna** é um passo dentro dela:

1. `painel_rgb`: o painel com eixos, ticks e legenda.
2. `roi_plot`: só a área branca entre os eixos, com `y_zero` em verde tracejado.
3. `mapa_azul`: a grade e os eixos sumiram (pela cor), mas os rótulos continuam.
4. os rótulos que a separação por forma descartou.
5. `mapa_curva_limpa`: só a curva, que é o que a extração usa.

### 3.2 Três sistemas de coordenadas e a calibração

![Coordenadas](04_coordenadas_e_calibracao.png)

**Imagem:** [`04_coordenadas_e_calibracao.png`](04_coordenadas_e_calibracao.png)

A estrela é o **mesmo pixel** (o pico de S2 no painel (a)) visto em cada sistema:

| Sistema | Origem | Pixel (y, x) | Conversão |
|---|---|---|---|
| Plot | canto da área útil | (5, 510) | — |
| Painel | topo do painel | (7, 542) | `y + ry0`, `x + x0` = `(5 + 2, 510 + 32)` |
| Figura | canto da imagem | (12, 542) | `y + y0_painel` = `7 + 5` |

No quadro (c), em coordenadas do plot, o pixel vira um **ponto do sinal**, usando os campos que `segmentar` guardou:

- **tempo:** `t = t_inicio + x / (largura − 1) · duracao_s = 5.665 + 510/667 · 0.5 ≈ 6.047 s`
- **amplitude:** `(y_zero − y) / px_por_100pct = (112 − 5) / 114 ≈ +93,9 %`. Como o `y` da imagem cresce para baixo, a subtração é `y_zero − y`, e não o contrário.

É exatamente essa conta que `ExtratorSinalAudio.processar` faz para cada coluna (`src/extracao_audio.py`, `sinal_fisico` e `t_pixels`).

### 3.3 As três áreas úteis na figura

![Bboxes](01_bboxes_na_figura.png)

**Imagem:** [`01_bboxes_na_figura.png`](01_bboxes_na_figura.png)

| Painel | `bbox_plot` (y0, y1, x0, x1) | `roi_plot` (altura × largura) |
|---|---|---|
| (a) Normal | (7, 231, 32, 699) | 225 × 668 |
| (b) Still | (279, 486, 32, 698) | 208 × 667 |
| (c) VSD | (533, 741, 29, 695) | 209 × 667 |

### 3.4 Os campos de cada `RoiGrafico`

![ROI normal](02_roi_normal.png)

**Imagens:** [`02_roi_normal.png`](02_roi_normal.png), [`02_roi_still.png`](02_roi_still.png), [`02_roi_vsd.png`](02_roi_vsd.png)

| Campo | Produzido por | Pasta |
|---|---|---|
| `nome`, `rotulo`, `t_inicio` | `ESPEC_SUBGRAFICOS` (constante) | — |
| `t_fim`, `bbox_plot` | **calculados em `segmentar`** | 29 |
| `roi_painel` | recorte com `detectar_faixas_paineis` | 25 |
| `roi_plot`, `y_zero`, `px_por_100pct`, `dx_grade`, `n_intervalos_tempo`, `duracao_s` | `_detectar_area_util` | 26 |
| `mapa_azul` | `_proeminencia_azul` | 27 |
| `mascara_curva`, `mascara_textos_removidos`, `mapa_curva_limpa` | `_remover_textos_e_ruidos` | 28 |

| Painel | pixels de curva | pixels de texto removidos |
|---|---|---|
| (a) Normal | 5130 | 608 |
| (b) Still | 4312 | 460 |
| (c) VSD | 14238 | 500 |

O VSD tem quase três vezes mais pixels de curva porque o sopro faz o traço oscilar o tempo todo.

---

## 4. Saída: o que segue adiante

`ExtratorSinalAudio.processar(roi)` (pasta 38) usa principalmente:

| Campo | Uso |
|---|---|
| `mapa_curva_limpa` | filtragem e centroide ponderado por coluna |
| `mascara_curva` | topo/base por coluna, meia espessura, aderência |
| `y_zero`, `px_por_100pct` | pixel → amplitude |
| `duracao_s` | pixel → tempo e número de amostras do `.wav` |
| `t_inicio`, `t_fim`, `bbox_plot`, `roi_painel` | só nos relatórios e figuras comparativas (pastas 49–51) |

---

## 5. Perguntas comuns

**Por que não detectar o tempo inicial pela imagem também?**
Seria preciso ler o texto dos ticks ("5.665"), ou seja, fazer OCR, o que está fora do escopo. A duração, por outro lado, sai da geometria da grade, e por isso é medida.

**E se a figura vier deslocada ou com margem extra?**
Funciona. As posições vêm todas da detecção, e não de coordenadas fixas. O teste `testar_requisito2.py` acrescenta 20 px brancos à esquerda e confirma que continuam saindo 3 ROIs.

**Por que um método público que só chama privados?**
Quem usa o segmentador precisa conhecer uma única chamada. As funções internas (`_detectar_area_util` etc.) podem mudar sem quebrar `reconstruir_audio.py`, e cada uma continua testável sozinha.

---

## 6. Como regenerar as imagens

```bash
python resultados/explicacoes/29_segmentacao__segmentar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_bboxes_na_figura.png`](01_bboxes_na_figura.png) | As 3 áreas úteis na figura |
| [`02_roi_normal.png`](02_roi_normal.png) | Campos do `RoiGrafico` (a) |
| [`02_roi_still.png`](02_roi_still.png) | Campos do `RoiGrafico` (b) |
| [`02_roi_vsd.png`](02_roi_vsd.png) | Campos do `RoiGrafico` (c) |
| [`03_laco_por_painel.png`](03_laco_por_painel.png) | Cada volta do laço × cada passo |
| [`04_coordenadas_e_calibracao.png`](04_coordenadas_e_calibracao.png) | Figura → painel → plot e pixel → (t, amplitude) |
