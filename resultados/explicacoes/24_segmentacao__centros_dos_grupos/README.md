# `SegmentadorGraficos._centros_dos_grupos`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._centros_dos_grupos`
> **Etapa do pipeline:** Requisito 2, Etapa 1 (posição das linhas de grade em `_detectar_area_util`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
@staticmethod
def _centros_dos_grupos(grupos, minimo: float, maximo: float) -> list[float]:
    return [float(np.mean(g)) for g in grupos if minimo < np.mean(g) < maximo]
```

Duas coisas numa linha:
1. **Reduz** cada grupo (saída de `_agrupar_indices`) a **um número**: a média dos índices, o centro do grupo.
2. **Filtra** os centros que caem fora do intervalo aberto `(minimo, maximo)`.

---

## 2. Passo a passo com imagens

### O centro de um grupo

![Centro de um grupo](02_centro_de_um_grupo.png)

**Imagem:** [`02_centro_de_um_grupo.png`](02_centro_de_um_grupo.png)

Uma linha de grade de 3 px nas colunas `[131, 132, 133]` vira a posição **132,0**. Se tivesse 2 px (`[131, 132]`), viraria **131,5**. O centro é float, com **precisão subpixel**, e isso conta na calibração: `dx_grade` e `y_zero` são calculados a partir desses centros.

### Filtro pelas margens

![Centros e filtro](01_centros_e_filtro.png)

**Imagem:** [`01_centros_e_filtro.png`](01_centros_e_filtro.png)

Painel (a), linhas verticais. As faixas vermelhas são as zonas proibidas:
- `minimo = 15` (`MARGEM_ESQ_GRADE_V`): ignora estruturas coladas na borda esquerda do painel (a moldura e a margem cinza com os rótulos).
- `maximo = W − 3` (`MARGEM_DIR_GRADE_V`): ignora a borda direita do painel.

No painel (a), os **11 grupos ficam todos dentro**: 32,0 (eixo esquerdo), 98,5, 166,0, … , 632,5 e 699,0 (eixo direito). O filtro é uma proteção para figuras em que a moldura do painel também passaria no teste de "coluna de grade".

### Uso nas linhas horizontais

A mesma função filtra as linhas horizontais com `minimo = 5` e `maximo = altura − 5` (`MARGEM_GRADE_H`), descartando bordas superior/inferior da área útil (pasta 26).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/24_segmentacao__centros_dos_grupos/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_centros_e_filtro.png`](01_centros_e_filtro.png) | Centros das linhas verticais e zonas proibidas |
| [`02_centro_de_um_grupo.png`](02_centro_de_um_grupo.png) | Grupo de 3 px → 1 posição |
