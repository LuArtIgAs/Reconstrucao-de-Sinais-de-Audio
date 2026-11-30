# `_interpolar_lacunas`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio._interpolar_lacunas`
> **Etapa do pipeline:** Requisito 2, Etapa 3b (preenche colunas sem curva em `extrair_curva_1d`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
@staticmethod
def _interpolar_lacunas(serie: np.ndarray) -> np.ndarray:
    posicoes = np.arange(len(serie), dtype=np.float64)
    validos = ~np.isnan(serie)
    return np.interp(posicoes, posicoes[validos], serie[validos])
```

Em `extrair_curva_1d`, cada coluna sem nenhum pixel de curva recebe `NaN`. Esta função troca cada `NaN` por um valor **interpolado linearmente** entre os vizinhos válidos.

1. `validos = ~np.isnan(serie)`: máscara das posições com valor.
2. `np.interp(x_novo, x_conhecido, y_conhecido)`: para cada posição (inclusive as válidas) devolve o valor da reta que liga os pontos conhecidos. Nas posições válidas, o resultado é o próprio valor.

---

## 2. Passo a passo com imagens

### Um exemplo numérico

![Exemplo](01_exemplo.png)

**Imagem:** [`01_exemplo.png`](01_exemplo.png)

Série `[NaN, 5, 6, 8, NaN, NaN, NaN, 4, 3, NaN, 2, NaN, NaN]`:
- **Lacuna interna (posições 4–6):** reta de 8 (pos. 3) a 4 (pos. 7), ou seja, 7, 6, 5.
- **Lacuna de 1 (posição 9):** média de 3 e 2 = 2,5.
- **Pontas (posição 0 e 11–12):** não há vizinho dos dois lados. `np.interp` **repete o valor da ponta** (5 no começo, 2 no fim).

### Uma oclusão simulada

![Oclusão simulada](02_oclusao_simulada.png)

**Imagem:** [`02_oclusao_simulada.png`](02_oclusao_simulada.png)

Para ilustrar, as colunas 300–329 da máscara do painel (a) foram **apagadas artificialmente** (02a); isso não existe na figura real. Em 02b, a série y(x) tem um buraco (preto) e a função o preenche com uma reta (vermelho).

### Na figura real

Na `Figure1.png` não há oclusões internas. As únicas colunas interpoladas são as **extremidades**:

| Painel | `colunas_interpoladas` |
|---|---|
| (a) Normal | `[0, 667]` |
| (b) Still | `[0, 666]` |
| (c) VSD | `[]` |

Nos painéis (a) e (b), a primeira e a última coluna do `roi_plot` caem **sobre os eixos** (cinza, sem azul), então não têm curva. Elas recebem o valor da coluna vizinha.

A mesma função é aplicada às três séries (`y_centroide`, `y_topo`, `y_base`) para que todas tenham valor em todas as colunas antes do refinamento.

---

## 3. Limitação

Uma reta é uma boa aproximação para lacunas **curtas**. Numa lacuna longa sobre um pico, o pico seria cortado (a reta liga as bordas da lacuna). O critério de componentes de `_remover_textos_e_ruidos` e a ponte de 15 px reduzem a chance disso.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/31_extracao__interpolar_lacunas/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_exemplo.png`](01_exemplo.png) | Lacunas internas e nas pontas |
| [`02_oclusao_simulada.png`](02_oclusao_simulada.png) | Buraco artificial na curva (a) |
