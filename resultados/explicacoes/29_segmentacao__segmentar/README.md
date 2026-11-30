# `SegmentadorGraficos.segmentar`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos.segmentar`
> **Etapa do pipeline:** **ponto de entrada das Etapas 1 e 2** do Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Orquestra as funções das pastas 22 a 28 e devolve **3 objetos `RoiGrafico`**, um por painel, com tudo o que as etapas seguintes precisam.

```python
def segmentar(self, imagem_rgb) -> list[RoiGrafico]:
    rgb = self._garantir_rgb(imagem_rgb)
    paineis = self.detectar_faixas_paineis(rgb)
    rois = []
    for (y0_painel, y1_painel), (nome, rotulo, t_inicio, _t_fim_ref) in zip(
        paineis, self.ESPEC_SUBGRAFICOS
    ):
        # Etapa 1
        painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
        geo = self._detectar_area_util(painel_rgb)
        ry0, ry1, x0, x1 = geo.bbox
        roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()
        # Etapa 2
        mapa_azul = self._proeminencia_azul(roi_plot)
        mascara_curva, mascara_textos, mapa_curva_limpa = self._remover_textos_e_ruidos(mapa_azul)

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
    return rois
```

### O fluxo

```
rgb ─► _garantir_rgb ─► detectar_faixas_paineis ─► 3 × (y0, y1)
                                                     │  para cada painel:
                                                     ▼
          painel_rgb ─► _detectar_area_util ─► bbox + calibração
                                                     ▼
          roi_plot ─► _proeminencia_azul ─► _remover_textos_e_ruidos ─► RoiGrafico
```

### Detalhes

- **`zip(paineis, ESPEC_SUBGRAFICOS)`:** associa os painéis, de cima para baixo, aos metadados fixos `("normal", "(a) Normal", 5.665, 6.165)` etc. O início do trecho (`t_inicio`) vem da especificação; o **fim é recalculado** a partir da grade detectada (`t_inicio + duracao_s`). O `_t_fim_ref` só documenta o valor esperado.
- **`.copy()` nos recortes:** um *slice* NumPy é uma visão da figura original. Copiar garante que o `RoiGrafico` não dependa da matriz da figura nem a altere.
- **`bbox_plot` convertido:** `_detectar_area_util` devolve coordenadas **relativas ao painel**; somar `y0_painel` dá coordenadas **relativas à figura inteira**, usadas no desenho de visão geral.

---

## 2. Passo a passo com imagens

### As três áreas úteis na figura

![Bboxes](01_bboxes_na_figura.png)

**Imagem:** [`01_bboxes_na_figura.png`](01_bboxes_na_figura.png)

| Painel | `bbox_plot` (y0, y1, x0, x1) | `roi_plot` |
|---|---|---|
| (a) Normal | (7, 231, 32, 699) | 225 × 668 |
| (b) Still | (279, 486, 32, 698) | 208 × 667 |
| (c) VSD | (533, 741, 29, 695) | 209 × 667 |

Sem margens, rótulos de eixo, barra de tempos e legenda: só a área do traçado.

### Os campos de cada `RoiGrafico`

![ROI normal](02_roi_normal.png)

**Imagens:** [`02_roi_normal.png`](02_roi_normal.png), [`02_roi_still.png`](02_roi_still.png), [`02_roi_vsd.png`](02_roi_vsd.png)

Cada quadro é um campo do objeto, com a função que o produziu:

| Campo | Produzido por | Pasta |
|---|---|---|
| `roi_painel` | `detectar_faixas_paineis` | 25 |
| `roi_plot`, `y_zero`, `px_por_100pct`, `dx_grade`, `duracao_s` | `_detectar_area_util` | 26 |
| `mapa_azul` | `_proeminencia_azul` | 27 |
| `mascara_curva`, `mascara_textos_removidos`, `mapa_curva_limpa` | `_remover_textos_e_ruidos` | 28 |

Valores do painel (a): `t = 5.665 … 6.165 s`, `y_zero = 112.0`, `px_por_100pct = 114.0`, `dx_grade = 66.5`, 5130 pixels de curva e 608 removidos.

---

## 3. Saída: o que segue adiante

`ExtratorSinalAudio.processar(roi)` (pasta 38) usa principalmente:
- `mapa_curva_limpa` → filtragem e centroide;
- `mascara_curva` → topo/base por coluna, meia espessura, aderência;
- `y_zero`, `px_por_100pct`, `duracao_s` → conversão para amplitude e tempo.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/29_segmentacao__segmentar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_bboxes_na_figura.png`](01_bboxes_na_figura.png) | As 3 áreas úteis na figura |
| [`02_roi_normal.png`](02_roi_normal.png) | Campos do `RoiGrafico` (a) |
| [`02_roi_still.png`](02_roi_still.png) | Campos do `RoiGrafico` (b) |
| [`02_roi_vsd.png`](02_roi_vsd.png) | Campos do `RoiGrafico` (c) |
